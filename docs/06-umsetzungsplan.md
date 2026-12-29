# Umsetzungsplan

Jeder Schritt ist für sich lauffähig, getestet und mindestens ein Commit. Die Reihenfolge folgt dem Risiko: erst Regeln, dann Server, dann Oberfläche, dann Grafik.

| Nr. | Schritt | Fertig, wenn |
|---|---|---|
| 1 | **Gerüst:** Workspaces, TypeScript, Vitest, Linter | Build, Typprüfung und ein Beispieltest laufen; die Frage zu `vue-tsc` ist geklärt |
| 2 | **Spieldaten:** Plan und Karten als Datendateien | Test bestätigt: 60 grüne und 30 gelbe Karten, 15 Tauben, je 4 Ungeheuer- und Pirateninseln, drei Routen, jedes Feld führt nach Basra |
| 3 | **Regel-Engine I:** Bewegung, Häfen, Karten, Schätze, Tod, Sieg | Jeder Kartentyp und jede zugehörige Auslegung (R1–R14) hat einen Test |
| 4 | **Regel-Engine II:** Kämpfe, Zweikampf, Tausch, Varianten, Simulation | 1.000 zufällige Partien laufen ohne Regelverstoß; Waren und Trophäen gehen nie verloren oder doppelt; die Rundenzahl ist ausgewertet |
| 5 | **Server I:** Datenbank, Anmeldung, Partien, Code | Jede Route ist getestet für anonym, fremde Partie, ungültige Eingabe und Erfolg; die Versuchsgrenzen greifen |
| 6 | **Server II:** Beitritt, WebSocket, Speichern, Rückkehr | Test-Clients spielen eine Partie zu Ende, auch über einen Serverneustart; keine Ansicht enthält fremde Karten |
| 7 | **Backend-Oberfläche** | Partie erstellen, Code kopieren, Platz freigeben und abbrechen klappen per Maus und Tastatur; das civic-ui-Audit ist grün |
| 8 | **Spiel, schlicht:** alle Ansichten mit einfachen Formen | Fünf Browser spielen im Playwright-Test eine vollständige Partie |
| 9 | **Probepartie** mit echten Leuten | Liste der Probleme mit Regeln, Tempo und Verständlichkeit liegt vor, Regelfehler sind behoben |
| 10 | **Grafikkonzept:** Stil, Palette, Bildliste, Ton | Ein Musterbild von Spielplan und Karte ist abgenommen |
| 11 | **Grafik und Ton** einbauen | Alle einfachen Formen sind ersetzt, Animationen sind abschaltbar |
| 12 | **Betrieb:** Image, Proxy, Sicherung, Löschfristen | Eine Partie läuft über die echte Adresse, eine Sicherung wurde erfolgreich zurückgespielt |

Schritt 10 kann parallel zu 1 bis 9 laufen. Schritt 11 sollte nicht vor der Probepartie beginnen, sonst wird Grafik für Ansichten gebaut, die sich noch ändern.

## Entscheidungen dieses Konzepts

| Entscheidung | Verworfen | Preis unserer Wahl |
|---|---|---|
| Server rechnet alles | Logik im Browser | Jede Aktion braucht eine Verbindung |
| Ein Prozess mit SQLite | PostgreSQL, Redis, mehrere Dienste | Nicht auf mehrere Server verteilbar |
| Ganze Ansicht je Änderung | Einzelne Änderungen schicken | Etwas mehr Datenverkehr |
| Canvas 2D und HTML | Phaser, PixiJS | Animationen schreiben wir selbst |
| Beitritt nur mit Code | Spielerkonten | Gerätewechsel braucht die Spielleitung |
| Start, wenn alle bereit sind | Start durch die Spielleitung | Eine unschlüssige Person hält alle auf, die Spielleitung kann sie entfernen |
