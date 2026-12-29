# Grafik

Alle Bilder liegen einzeln als SVG unter `assets/images/`. Maßgeblich für den Code ist `assets/images/manifest.json`: Pfad, Größe, Ankerpunkt, Bildfolge und Tempo jedes Assets.

## Stil

| Vorbild | Was wir übernehmen |
|---|---|
| Originalkarte „5 Perlen“ (Foto) und Schachteldeckel | Tuschekontur, Aquarellflächen, cremefarbener Rand, abgeschnittene Ecken, Symbolfeld unten |
| Machinarium 2 | Schraffur im Schatten, wechselnder Pinseldruck, Pigmentflecken |
| Slaps and Beans | feines Pixelraster mit vielen Farbstufen statt grober Klötze |

- **Ein SVG-Punkt ist ein Pixel.** Die Dateien enthalten nur Pfade, keine Schriften, Bilder oder Skripte. Sie skalieren ohne Unschärfe; ganzzahlige Vielfache sehen am besten aus.
- Licht kommt von links oben, Schatten kippen ins Violette.
- Warenfarben wie die Originalspielsteine: Perlen blau, Diamanten klar, Elfenbein weiß, Ambra grau. Ambra ist im Original ein Henkelkrug (S. 11).

## Karten

Eine Karte besteht aus bis zu drei deckungsgleichen Ebenen, alle 240 × 376:

1. `karten/<gruen|gelb>/<Typ>.svg`: Motiv, Rahmen und Symbolfeld; das Fragezeichen ist bei ablehnbaren Karten schon enthalten
2. `karten/ecken/wert-<1–6>.svg`: nur bei grünen Karten
3. `karten/ecken/taube.svg`: nur bei Taubenkarten, nie zusammen mit dem Fragezeichen

```html
<div class="karte">
  <img src="karten/gruen/01d.svg" alt="5 Perlen"><img src="karten/ecken/wert-4.svg" alt=""><img src="karten/ecken/taube.svg" alt="">
</div>
```

So deckt ein Bild je Typ alle 90 Karten ab. Welche Karte welchen Wert und welche Taube trägt, bestimmen die Spieldaten. Umgedreht wird per CSS mit `karten/rueckseite-gruen.svg` oder `karten/rueckseite-gelb.svg`.

**Untergrund des Symbolfelds (S. 12):** Blau ist Bewegung, Grün Gewinn, Rot Risiko oder Verlust, Gelb die Bedingung zum Bestehen.

| Typ | Grün | Gelb |
|---|---|---|
| 1a–e | Tal der Diamanten, Elefantenfriedhof, Strandgut, Rochen, Wrack | |
| 2, 3 | Sturm, Falke jagt Tauben | |
| 4, 5 | Schlaf unter der Palme, Wal schiebt | Eingeschlafen im Teehaus, günstiger Wind |
| 6, 7 | | Tausch beim Juwelier, Tausch am Hafen |
| 8, 9 | Segel voraus, Strudel | |
| 10, 11 | Fahrt zur Hand, Fahrt zum Schädel | |
| 12, 13 | Nhill auf den Klippen, Souan bei Nacht | |
| 14a, b | Piraten an Bord, Piratenschiff holt auf | |
| 15a–f | | Kamelladung, Affe, stolpernder Träger, Perlentreppe, Katze, Rabe |
| 16a–f | | Ruderboot, Griff durchs Fenster, Beutelschneider, Mauer, Gasse, Räuber in Krügen |
| 17, 18 | | Fährmann, Führer |
| 19a, b | | Würfelspiel im Haus, auf dem Markt |
| 20a–e | | Händler, Perlenhändlerin, Hofjuwelier, Schnitzer, Parfümeur |
| 21a–h | Elefant, Panther, Kobra, Vogel Roch, Riesenschlange, Krake, Skorpione, Krokodile | |

**Wie nah am Original?**

| Teil | Grundlage |
|---|---|
| Alle 50 Symbolfelder | Abbildungen S. 12–16 |
| Kartenmaße, Rahmen, Ecken | Foto der Karte „5 Perlen“ |
| Motiv 1d (Rochen), 21g (Skorpione) | Foto; Abbildung S. 4 |
| Die übrigen 48 Motive | eigene Entwürfe im Stil des Originals `[ASSUMED]` |
| Aufteilung der Untergrundfarben innerhalb mehrteiliger Felder | aus der Farbregel S. 12 abgeleitet `[ASSUMED]`, die Abbildungen sind schwarz-weiß |
| Rückseiten | Farbe belegt (S. 2), Bild eigener Entwurf |
| Geldscheine | Stückelung belegt (S. 2), Gestaltung eigener Entwurf |

## Spielplan

Der Plan wird aus Einzelteilen gesetzt, denn Lage und Wege sind Spieldaten. `anker` ist der Punkt des Bildes, der auf der Feldposition liegt.

| Regel | Datei unter `spielplan/` |
|---|---|
| Meer | `wasser/` (nahtlose Kachel, 8 Bilder) |
| Grüne Insel | `insel-gruen-1…6` |
| Gelbe Insel, kleiner gelber Hafen | `insel-gelb-1…4`, `hafen-klein-1…3` |
| Pirateninseln (4) | `insel-piraten-1…4`, dazu `spielsteine/pirat` |
| Ungeheuer-Inseln (4) | `insel-spinne`, `-riese`, `-geist`, `-seeschlange`, dazu der gleichnamige Spielstein |
| Große Häfen | `stadt-basra`, `-nhill`, `-ayr`, `-souan`, `-bur`; am Kai steht die Ware der Stadt |
| Höhlen | `hoehle-diebe` (Hand), `hoehle-piraten` (Schädel) |
| Seewege | `seeweg-punkt` zwischen den Feldern, `seeweg-pfeil-<Richtung>` für die Fahrtrichtung |
| Erlaubtes Ziel, Schiff am Zug | `feld-waehlbar/`, `feld-aktiv/` |

**Spielsteine** sind wie im Original rot (Ungeheuer) und schwarz (Piraten). Derselbe Stein ist nach dem Sieg die Trophäe; auf der Insel fehlt er dann.

**Waren** gibt es als Einzelstück (`waren/<ware>-1`) und Fünferkiste (`waren/<ware>-5`). 14 Perlen sind also 2 Kisten und 4 Einzelne, genau wie beim Aufbau der Höhle der Diebe.

## Animationen

Jede Animation ist ein Ordner mit `01.svg`, `02.svg`, … Alle Bilder einer Folge teilen Größe, Anker und Farbpalette. `schleife: false` heißt: einmal abspielen, dann das Folgebild zeigen.

```js
const a = manifest['figuren/spinne/ruhe']
const i = Math.floor((jetzt - start) / 1000 * a.fps)
const bild = a.bilder[a.schleife ? i % a.bilder.length : Math.min(i, a.bilder.length - 1)]
```

Bei `prefers-reduced-motion` genügt das erste Bild, bei `besiegt`, `untergang` und `schatz` das letzte.

| Ereignis | Folge |
|---|---|
| Würfeln | `wuerfel/wurf`, danach `wuerfel/augen-<n>` |
| Schiff fährt, liegt | `figuren/feluke-<farbe>/fahrt`, `ruhe`; Ankunft: `effekte/gischt` |
| Noch einmal am Zug, Aussetzen | `effekte/wind`, `effekte/sanduhr` |
| Karten oder Waren verloren | `effekte/blitz`, `effekte/rauch` |
| Miskhals erhalten, Trophäe eingetauscht | `effekte/goldregen` |
| Verlorener Schatz, Höhleninhalt | `effekte/schatz` |
| Taubenkarte vorzeigen | `effekte/taube` |
| Kampf beginnt | `szenen/kampf-<figur>` und darüber `figuren/<figur>/ruhe` |
| Wurf 1, Flucht (2–5), Sieg (6) | `angriff` und `effekte/tod`; `angriff`; `effekte/treffer`, `besiegt` und der Spielstein als Trophäe |
| Tod auf See | `figuren/feluke-<farbe>/untergang`, `effekte/tod` |
| Zweikampf | `szenen/zweikampf`, `portraets/<farbe>` beider Spieler, `effekte/duell` |

Bei Piraten bedeutet Wurf 1 den Verlust des Besitzes, nicht den Tod: dort `effekte/blitz` statt `effekte/tod`.

Feluken blicken nach rechts, Gegner nach links. Für die andere Richtung mit `scaleX(-1)` spiegeln, der Anker spiegelt mit. Farben: `rot`, `blau`, `gelb`, `gruen`, `weiss`.

## Szenen, Zeichen, Bedienelemente

- `szenen/` (480 × 270): je ein Bild für die 19 Musikthemen, Zuordnung im Manifest unter `musik`
- `zeichen/` (64 × 56): die Symbole von S. 11 einzeln, für Klartext neben den Karten
- `ui/`: `tafel` und `knopf-*` für `border-image` (Schnittmaß im Manifest unter `schnitt`), `logo`

## Neu bauen

Die SVGs werden aus `packages/art/` erzeugt und nicht von Hand geändert.

```bash
python3 packages/art/bau.py                   # alles, rund 35 Sekunden
python3 packages/art/bau.py karten/gruen/01   # nur ein Teil
python3 packages/art/pruefen.py               # Vollständigkeit, Manifest, Kartenwerte
```

Nötig sind numpy, Pillow, `resvg` und beim Bau die Schriften Liberation Sans und Nimbus Roman.

| Datei | Inhalt |
|---|---|
| `pinsel.py` | Strich, Fläche, Schraffur, Pixelraster, SVG-Ausgabe |
| `requisiten.py` | Landschaft, Waren, Schiffe, Städte, Menschen, Tiere |
| `zeichen.py`, `karten.py` | Symbole, Kartenrahmen und Symbolfelder |
| `motive.py` | die 50 Kartenmotive |
| `figuren.py`, `dinge.py`, `szenen.py` | Gegner; Material, Spielplan, Effekte, Porträts; Bühnenbilder |

## Offen

- `[[PLATZHALTER: Fotos der übrigen 48 Kartentypen – wer das Originalspiel besitzt]]`: Damit lassen sich die Motive einzeln nachziehen, Dateinamen und Code bleiben gleich.
- `[[PLATZHALTER: Foto des ganzen Spielplans – wer das Originalspiel besitzt]]`: Lage, Wege und Aussehen der Orte
- `[[PLATZHALTER: Fotos der Geldscheine und Kartenrückseiten – wer das Originalspiel besitzt]]`
- Die PNGs in `assets/images/symbole/` und `assets/images/tokens/` stammen aus einem früheren Stand, zeigen Ambra als Stein und werden hier nicht verwendet.
