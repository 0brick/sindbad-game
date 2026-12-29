# Schnittstellen

## Ablauf bis zum Spielstart

```mermaid
sequenceDiagram
  actor L as Spielleitung
  participant B as Server
  actor S as Spieler
  L->>B: anmelden
  L->>B: Partie erstellen
  B-->>L: Einladungscode, z. B. K7MP-4XQT
  L-->>S: Code weitergeben (außerhalb des Spiels)
  S->>B: Code, Name, Farbe
  B-->>S: Platz und Spieler-Cookie
  S->>B: WebSocket verbinden
  S->>B: bereit
  L->>B: Partie starten, ab 2 Spielern
  B-->>S: Partie beginnt
```

Nur die Spielleitung startet. „Bereit“ zeigt ihr, ob alle so weit sind, löst aber nichts aus. Wer selbst mitspielt, tritt wie alle anderen mit dem Code bei.

## Oberflächen

**Backend (`/admin`)**

1. Anmeldung
2. Liste der Partien: Titel, Status, Spieler, Code, letzte Aktivität
3. Partie erstellen: Titel, 2–5 Plätze, Zeitlimit, zwei Varianten
4. Partie im Detail: starten, Code kopieren oder erneuern, Verbindungsstatus, wer gerade überlegt, Logbuch, Platz freigeben, Spieler entfernen, Partie abbrechen oder löschen

Die Spielleitung sieht keine Handkarten, denn sie spielt oft selbst mit.

**Spiel (`/`)**

1. Code, Name und Farbe eingeben
2. Wartebereich
3. Spielplan mit eigenem Besitz, Handkarten, Mitspielern und Logbuch
4. Dialoge: Karte, Kampf, Zweikampf, Hafen, Tausch
5. Endstand

## HTTP-API

Alle Antworten sind JSON. Fehler haben immer die Form `{ "error": "<kennung>" }`.

| Methode und Pfad | Zugriff | Zweck |
|---|---|---|
| `POST /api/admin/login` | offen, begrenzt | anmelden, setzt Cookie |
| `POST /api/admin/logout` | Spielleitung | abmelden |
| `GET /api/admin/me` | Spielleitung | aktuelle Anmeldung |
| `GET /api/admin/games` | Spielleitung | alle Partien |
| `POST /api/admin/games` | Spielleitung | Partie erstellen |
| `GET /api/admin/games/:id` | Spielleitung | Details |
| `POST /api/admin/games/:id/start` | Spielleitung | Partie ab 2 Spielern starten |
| `POST /api/admin/games/:id/code` | Spielleitung | neuen Code erzeugen, der alte verfällt |
| `POST /api/admin/games/:id/seats/:seat/release` | Spielleitung | Platz freigeben, alter Zugang verfällt |
| `DELETE /api/admin/games/:id/seats/:seat` | Spielleitung | Spieler endgültig entfernen |
| `POST /api/admin/games/:id/abort` | Spielleitung | Partie abbrechen |
| `DELETE /api/admin/games/:id` | Spielleitung | Partie mit allen Daten löschen |
| `POST /api/join/check` | offen, begrenzt | Code prüfen, freie Plätze und Farben liefern |
| `POST /api/join` | offen, begrenzt | Platz belegen, setzt Spieler-Cookie |
| `GET /api/play/ws` | Spieler | WebSocket öffnen |
| `GET /healthz` | offen | Zustand des Servers |

Kennungen: `invalid`, `login_required`, `login_failed`, `rate_limited`, `origin`, `not_found`, `too_few_players`, `not_in_lobby`, `not_running`, `game_over`, beim Beitritt `code_invalid`, `name_taken`, `color_taken`, `seat_taken`, `already_joined`.

`POST /api/join` nimmt im Wartebereich `{ code, name, color }`, nach dem Start `{ code, seat }` für einen freigegebenen Platz. Farben: `rot`, `blau`, `gelb`, `gruen`, `weiss`. Vorher liefert `/api/join/check` die freien `colors` oder `seats`.

Beispiel:

```http
POST /api/admin/games
{ "title": "Freitagsrunde", "maxSeats": 5, "turnMinutes": 10, "variants": { "mutualChallenge": false, "strictAdventures": false } }

201
{ "id": 12, "code": "K7MP4XQT", "status": "lobby", … }
```

## Rückkehr in eine Partie

| Fall | Lösung |
|---|---|
| Seite neu geladen, Netz weg | Das Cookie genügt, es geht automatisch weiter |
| Anderes Gerät, Cookie gelöscht | Spielleitung gibt den Platz frei, die Person tritt mit dem Code wieder bei und übernimmt ihn |
| Person kommt nicht wieder | Jemand anderes übernimmt den freien Platz, oder die Spielleitung entfernt den Spieler |

Nach dem Start lässt der Code nur noch auf freigegebene Plätze. Wird ein Spieler entfernt, bleibt sein mitgeführter Besitz als verlorener Schatz liegen, wie beim Tod. Bleibt nur einer übrig, endet die Partie ohne Sieger.

## WebSocket-Protokoll

**Vom Spiel zum Server**

```json
{ "id": "a1", "version": 87, "action": { "type": "playMoveCard", "cardId": 23 } }
```

| Aktion | Bedeutung |
|---|---|
| `setReady` (`ready`), `leaveLobby` | Wartebereich, ohne `version` |
| `rollMove`, `playMoveCard` | Bewegung beginnen |
| `chooseRoute` | Weg an Gabelungen wählen |
| `acceptCard`, `declineCard` | Karte mit Fragezeichen |
| `rollRisk`, `playCombination`, `takeLoss` | Gefahr oder Kampf lösen; `takeLoss` nimmt den Verlust von Karte 16 hin |
| `stake` | Einsatz im Glücksspiel |
| `chooseTarget` | Ziel bei Gleichstand (R7) |
| `challenge`, `skipChallenge` | Herausforderung |
| `choosePrize`, `raise`, `giveUp` | Zweikampf |
| `buy`, `sell`, `deposit`, `withdraw`, `tellStories`, `redeemTrophies` | Hafen |
| `offerTrade`, `answerTrade` | Tausch im großen Hafen |
| `endTurn` | Hafen oder Händler verlassen |

**Vom Server zum Spiel**

| Nachricht | Inhalt |
|---|---|
| `view` | Version, vollständige Ansicht für diesen Platz (`game`), erlaubte Aktionen mit Grenzen (`options`), neue Ereignisse (`events`), Ablauf des Zeitlimits (`deadline`) |
| `rejected` | `id` der Aktion und Grund: `stale`, `illegal` oder `invalid` |
| `presence` | wer verbunden ist |
| `closed` | Partie beendet oder Zugang entzogen |

Die genauen Felder stehen als Typen und Schema in `backend/src/rules/actions.ts` und `options.ts` sowie als `ServerMessage` in `backend/src/server/games.ts`.

Der Server schickt nach jeder Änderung die ganze Ansicht statt einzelner Unterschiede. Sie ist klein, und Frontend und Server können nicht auseinanderlaufen. Doppelt gesendete Aktionen scheitern an der Version und wirken nie zweimal.
