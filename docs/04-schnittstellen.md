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
  Note over B: ab 2 Spielern, wenn alle bereit sind
  B-->>S: Partie beginnt
```

Die Spielleitung muss zum Start nicht online sein. Wer selbst mitspielt, tritt wie alle anderen mit dem Code bei.

## Oberflächen

**Backend (`/admin`)**

1. Anmeldung
2. Liste der eigenen Partien: Titel, Status, Spieler, letzte Aktivität
3. Partie erstellen: Titel, 2–5 Plätze, zwei Varianten
4. Partie im Detail: Code kopieren oder erneuern, Verbindungsstatus, Platz freigeben, Spieler entfernen, Partie abbrechen oder löschen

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
| `GET /api/admin/games` | Spielleitung | eigene Partien |
| `POST /api/admin/games` | Spielleitung | Partie erstellen |
| `GET /api/admin/games/:id` | Eigentümer | Details |
| `POST /api/admin/games/:id/code` | Eigentümer | neuen Code erzeugen, der alte verfällt |
| `POST /api/admin/games/:id/seats/:seat/release` | Eigentümer | Platz freigeben, alter Zugang verfällt |
| `DELETE /api/admin/games/:id/seats/:seat` | Eigentümer | Spieler endgültig entfernen |
| `POST /api/admin/games/:id/abort` | Eigentümer | Partie abbrechen |
| `DELETE /api/admin/games/:id` | Eigentümer | Partie mit allen Daten löschen |
| `POST /api/join/check` | offen, begrenzt | Code prüfen, freie Plätze und Farben liefern |
| `POST /api/join` | offen, begrenzt | Platz belegen, setzt Spieler-Cookie |
| `GET /api/play/ws` | Spieler | WebSocket öffnen |
| `GET /healthz` | offen | Zustand des Servers |

Fremde Partien antworten mit `404`, nicht mit `403`. So verrät der Server nicht, dass es sie gibt.

Beispiel:

```http
POST /api/admin/games
{ "title": "Freitagsrunde", "maxSeats": 5, "variants": { "mutualChallenge": false, "strictAdventures": false } }

201
{ "id": 12, "code": "K7MP4XQT", "status": "lobby" }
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
| `setReady`, `leaveLobby` | Wartebereich |
| `rollMove`, `playMoveCard` | Bewegung beginnen |
| `chooseRoute` | Weg an Gabelungen wählen |
| `acceptCard`, `declineCard` | Karte mit Fragezeichen |
| `rollRisk`, `playCombination` | Gefahr oder Kampf lösen |
| `stake` | Einsatz im Glücksspiel |
| `chooseTarget` | Ziel bei Gleichstand (R7) |
| `challenge`, `skipChallenge` | Herausforderung |
| `choosePrize`, `raise`, `giveUp` | Zweikampf |
| `buy`, `sell`, `deposit`, `withdraw`, `tellStories`, `redeemTrophies` | Hafen |
| `offerTrade`, `answerTrade` | Tausch im großen Hafen |
| `endTurn` | Hafen verlassen |

**Vom Server zum Spiel**

| Nachricht | Inhalt |
|---|---|
| `view` | Version, vollständige Ansicht für diesen Platz, erlaubte Aktionen, neue Ereignisse |
| `rejected` | `id` der Aktion und Grund: `stale`, `illegal` oder `invalid` |
| `presence` | wer verbunden ist |
| `closed` | Partie beendet oder Zugang entzogen |

Der Server schickt nach jeder Änderung die ganze Ansicht statt einzelner Unterschiede. Sie ist klein, und Frontend und Server können nicht auseinanderlaufen. Doppelt gesendete Aktionen scheitern an der Version und wirken nie zweimal.
