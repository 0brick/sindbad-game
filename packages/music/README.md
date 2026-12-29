# @sindbad/music

Adaptive Musik für das Spiel, ohne Abhängigkeiten. Themenliste und Zuordnung zu Spielmomenten: [docs/07-musik.md](../../docs/07-musik.md).

## Einbinden

Der Server liefert `packages/music/assets` unter `/music/` aus. Die Adressen enthalten eine Versionskennung, die Dateien dürfen daher dauerhaft im Cache liegen.

```ts
app.register(fastifyStatic, { root: musicAssets, prefix: '/music/', immutable: true, maxAge: '1y', decorateReply: false })
```

Im Spiel gibt es genau ein `Music`-Objekt:

```ts
import { Music } from '@sindbad/music'

const music = new Music({ baseUrl: '/music/' })

music.play('unknown-sea', 'calm')     // Thema und Stimmung
music.setMood('normal')               // sofort, ohne Themenwechsel

music.sting('danger')                 // Überfall: Einwurf sofort …
music.play('spider', 'danger')        // … Gegnerthema am nächsten Taktstrich

await music.say(clip)                // Sprachaufnahme (AudioBuffer), die Musik tritt dafür zurück

music.preload('spider', 'nhill')      // erreichbare Felder vorab laden
music.volume = 0                      // stumm, 0 bis 1
```

- `play`, `setMood` und `sting` dürfen jederzeit und beliebig oft aufgerufen werden, auch vor dem ersten Klick. Bei schnellen Wechseln gewinnt der letzte Aufruf.
- Beim Themenwechsel spielt das Modul von selbst einen Anlauf, der auf dem Taktstrich landet. Das Spiel muss dafür nichts tun.
- Kein Aufruf wirft einen Fehler. Fehlt eine Datei, läuft die bisherige Musik weiter und die Konsole zeigt eine Warnung.
- Browser erlauben Ton erst nach einer Eingabe. Das Modul startet von selbst beim ersten Klick oder Tastendruck. Nach einem Neuladen bleibt es also bis dahin still.
- `ThemeId`, `StingId` und `Mood` sind Typen, Tippfehler fallen beim Kompilieren auf.
- Die Content-Security-Policy braucht `connect-src 'self'`, weil die Dateien per `fetch` geladen werden.
- Geräusche können denselben AudioContext nutzen: `music.context`. Damit dekodiert man auch die Aufnahme für `say`. Ein `AbortSignal` als zweites Argument bricht sie ab.

## Größe

| | |
|---|---|
| Alle Dateien | rund 53 MB, geladen wird nur das gerade Nötige |
| Je Thema | 2,1 bis 3,4 MB Download, dekodiert 60 bis 95 MB Arbeitsspeicher |
| Gleichzeitig im Speicher | 3 Themen, einstellbar mit `cache`. Für schwache Handys `cache: 1`. |

Format ist Opus in WebM. Geprüft in Chromium und Firefox. **Safari ist nicht getestet.** Laut [WebKit-Fehlerbericht 238546](https://bugs.webkit.org/show_bug.cgi?id=238546) dekodiert es das Format ab macOS 12.3 und iOS 15.4.

## Ordner

| | |
|---|---|
| `src/` | Abspielmodul. `manifest.ts` wird erzeugt. |
| `assets/` | Fertige Audiodateien, `<thema>.<spur>.webm`, dazu `sting.*` und `rise.*` |
| `score/` | Partitur: Noten, Instrumente, Lautstärken |
| `render/` | Macht aus der Partitur Audiodateien |
| `demo/` | Hörprobe mit erzählter Geschichte, `npm run demo` |

## Musik ändern

Die Noten stehen als Kurzschrift in `score/`, erklärt in `render/notation.ts`. Die große Besetzung baut `score/cinema.ts` aus der Akkordfolge. Dort steht je Thema, wie wuchtig es klingt (`weight`, 0 bis 1). Gebraucht werden Node ab 22.18 und ffmpeg.

```bash
npm run samples               # einmalig, lädt Instrumente nach .samples/ (rund 4 GB inklusive Zwischendateien)
npm run render -- basra duel  # nur diese Stücke, ohne Namen alle
npm test
```

Das Ergebnis ist reproduzierbar, jede Zufallsabweichung hat einen festen Startwert. Ein neues Thema braucht einen Eintrag in `score/` und in `cinema.ts`, danach kennt das Abspielmodul es automatisch.

## Erzähler ändern

Text, Regieanweisung, Pausen und Musik der Geschichte stehen in `demo/story.ts`, die fertigen Aufnahmen in `demo/voice/`.

```bash
npm run voice                     # spricht alle Sätze neu, die sich geändert haben, und mischt ab
npm run voice -- threat --take=4  # Probeaufnahme nach .voice/takes/
```

Beim ersten Aufruf lädt das Skript Sprachmodell und Laufzeit nach `.voice/` (rund 3,6 GB, mit Prüfsumme). Es ist für Linux auf x86-64 eingerichtet und braucht keine Grafikkarte. Ein Satz dauert auf einem Laptop etwa eine Minute. Gefällt eine Probeaufnahme, kommt ihre Nummer als `take` in `story.ts`.

Alle Sätze ahmen `render/narrator.flac` nach. Diese Stimme ist aus einer Beschreibung entworfen und gehört keiner echten Person. Die vorliegenden Aufnahmen entstanden mit einer auf 8 Bit verkleinerten Fassung des Klangteils (`SPEECH_MMPROJ`). Mit der Standardfassung klingen neue Aufnahmen daher geringfügig anders.

## Herkunft

Alle Melodien sind für dieses Projekt geschrieben. Die Instrumentenaufnahmen stehen unter CC0 1.0 und verlangen keine Namensnennung: [VSCO 2 CE](https://github.com/sgossner/VSCO-2-CE), [VCSL](https://github.com/sgossner/VCSL), [Erhu](https://github.com/sfzinstruments/aliexpress-erhu), [Cithara](https://github.com/sfzinstruments/cithara-barbarica), [Zither](https://github.com/sfzinstruments/hungarian_zither), [Stimme](https://github.com/sfzinstruments/legato_vocal_tutorial), [Akkordeon](https://github.com/freepats/button-accordion-HN), [Dudelsack](https://github.com/freepats/bagpipe), [Solocello](https://github.com/sfzinstruments/karoryfer-bigcat.cello), [Chorfläche](https://github.com/freepats/synth-pad-choir), [Gitarre](https://github.com/freepats/spanish-classical-guitar), [Schlagwerk](https://github.com/freepats/world-percussion). Die genauen Stände stehen in `render/instruments.ts`.

Die Erzählerstimme ist synthetisch, erzeugt mit [VoxCPM2](https://huggingface.co/openbmb/VoxCPM2) (Apache-2.0) über [llama.cpp](https://github.com/ggml-org/llama.cpp) (MIT).

Einige Instrumente sind Nachbildungen: Die Oud ist eine doppelt gesetzte Gitarre, die Ney eine Bassblockflöte, Qanun und Santur sind Zither und Psalter, die Fidel ist eine Erhu. Die Synthesizerklänge berechnet `render/synth.ts`.
