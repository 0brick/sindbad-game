# Architektur

## Überblick

Ein Server-Prozess, zwei Weboberflächen, eine Datenbankdatei.

```mermaid
flowchart LR
  subgraph Browser
    A["Backend-Oberfläche<br>/admin"]
    S["Spiel<br>/"]
  end
  subgraph Server["Server (ein Node-Prozess)"]
    H["HTTP-API"]
    W["WebSocket"]
    P["Partienverwaltung"]
    R["Regel-Engine"]
  end
  D[("SQLite")]
  A -->|"HTTPS"| H
  S -->|"Beitritt, HTTPS"| H
  S <-->|"Spielzüge, WSS"| W
  H --> P
  W --> P
  P --> R
  P --> D
```

| Teil | Aufgabe |
|---|---|
| **Spiel** (Frontend) | Code eingeben, Wartebereich, Spielplan, Karten, Kämpfe. Kennt keine geheimen Daten. |
| **Backend-Oberfläche** | Anmelden, Partien erstellen und verwalten |
| **Partienverwaltung** | Lädt Partien, nimmt Aktionen nacheinander an, speichert, verteilt Ansichten |
| **Regel-Engine** | Reine Spiellogik ohne Netzwerk, Datenbank und Oberfläche |

## Projektstruktur

```
sindbad/
  backend/
    src/rules/      Regel-Engine, Spielplan- und Kartendaten, Typen des Protokolls
    src/server/     HTTP, WebSocket, Datenbank
    admin/          Backend-Oberfläche (Dashboard)
  packages/music/   Themen, Einwürfe und Abspielmodul, siehe 07-musik.md
  packages/art/     erzeugt die Grafiken, siehe 08-grafik.md
  packages/board/   erzeugt Spielpläne und setzt Karten zusammen, siehe 08-grafik.md
```

Das Spiel-Frontend kommt später dazu und bezieht die Typen des Protokolls aus `@sindbad/backend/rules`.

## Technik

Versionen am 29.12.2026 in der npm-Registry geprüft, alle MIT- oder Apache-2.0-lizenziert.

| Zweck | Wahl | Begründung |
|---|---|---|
| Sprache | TypeScript 6.0 | Eine Sprache für alles, die Typen des Protokolls gelten auf beiden Seiten. `vue-tsc` 3.4 bricht mit TypeScript 7.1 ab. |
| Laufzeit | Node.js 26, ab 24 | Führt TypeScript direkt aus, der Server braucht keinen Build |
| HTTP | Fastify 5.12 mit `cookie`, `static`, `rate-limit` | Kleiner Kern, die drei Erweiterungen decken den Bedarf |
| Echtzeit | `@fastify/websocket` 11.3 | Zugriff auf dieselben Cookies und Prüfungen wie HTTP |
| Eingabeprüfung | Zod 4.6 | Ein Schema je Nachricht, daraus folgt der Typ |
| Datenbank | SQLite über `node:sqlite` | In Node eingebaut, lokal erfolgreich ausprobiert, keine weitere Abhängigkeit |
| Oberflächen | Vue 3.5, Vite 8.4 | Hausstandard |
| Backend-Bausteine | civic-ui 1.3 | Bringt unter anderem `AppShell`, `DataTable`, `Modal` und Formulare mit |
| Spielplan | Canvas 2D, ohne Spiele-Engine | Rundenbasiert, wenige bewegte Bilder. PixiJS oder Phaser lohnen sich hier nicht. |
| Tests | `node --test`, später Playwright 1.66 | In Node eingebaut und schon in `packages/music` benutzt. Playwright kommt mit dem Spiel-Frontend für den Durchlauf mit mehreren Browsern. |

**Abweichung vom Hausstandard:** Das Spiel selbst nutzt Vue, aber nicht civic-ui. Dessen ruhige Behörden-Optik passt nicht zu einem Pixel-Spiel. Menüs, Karten und Dialoge sind trotzdem HTML und kein Canvas, damit Tastatur, Screenreader und Zoom funktionieren.

## Regel-Engine

Diese reinen Funktionen bilden die Schnittstelle:

```ts
createGame(seats, variants, random): { state, events }
apply(state, seat, action, random): { state, events }  // wirft bei unerlaubter Aktion
removePlayer(state, seat, random): { state, events }
legalActions(state, seat): Option[]                    // erlaubte Aktionen mit ihren Grenzen
autoAction(state): Action                              // vorsichtige Ersatzaktion beim Zeitlimit
viewFor(state, seat): View                             // ohne fremde Handkarten und Stapel
```

- `random` wird übergeben: im Betrieb `crypto.randomInt`, im Test eine feste Zahlenfolge. So lässt sich jeder Fall exakt nachstellen.
- `events` beschreibt, was geschah („Wurf 4“, „12 Elfenbein erhalten“). Das Frontend spielt daraus Animationen ab, das Logbuch entsteht aus denselben Daten.
- Spielplan und Karten sind Datendateien. Fotos vom Original führen später nur zu neuen Daten, nicht zu neuem Code.

### Ablauf eines Zuges

```mermaid
stateDiagram-v2
  [*] --> Zugbeginn
  Zugbeginn --> Routenwahl: Würfel oder Karte
  Routenwahl --> Ankunft
  Ankunft --> Kampf: Ungeheuer oder Piraten
  Ankunft --> Schatz: verlorener Schatz
  Ankunft --> Begegnung: anderer Spieler
  Ankunft --> Karte: freie Insel
  Ankunft --> Hafen
  Schatz --> Begegnung: anderer Spieler
  Begegnung --> Zweikampf: herausfordern
  Begegnung --> Karte: verzichten, kein Schatz genommen
  Karte --> Ankunft: Ortswechsel
  Karte --> Zugbeginn: noch einmal
  Kampf --> Zugende
  Schatz --> Zugende
  Begegnung --> Zugende: verzichten nach Schatz
  Zweikampf --> Zugende
  Karte --> Zugende
  Hafen --> Zugende
  Hafen --> Sieg: 1.000.000 in Basra
  Zugende --> Zugbeginn: nächster Spieler
  Sieg --> [*]
```

Der Zustand speichert immer, **wer gerade was entscheiden muss**. Das ist nicht immer der Spieler am Zug: Im Zweikampf wählt auch der Verteidiger Preis und Karten, beim Tauschhandel stimmt der Partner zu.

## Datenmodell

| Tabelle | Wichtige Spalten |
|---|---|
| `games` | `id`, `title`, `code` (eindeutig), `status`, `max_seats`, `variants`, `turn_minutes`, `version`, `state` (JSON), `created_at`, `updated_at` |
| `seats` | `game_id`, `seat`, `name`, `color`, `ready`, `token_hash` (leer: Platz ist freigegeben) |
| `journal` | `game_id`, `version`, `at`, `seat`, `action` (JSON), `events` (JSON) |

Die Zugangsdaten der Spielleitung stehen in der `.env`, ihre Anmeldungen nur im Arbeitsspeicher.

- `status`: `lobby` → `running` → `finished`; Abbruch durch die Spielleitung führt zu `aborted`.
- Jede Aktion speichert Zustand, Version und Journal in **einer** Transaktion. Erst danach erfahren die Spieler davon. Nach einem Absturz geht höchstens eine unbestätigte Aktion verloren.
- Maßgeblich ist der gespeicherte Zustand. Das Journal dient Logbuch und Fehlersuche. Ein Wiederaufbau allein aus dem Journal würde bei jeder Regelkorrektur brechen.

## Gleichzeitigkeit und Ausfälle

- Aktionen einer Partie werden streng nacheinander verarbeitet. Da Engine und `node:sqlite` synchron arbeiten, genügt dafür der eine Prozess.
- Jede Aktion nennt die Version, auf die sie sich bezieht. Veraltete Aktionen lehnt der Server ab.
- **Zeitlimit je Zug**, wahlweise je Partie: Läuft es ab, handelt der Server für den Säumigen. Die Uhr läuft nur, solange jemand verbunden ist, und beginnt nach einem Neustart von vorn.
- Bei Verbindungsabbruch verbindet sich das Frontend mit wachsendem Abstand neu und erhält die vollständige Ansicht. Die Partie wartet so lange.
- **Grenze:** Ein Prozess auf einem Server. Für einige Dutzend gleichzeitige Partien sollte das reichen `[ASSUMED]`, gemessen ist es nicht. Mehrere Server bräuchten eine andere Datenbank und eine Zuordnung der Partien.

## Betrieb

- `docker compose up -d` in `backend/` startet alles. Das Image enthält Server und Dashboard, die Datenbank liegt in einem Volume.
- Davor steht ein Reverse-Proxy für TLS: der eigene oder das mitgelieferte Caddy (`COMPOSE_PROFILES=proxy`). Adresse: `[[PLATZHALTER: Server und Domain für den Betrieb – Projektinhaber]]`
- Sicherung mit `VACUUM INTO`, nicht durch Kopieren der offenen Datei. Der Befehl steht in der [Anleitung](../backend/README.md), täglich ausführen muss ihn der Betreiber.
- `GET /healthz` für die Überwachung, strukturierte Logs von Fastify ohne Codes, Tokens und Passwörter
- Konfiguration über Umgebungsvariablen in `backend/.env`: Zugangsdaten, öffentliche Adresse, Port, Proxy
- Ein Neustart unterbricht laufende Partien nur kurz, der Stand liegt in der Datenbank
