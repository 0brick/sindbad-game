# Grafik

Alle Bilder liegen einzeln als SVG unter `assets/images/`. Maßgeblich für den Code ist `assets/images/manifest.json`: Pfad, Größe, Ankerpunkt, Bildfolge und Tempo jedes Assets. Karten und Spielplan sind keine fertigen Bilder, das Programm setzt sie aus Teilen zusammen. Das übernimmt `packages/board`.

## Stil

Tuschezeichnung mit Aquarellflächen wie auf den Originalkarten: kräftige Kontur mit wechselndem Druck, Schraffur im Schatten, abgestufte Farbflächen.

| Vorbild | Was wir übernehmen |
|---|---|
| Fotos von Brett, Karten und Geldscheinen | Motive, Aufbau, Farben der Symbolfelder, rote Hafenbögen, blaue Strichwege |
| Machinarium 2 | Schraffur, unruhige Konturen, Pigmentflecken |
| Schachteldeckel | warme Farben, Abendlicht |

- **Glatte Vektorflächen statt Pixelraster.** Das harte Raster der ersten Fassung sah aus wie MS Paint und passte nicht zu den Originalkarten. Die Bilder bleiben in jeder Größe scharf.
- Alle Motive sind eigene Zeichnungen nach den Vorlagen, keine Abzüge der Fotos.
- Licht kommt von links oben, Schatten kippen ins Violette.
- Warenfarben wie die Originalspielsteine: Perlen blau, Diamanten klar, Elfenbein weiß, Ambra ist ein grauer Henkelkrug (S. 11).
- Die Dateien enthalten nur Pfade, keine Schriften, Bilder oder Skripte.

## Karten

Eine Karte ist 240 × 376 groß und besteht aus Ebenen. `lage` im Manifest nennt die linke obere Ecke.

| Ebene, von unten | Ordner | Regel |
|---|---|---|
| Motiv | `karten/motive/` | 61 Motive, mehrere je Kartentyp möglich |
| Symbolfeld | `karten/felder/` | ein Feld je Typ; bei 1a–d je Menge, z. B. `1b-4` für 4 Elfenbein |
| Papierrand | `karten/rahmen` | immer |
| Wert 1–6 | `karten/ecken/wert-<n>` | nur grüne Karten |
| Taube oder Fragezeichen | `karten/ecken/taube`, `frage` | teilen sich die rechte Ecke |

Die Einträge `karten/gruen/<Typ>` und `karten/gelb/<Typ>` im Manifest sind Rezepte ohne eigene Datei: Sie nennen passende Motive, das Feld und ob die Karte abgelehnt werden darf.

```ts
import { cardLayers, renderCard } from '@sindbad/board'
cardLayers(card, manifest)          // Ebenen mit Datei und Lage, für <img> übereinander
renderCard(card, manifest, href)    // dieselbe Karte als ein SVG
```

`card` ist die `Card` aus `@sindbad/backend/rules`. Rückseiten: `karten/rueckseite-gruen`, `-gelb`; leerer Platz: `karten/ablage`.

**Farbe des Symbolfelds:** Blau ist Bewegung, Grün Gewinn, Rosa Risiko oder Verlust, Gelb die Bedingung zum Bestehen.

## Spielplan

```ts
import { dress, generate, original, render } from '@sindbad/board'
const world = generate('abend-42', { width: 1000, height: 700 })   // Felder, Wege, Figuren
const plan = dress(world, 'abend-42')                              // Küste, Häfen, Inseln, Schmuck
const svg = render(plan, { manifest, href: (file) => `/images/${file}`, prices, figures })
```

| Schritt | Ergebnis |
|---|---|
| `generate(startwert, maße)` | neuer Plan nach den Bauregeln des Originals. Gleicher Startwert, gleicher Plan. |
| `original` | das echte Brett, vom Foto abgelesen: 57 Felder mit allen Wegen, Pfeilrichtungen und der Küste |
| `dress(world, startwert)` | richtet jeden Wegegraphen als Landkarte ein, auch den aus `backend/src/rules/board.ts`. Reine Daten, als JSON speicherbar. |
| `render(plan, optionen)` | SVG, das auf die Einzelbilder verweist. Preise und noch lebende Figuren sind Optionen. |
| `position`, `voyage` | Bildpunkt eines Felds und Fahrtweg eines Schiffs auf dieser Karte |

Das SVG gehört direkt ins HTML, als `<img>` lädt der Browser die verlinkten Bilder nicht. Wer stattdessen wie in [03-architektur.md](03-architektur.md) auf Canvas zeichnet, nimmt `plan` als Zeichenliste.

`nodes` und `figures` haben das Format des Backends. Schiffe, Ringe und Schätze legt die Anwendung über die Karte, denn sie ändern sich ständig.

**Bauregeln des Generators**

- Basra → gemeinsamer Anfang → Gabelung nach Nhill, Ayr und Souan → Pirateninseln → Bur → Basra
- Wege kreuzen sich nie, jedes Feld führt nach Basra, Höhlen haben nur Ausgänge
- vier Ungeheuer auf grünen Wegen, vier Piraten: zwei vor Bur, je einer vor Ayr
- Gelbe Felder nahe am Rand werden zu Häfen auf dem Festland, die übrigen zu Inseln

**Was das Programm zeichnet:** Meer, Küste, Hafenbecken, Strichwege, Preise und Rahmen. **Bildteile** unter `spielplan/`:

| Zweck | Dateien |
|---|---|
| Untergrund, nahtlos kachelbar | `wasser/` (8 Bilder), `boden-sand`, `boden-dschungel` |
| Grüne Felder | `insel-gruen-1…12`, `insel-vulkan-1…2` mit `rauch/` |
| Gelbe Felder | `insel-gelb-1…6`, `hafen-klein-1…6` mit `steg` |
| Piraten, Ungeheuer | `insel-piraten-1…4`, `insel-<figur>`, darauf `spielsteine/<figur>` |
| Große Häfen | `stadt-<name>`, davor `bogen-<name>-unten` oder `-oben`; `bogen-leer` für erfundene Städte |
| Höhlen | `hoehle-diebe`, `hoehle-piraten` |
| Schmuck auf See | `schiff-*`, `wal/`, `fische/`, `seefels-*`, `kompassrose` |
| Schmuck an Land | `klippe-*`, `palmen-*`, `dschungel-*`, `busch-*`, `kaktus-*`, `karawane`, `zelte`, `oase`, `ruine`, `duene` |
| Zeichen | `seeweg-pfeil`, `seeweg-punkt`, `preisschild`, `erzaehlort`, `rand-ecke` |
| Anzeige im Spiel | `feld-waehlbar/`, `feld-aktiv/`, `feld-gefahr/`, `fund` (verlorener Schatz) |

`anker` ist der Punkt des Bildes, der auf der Feldposition liegt. Besiegte Figuren fehlen auf der Insel; der Sieger bekommt `trophaeen/<figur>`.

## Animationen

Jede Animation ist ein Ordner mit `01.svg`, `02.svg`, … Alle Bilder einer Folge teilen Größe, Anker und Farbpalette. `schleife: false` heißt: einmal abspielen, dann das Folgebild zeigen.

```js
const a = manifest['figuren/spinne/ruhe']
const i = Math.floor((jetzt - start) / 1000 * a.fps)
const bild = a.bilder[a.schleife ? i % a.bilder.length : Math.min(i, a.bilder.length - 1)]
```

Bei `prefers-reduced-motion` genügt das erste Bild, bei `besiegt`, `untergang` und `schatz` das letzte. Bilder einer Folge vorab laden, sonst flackert der erste Durchlauf.

| Ereignis | Folge |
|---|---|
| Würfeln | `wuerfel/wurf`, danach `wuerfel/augen-<n>` am selben Anker |
| Schiff fährt, liegt | `figuren/feluke-<farbe>/fahrt`, `ruhe`; Ankunft: `effekte/gischt` |
| Noch einmal am Zug, Aussetzen | `effekte/wind`, `effekte/sanduhr` |
| Karten oder Waren verloren | `effekte/blitz`, `effekte/rauch` |
| Miskhals erhalten, Trophäe eingetauscht | `effekte/goldregen` |
| Verlorener Schatz, Höhleninhalt | `effekte/schatz` |
| Neue Ware, Trophäe | `effekte/funkeln` |
| Taubenkarte vorzeigen | `effekte/taube` |
| Kampf beginnt | `szenen/kampf-<figur>` und darüber `figuren/<figur>/ruhe` |
| Wurf 1, Flucht (2–5), Sieg (6) | `angriff` und `effekte/tod`; `angriff`; `effekte/treffer`, `besiegt` und `trophaeen/<figur>` |
| Tod auf See | `figuren/feluke-<farbe>/untergang`, `effekte/tod` |
| Zweikampf | `szenen/zweikampf`, `portraets/<farbe>` mit `portraets/rahmen-<farbe>`, `effekte/duell` |

Bei Piraten bedeutet Wurf 1 den Verlust des Besitzes, nicht den Tod: dort `effekte/blitz` statt `effekte/tod`.

Feluken blicken nach rechts, Gegner nach links. Für die andere Richtung mit `scaleX(-1)` spiegeln, der Anker spiegelt mit. Farben: `rot`, `blau`, `gelb`, `gruen`, `weiss`.

## Menü und Bedienung

| Bildschirm | Dateien |
|---|---|
| Startbildschirm | `szenen/titel`, `ui/logo`, `ui/knopf-*`, `ui/codefeld-*` für den Einladungscode |
| Wartebereich | `ui/hintergrund`, `ui/sitz-besetzt`, `ui/sitz-frei` mit `portraets/<farbe>` |
| Einstellungen | `ui/tafel-pergament`, `ui/schalter-*`, `ui/regler-*`, `ui/haken-*`, `ui/reiter-*`, `ui/eingabe-*` |
| Im Spiel | `ui/tafel-holz` für Karten und Waren, `ui/tafel-dunkel` für Hinweise, `ui/plakette-*` für Zähler, `ui/balken-*` für die Zugzeit, `ui/am-zug/` |
| Ende | `szenen/sieg`, `ui/sieg`, `ui/niederlage`, `ui/band-*` |
| Überall | `ui/symbole/` (51 Symbole), `ui/knopf-rund-*`, `ui/laden/`, `ui/zierleiste`, `ui/zeiger-*` |

- Knöpfe gibt es in Rot, Grün und Holz mit den Zuständen `normal`, `darueber`, `gedrueckt`, `gesperrt`.
- Streckbare Teile nennen im Manifest `schnitt`, das Maß für `border-image-slice` in der Reihenfolge oben, rechts, unten, links.
- Kein Bild enthält Beschriftungen außer Logo, Städtenamen und den Originaltexten der Karten und Scheine. Jeder Symbolknopf braucht deshalb ein `aria-label`, dazu passt `text` im Manifest.
- `szenen/` (480 × 270): je ein Bild für die 19 Musikthemen, Zuordnung im Manifest unter `musik`. `zeichen/` (64 × 56): die Symbole von S. 11 einzeln.

## Wie nah am Original?

| Teil | Grundlage |
|---|---|
| Symbolfelder, Rahmen, Ecken, Rückseiten | Fotos und Abbildungen S. 12–16 |
| 31 Motive | nach Fotos (`beleg: foto`) |
| Skorpione | Abbildung in der Anleitung S. 4 (`beleg: anleitung`) |
| 29 Motive | eigene Entwürfe `[ASSUMED]` (`beleg: entwurf`) |
| Geldscheine | nach Foto, samt der Schreibweise „MISKHLAS“ |
| `original` in `packages/board` | nach Foto von Hand abgelesen, Lagen nicht nachgemessen |
| Kleine Häfen, Inselformen, Schmuck | frei nach dem Brett |

## Was die Fotos über die Regeln verraten

Die Fotos widersprechen an einigen Stellen den Ersatzdaten in [02-spielregeln.md](02-spielregeln.md) und im Backend. Geändert ist dort nichts, das ist eine Entscheidung für Regeln und Spielbalance.

| Thema | Foto | Ersatzdaten |
|---|---|---|
| Kaufpreis Nhill, Elfenbein | 3.000 | 2.000 |
| Kaufpreis Ayr, Ambra | 5.000 | 4.000 |
| Kaufpreis Souan, Diamant | 8.000 | 5.000 |
| Preise in Basra und Bur | wie Ersatzdaten | – |
| Wege ab Basra | ein Weg, Gabelung erst bei der Spinne | drei Wege |
| Wege unter den Städten | Nhill → Ayr → Souan über See, Ayr und Souan direkt verbunden | jede Stadt führt in die bekannte Welt |
| Menge auf Gewinnkarten | wechselt: 1, 2 oder 4 Elfenbein, 1 oder 2 Diamanten, 2 Ambra | feste Menge je Typ |
| Gelbe Gewinnkarten | 1a und 1e kommen auch gelb vor | nur grün |
| Typ 3 und 13 | auch gelb | nur grün |
| Typ 7 und 15 | auch grün | nur gelb |

Wert und Taube der fotografierten grünen Karten stehen im Manifest unter `foto`.

## Neu bauen

Die SVGs werden aus `packages/art/` erzeugt und nicht von Hand geändert.

```bash
python3 packages/art/bau.py                   # alles, rund 20 Minuten
python3 packages/art/bau.py karten/motive/    # nur ein Teil
GROB=2 python3 packages/art/bau.py ui/        # schnelle, grobe Vorschau
python3 packages/art/pruefen.py               # Vollständigkeit, Manifest, Kartenwerte
npm test --prefix packages/board              # Generator und Karten, braucht vorher npm install in backend/
```

Nötig sind numpy, Pillow, ein C-Compiler, `resvg` und beim Bau die Schriften Liberation Sans und Nimbus Roman.

| Datei | Inhalt |
|---|---|
| `modell.py`, `strahl.c` | räumliche Modelle, Beleuchtung, Tusche, Umwandlung in Vektorflächen |
| `bausatz.py`, `wesen.py` | Menschen, Schiffe, Häuser, Pflanzen, Waren; Tiere und Gegner |
| `motive.py`, `karten.py` | Kartenmotive; Rahmen und Symbolfelder |
| `plan.py` | Teile des Spielplans |
| `dinge.py`, `szenen.py`, `bedien.py` | Spielmaterial und Effekte; Bühnenbilder; Menü und Symbole |
| `pinsel.py`, `zeichen.py` | flache Zeichnungen; Symbole der Karten |

## Offen

- `[[PLATZHALTER: Fotos der übrigen Karten – wer das Originalspiel besitzt]]`: 31 Karten sind belegt. Neue Motive kommen als Funktion in `motive.py`, Code und Rezepte bleiben gleich.
- `[[PLATZHALTER: Rechte an den nachgezeichneten Motiven klären, bevor das Spiel öffentlich wird – Projektinhaber]]`
- Die PNGs in `assets/images/symbole/` und `assets/images/tokens/` stammen aus einem früheren Stand, zeigen Ambra als Stein und werden hier nicht verwendet.
