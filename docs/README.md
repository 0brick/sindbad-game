# Konzept Sindbad

**Ziel:** 2 bis 5 Leute spielen Sindbad nach den Originalregeln gegeneinander, jeder an seinem Gerät, im Browser oder in der App. Eine angemeldete Person erstellt die Partie im Backend, alle anderen kommen mit einem achtstelligen Einladungscode hinein.

| Dokument | Inhalt |
|---|---|
| [01-strategie.md](01-strategie.md) | Ziel, Umfang, Leitlinien, Risiken |
| [02-spielregeln.md](02-spielregeln.md) | Originalregeln, Kartenkatalog, Auslegung der Regellücken |
| [03-architektur.md](03-architektur.md) | Aufbau, Technik, Regel-Engine, Datenmodell, Betrieb |
| [04-schnittstellen.md](04-schnittstellen.md) | Abläufe, HTTP-API, WebSocket-Protokoll |
| [05-sicherheit.md](05-sicherheit.md) | Anmeldung, Einladungscode, Schummelschutz, Datenschutz |
| [06-umsetzungsplan.md](06-umsetzungsplan.md) | Schritte mit Abnahmekriterien |
| [07-musik.md](07-musik.md) | Themen, Stimmungswechsel, Zuordnung zu Spielmomenten |
| [08-grafik.md](08-grafik.md) | Stil, Bildteile, Kartengenerator, welche Grafik zu welcher Regel gehört |
| [10-app.md](10-app.md) | Die App: 3D-Welt, Würfeln, Serverliste, Ton, Bauen, Prüfen |
| [original/spielanleitung-de.pdf](original/spielanleitung-de.pdf) | Scan der deutschen Originalanleitung, 16 Seiten |

## Begriffe

- **Partie**: eine Spielsession mit eigenem Einladungscode
- **Anmeldung**: die Login-Sitzung der Spielleitung im Backend
- **Spielleitung**: wer sich mit den Zugangsdaten aus der `.env` anmeldet, erstellt, startet und verwaltet Partien
- **Platz**: einer der 2 bis 5 Spielerplätze einer Partie

## Kennzeichnung

- `[ASSUMED]`: Annahme, nicht durch eine Quelle belegt
- `[[PLATZHALTER: …]]`: fehlende Information, die jemand liefern muss

## Offene Punkte

Die Anleitung beschreibt die Regeln vollständig, verweist für Preise und Wege aber auf den Spielplan. Er liegt inzwischen als Foto vor und ist in `packages/board` abgeschrieben. Regeln und Backend rechnen noch mit den Ersatzdaten, die Unterschiede stehen in [08-grafik.md](08-grafik.md#was-die-fotos-über-die-regeln-verraten).

1. `[[PLATZHALTER: Preise, Wege und Kartenmengen vom Foto ins Backend übernehmen oder Ersatzdaten behalten? – Projektinhaber]]`
2. `[[PLATZHALTER: Fotos der übrigen Karten, bisher 18 grüne und 12 gelbe – wer das Originalspiel besitzt]]`
3. `[[PLATZHALTER: Server und Domain für den Betrieb – Projektinhaber]]`
4. `[[PLATZHALTER: privat unter Freunden oder im Namen einer Organisation betrieben? – Projektinhaber]]` (entscheidet über die DSGVO-Pflichten)
5. `[[PLATZHALTER: Signaturschlüssel für die Android-Fassung erzeugen und als Secret hinterlegen – Projektinhaber]]`, siehe [Veröffentlichen](10-app.md#veröffentlichen)
6. `[[PLATZHALTER: Apple-Entwicklerkonto und ein Mac zum Bauen der iOS-Fassung – Projektinhaber]]`
7. `[[PLATZHALTER: gesprochene Erzählersätze aus ElevenLabs, Texte in app/assets/erzaehler/texte.json – Projektinhaber]]`

Punkt 1, 2, 5, 6 und 7 blockieren den Start nicht, siehe [Ersatzdaten](02-spielregeln.md#fehlende-daten).

## Quellen

- Originalanleitung (deutsch), Big Bad Wolf S.A., 1990: [spiele4us.de](https://www.spiele4us.de/spiel/sindbad/), Kopie unter `original/`. Seitenangaben „S. x“ meinen die gedruckte Seitenzahl.
- [BoardGameGeek 1940](https://boardgamegeek.com/boardgame/1940/sindbad): nur die Metadaten waren abrufbar, Fotos und Dateien nicht
- Rezensionen: [Ken Tidwell, Game Cabinet](http://www.gamecabinet.com/reviews/Sindbad.html), [Steffan O'Sullivan](http://www.panix.com/~sos/bc/sindbad.html), [Escale à jeux](https://escaleajeux.fr/jeu/sindb.0.1), [Költringer, Luding](http://www.luding.org/reviews/bpk/Sindbad.html)
