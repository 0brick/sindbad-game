# Musik

19 Themen, 8 Einwürfe, 2 Anläufe und ein Abspielmodul liegen fertig in `packages/music`. Technik, Einbindung und Rendern beschreibt dessen [README](../packages/music/README.md). Die App bindet sie als Assetpaket ein, siehe [10-app.md](10-app.md#musik-geräusche-erzähler).

**Anhören:** `cd packages/music && npm run demo`, dann `http://127.0.0.1:5180` öffnen. Es ist keine Installation nötig. „Geschichte erzählen“ spielt eine Reise Sindbads mit Erzählerstimme zur passenden Musik.

## Klangbild

Filmisch und voll, aber nicht dauernd laut. Jedes Thema hat zwei Ebenen:

- **Kern:** ein kleines Ensemble mit Oud, Qanun, Ney, Fidel, Harfe und Darbuka. Es trägt die Melodie und gibt jedem Ort seine Farbe.
- **Große Besetzung:** geteilte Streicher, Solocello, Hörner, Posaunen, Chor, Taikos und ein Synthesizer-Fundament. Sie wächst über die Schleife an und trägt im letzten Abschnitt die Melodie mit.

Wie stark die große Besetzung mitspielt, ist je Thema eingestellt: Glücksspiel und Bur bleiben intim, Riese, Piraten und Seeschlange bekommen volle Wucht. Die Lautheit liegt bei −17,5 LUFS, bei Gefahr 2 LU darüber.

## Themen

Jeder Ort und jeder Gegner hat eigene Melodie, Tonart, Taktart und Leitinstrument.

| Kennung | Thema | Leitinstrument | Takt | Charakter |
|---|---|---|---|---|
| `title` | Sindbad | Oud, Fidel | 3/4 | Hauptmotiv: Quintsprung nach oben, Aufbruch |
| `basra` | Basra | Oud, Qanun | 4/4 | Heimathafen, stolz und geschäftig |
| `nhill` | Nhill | Blockflöte, Balafon | 12/8 | Elfenbein: warmes Holz, schaukelnd |
| `ayr` | Ayr | Ney | 9/8 | Ambra: Räucherduft, echte Vierteltöne |
| `souan` | Souan | Santur, Oboe | 10/8 | Diamanten: funkelnd, orientalischer Samai |
| `bur` | Bur | Fagott gegen Klarinette | 7/8 | Zwei Händler feilschen |
| `known-sea` | Bekannte Welt | Fidel, Akkordeon | 12/8 | Sonne und Rückenwind |
| `unknown-sea` | Unerforschte Welt | Flöte, Ney | 4/4 | Weite, Nebel, Staunen |
| `thieves-cave` | Höhle der Diebe | Fagott, Pizzicato | 4/4 | Auf Zehenspitzen durchs Gold |
| `pirates-cave` | Höhle der Piraten | Akkordeon | 2 × 3/4 | Angetrunkener Walzer |
| `spider` | Große Spinne | Gezupfte Violinen | 5/4 | Acht Beine, huschend, unrund |
| `giant` | Einäugiger Riese | Tuba, Fagott | 4/4 | Stapfend, starrt auf einen Ton |
| `genie` | Böser Geist der Lampe | Klarinette | 9/8 | Windet sich wie Rauch |
| `serpent` | Riesige Seeschlange | Celli | 12/8 | Lange, gleitende Wellen |
| `pirates` | Piraten | Fidel, Dudelsackpfeife | 12/8 | Frecher Jig |
| `duel` | Zweikampf | Oud gegen Fidel | 4/4 | Vorlegen und Überbieten |
| `peril` | Wagnis | Ney | 4/4 | Herzschlag, angehaltener Atem |
| `gamble` | Glücksspiel | Klarinette | 4/4 | Augenzwinkernd, klappernde Würfel |
| `victory` | Sieg in Basra | Ganze Kapelle | 12/8 | Hauptmotiv in Dur |

## Wechsel ohne Unterbrechung

1. **Vier Spuren je Thema:** Klangbett, Melodie, Trommeln, Gefahr. Sie laufen immer gleichzeitig, die Stimmung bestimmt nur ihre Lautstärke. Gefahr ist deshalb sofort hörbar.
2. **Gleiche Taktlänge überall:** Ein Takt dauert in jedem Thema 2,5 Sekunden. Themen wechseln am nächsten Taktstrich und blenden ineinander.
3. **Anläufe führen hin:** Jeder Themenwechsel bekommt automatisch einen Anlauf, ruhig oder bedrohlich, dessen Höhepunkt genau auf dem Taktstrich liegt.
4. **Einwürfe überbrücken:** Bei einem Überfall kommt sofort der Einwurf `danger`, das Thema des Gegners folgt nach höchstens 2,5 Sekunden.

Wer nach einem Kampf auf See zurückkehrt, hört das Seethema dort weiter, wo es aufhörte. Nach zwei Durchläufen setzt die Melodie einen Durchlauf aus, damit lange Partien nicht ermüden.

## Wann welche Musik spielt

Grundregel: **Die Musik folgt dem, was dieser Bildschirm gerade zeigt.** In Ruhe ist das der Ort der eigenen Feluke, bei einem Kampf für alle Zuschauenden der Kampf.

| Spielmoment | Thema und Stimmung | Einwurf |
|---|---|---|
| Code eingeben, Wartebereich | `title`, `calm` | |
| Partie beginnt | `basra`, `normal` | |
| Andere sind am Zug | Thema des eigenen Ortes, `calm` | |
| Eigener Zug beginnt | dasselbe Thema, `normal` | `turn` |
| Auf grüner Insel | `unknown-sea` | |
| Auf gelber Insel, kleiner Hafen | `known-sea` | |
| Hafen oder Höhle erreicht | Thema des Ortes | |
| Ungeheuer- oder Pirateninsel erreicht | Thema des Gegners, `danger` | `danger` |
| Entkommen | zurück zum See-Thema, `normal` | `escaped` |
| Ungeheuer oder Piraten besiegt | zurück zum See-Thema, `normal` | `trophy` |
| Herausforderung, Preis wählen | `duel`, `normal` | `danger` |
| Ab der dritten Karte einer Auslage | `duel`, `danger` | |
| Karte 21 (Lebensgefahr) wird angeboten | `peril`, `normal` | |
| Karte 21, Wurf läuft | `peril`, `danger` | |
| Karte 19 (Glücksspiel) | `gamble`, `normal` | |
| Karte 2, 14, 16 (Rettungswurf) | laufendes Thema, `danger` | |
| Waren, Geld oder Schatz erhalten | unverändert | `treasure` |
| Etwas verloren | unverändert | `loss` |
| Taubenkarte vorgezeigt | unverändert | `story` |
| Tod | `title`, `calm` | `death` |
| Jemand steht in Basra kurz vor dem Sieg | laufendes Thema, `danger` | |
| Sieg | `victory`, `normal` | |

## Offen

- Geräusche (Würfel, Karten, Wellen, Klicks) sind nicht enthalten, nur Musik.
- Die Erzählerstimme gibt es bisher nur in der Hörprobe, nicht zu Spielmomenten.
- Die Musik muss in der Oberfläche abschaltbar sein (WCAG 1.4.2). Das Modul bietet dafür `volume`.
