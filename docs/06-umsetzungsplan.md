# Umsetzungsplan

Jeder Schritt ist für sich lauffähig, getestet und mindestens ein Commit. Die Reihenfolge folgt dem Risiko: erst Regeln, dann Server, dann Oberfläche, dann Grafik.

| Nr. | Schritt | Fertig, wenn | Stand |
|---|---|---|---|
| 1 | **Gerüst:** Workspaces, TypeScript, Vitest, Linter | Build, Typprüfung und ein Beispieltest laufen; die Frage zu `vue-tsc` ist geklärt | erledigt mit `node --test`, ohne Linter |
| 2 | **Spieldaten:** Plan und Karten als Datendateien | Test bestätigt: 60 grüne und 30 gelbe Karten, 15 Tauben, je 4 Ungeheuer- und Pirateninseln, drei Routen, jedes Feld führt nach Basra | erledigt |
| 3 | **Regel-Engine I:** Bewegung, Häfen, Karten, Schätze, Tod, Sieg | Jeder Kartentyp und jede zugehörige Auslegung (R1–R14) hat einen Test | erledigt |
| 4 | **Regel-Engine II:** Kämpfe, Zweikampf, Tausch, Varianten, Simulation | 1.000 zufällige Partien laufen ohne Regelverstoß; Waren und Trophäen gehen nie verloren oder doppelt; die Rundenzahl ist ausgewertet | erledigt |
| 5 | **Server I:** Datenbank, Anmeldung, Partien, Code | Jede Route ist getestet für anonym, fremde Partie, ungültige Eingabe und Erfolg; die Versuchsgrenzen greifen | erledigt |
| 6 | **Server II:** Beitritt, WebSocket, Speichern, Rückkehr | Test-Clients spielen eine Partie zu Ende, auch über einen Serverneustart; keine Ansicht enthält fremde Karten | erledigt |
| 7 | **Backend-Oberfläche** | Partie erstellen, starten, Code kopieren, Platz freigeben und abbrechen klappen per Maus und Tastatur; das civic-ui-Audit ist grün | erledigt |
| 8 | **Spiel:** alle Ansichten bedienbar | Jede Lage der Regel-Engine ist in der App bedienbar, jede Aktion versteht der Server | erledigt als Flutter-App, Tests mit 60 echten Lagen; eine ganze Partie mit fünf Geräten ist noch nicht gespielt |
| 9 | **Probepartie** mit echten Leuten | Liste der Probleme mit Regeln, Tempo und Verständlichkeit liegt vor, Regelfehler sind behoben | offen |
| 10 | **Grafikkonzept:** Stil, Palette, Bildliste, Ton | Ein Musterbild von Spielplan und Karte ist abgenommen | Konzept in 08-grafik.md, Abnahme offen |
| 11 | **Grafik und Ton** einbauen | Alle einfachen Formen sind ersetzt, Animationen sind abschaltbar | erledigt, gesprochene Erzählersätze offen |
| 12 | **Betrieb:** Image, Proxy, Sicherung, Löschfristen | Eine Partie läuft über die echte Adresse, eine Sicherung wurde erfolgreich zurückgespielt | Image, Proxy und Löschfristen erledigt; Betrieb unter echter Adresse offen |

Schritt 10 kann parallel zu 1 bis 9 laufen. Schritt 11 entstand abweichend vom Plan vor der Probepartie. Was sie an den Ansichten ändert, ändert deshalb auch fertige Grafik.

## Entscheidungen dieses Konzepts

| Entscheidung | Verworfen | Preis unserer Wahl |
|---|---|---|
| Server rechnet alles | Logik im Browser | Jede Aktion braucht eine Verbindung |
| Ein Prozess mit SQLite | PostgreSQL, Redis, mehrere Dienste | Nicht auf mehrere Server verteilbar |
| Ganze Ansicht je Änderung | Einzelne Änderungen schicken | Etwas mehr Datenverkehr |
| Flutter mit 3D-Welt | Vue mit Canvas 2D | Großer erster Ladevorgang im Browser, eine zweite Sprache im Projekt |
| Beitritt nur mit Code | Spielerkonten | Gerätewechsel braucht die Spielleitung |
| Start durch die Spielleitung | Start, sobald alle bereit sind | Die Spielleitung muss beim Start da sein |
| Ein Konto in der `.env` | Mehrere Konten in der Datenbank | Alle mit dem Passwort verwalten alle Partien |
| Zeitlimit je Partie wählbar | Kein Limit | Der Server spielt für Säumige, vorsichtig und nicht klug |
