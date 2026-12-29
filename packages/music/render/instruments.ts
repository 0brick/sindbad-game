/**
 * Instrumente und ihre Aufnahmen. Alle Quellen stehen unter CC0 1.0.
 * `samples.ts` lädt genau die hier beschriebenen Dateien.
 */

import type { SynthId } from './synth.ts'

export const repos = {
  vsco: 'sgossner/VSCO-2-CE@52ceb8232052f43e60090dbdccc6eff7d0252ac2',
  vcsl: 'sgossner/VCSL@7f9e4b50cf48d03092cbcb8091c77bc67cd81409',
  percussion: 'freepats/world-percussion@e54eb2912a0d6d4444ab205d52f778e27da0fc96',
  erhu: 'sfzinstruments/aliexpress-erhu@6615047b2fd06126877483e97b8bb4af9d00b080',
  cithara: 'sfzinstruments/cithara-barbarica@a47c10dc4a26538a8a56d31d3436488138292ca2',
  zither: 'sfzinstruments/hungarian_zither@973d9445ba890661a4f4cd8e417d36134fb5f337',
  voice: 'sfzinstruments/legato_vocal_tutorial@fac6461ee4c7f498b23246eced644616fa58d2ec',
  accordion: 'freepats/button-accordion-HN@d70d16456fd99305d1c24c612b205ab38846eb0f',
  bagpipe: 'freepats/bagpipe@496f2f6e82f226d650e270c0f0ad5febbebec249',
  padChoir: 'freepats/synth-pad-choir@b801f7fc3eee44f575cd480750aea4f6a16a07a9',
  cello: 'sfzinstruments/karoryfer-bigcat.cello@6fd75fbfc1dbb3109bf26220ba1adea46188a18b',
  guitar: 'freepats/spanish-classical-guitar@6f4eb1b092acc88f5448cea1a0001bd07b971af8',
} as const

export interface Instrument {
  /** Quelle: Repo-Kürzel und Verzeichnis */
  repo: keyof typeof repos
  dir: string
  /** Welche Dateien, von leise nach laut geordnet */
  layers: RegExp[]
  /**
   * sus: gehaltener Ton, wird bei Bedarf verlängert
   * pluck: klingt von selbst aus
   * hit: Schlag ohne Tonhöhe
   */
  kind: 'sus' | 'pluck' | 'hit'
  /** Sekunden bis zur vollen Lautstärke */
  attack?: number
  /** Ausklang nach Notenende in Sekunden */
  release?: number
  /** Bei gebundenen Noten so viel vom Anstrich oder Anblasen überspringen */
  legatoSkip?: number
  /** Vibrato: Tiefe in Halbtönen, Frequenz in Hz, Einsatz nach Sekunden */
  vibrato?: { depth: number; rate: number; delay: number }
  /** Mehrere leicht verstimmte Kopien: doppelte Saiten, kleiner Chor */
  unison?: { voices: number; cents: number; spread: number; delay: number }
  lowpass?: number
  highpass?: number
  /** Glockenfilter: Frequenz und Anhebung in dB */
  eq?: [number, number]
  /**
   * Wie die Aufnahme gestimmt wird. Standard ist die gemessene Grundfrequenz.
   * partial: stärkster Teilton nahe der Sollhöhe, für Stabspiele mit schiefen Obertönen
   * nominal: laut Dateiname, wenn die Messung unglaubwürdig weit abweicht
   */
  tuning?: 'partial' | 'nominal'
  /** Schläge um Halbtöne versetzen, z. B. für eine größere Trommel */
  transpose?: number
  /** Legt den lautesten Moment statt des Beginns auf die Zählzeit, für Anläufe */
  peakOnBeat?: boolean
}

const strings = { kind: 'sus', release: 0.35, legatoSkip: 0.12 } as const

export const instruments = {
  // Leitstimmen
  erhu: { repo: 'erhu', dir: 'Samples/sus', layers: [/_sus_/], kind: 'sus', attack: 0.03, release: 0.18, legatoSkip: 0.14, vibrato: { depth: 0.16, rate: 5.4, delay: 0.28 }, highpass: 180, lowpass: 6500, eq: [2600, -4.5] },
  recorder: { repo: 'vcsl', dir: 'Aerophones/Edge-blown Aerophones/Baroque Tenor Recorder/SusVib', layers: [/./], kind: 'sus', attack: 0.03, release: 0.16, legatoSkip: 0.1, highpass: 200 },
  ney: { repo: 'vcsl', dir: 'Aerophones/Edge-blown Aerophones/Baroque Bass Recorder/SusVib', layers: [/./], kind: 'sus', attack: 0.05, release: 0.22, legatoSkip: 0.12, highpass: 140 },
  flute: { repo: 'vsco', dir: 'Woodwinds/Flute/susvib', layers: [/./], kind: 'sus', attack: 0.03, release: 0.2, legatoSkip: 0.1, highpass: 200 },
  clarinet: { repo: 'vsco', dir: 'Woodwinds/Clarinet/susLong', layers: [/_v1_/, /_v2_/], kind: 'sus', attack: 0.02, release: 0.14, legatoSkip: 0.08, vibrato: { depth: 0.08, rate: 5, delay: 0.4 } },
  oboe: { repo: 'vsco', dir: 'Woodwinds/Oboe/Vib', layers: [/_v1_/, /_v3_/], kind: 'sus', attack: 0.02, release: 0.14, legatoSkip: 0.08 },
  bassoon: { repo: 'vsco', dir: 'Woodwinds/Bassoon/vib', layers: [/_v2_/], kind: 'sus', attack: 0.02, release: 0.14, legatoSkip: 0.08 },
  bassoonShort: { repo: 'vsco', dir: 'Woodwinds/Bassoon/stac', layers: [/_v1_/, /_v2_/], kind: 'pluck', release: 0.2 },
  chanter: { repo: 'bagpipe', dir: 'samples', layers: [/^[A-G]#?\d_31/], kind: 'sus', attack: 0.012, release: 0.08, legatoSkip: 0.05, lowpass: 5500, highpass: 250, eq: [2800, -4] },
  accordion: { repo: 'accordion', dir: '', layers: [/^Button.*[A-G]#?\d\.flac/], kind: 'sus', attack: 0.03, release: 0.1, legatoSkip: 0.06, lowpass: 6500 },
  psaltery: { repo: 'vcsl', dir: 'Chordophones/Zithers/Psaltery, Bowed and Plucked/LongBow', layers: [/./], kind: 'sus', attack: 0.06, release: 0.7, legatoSkip: 0.15, lowpass: 7000 },

  // Zupfinstrumente
  oud: { repo: 'guitar', dir: 'samples', layers: [/./], kind: 'pluck', release: 0.25, unison: { voices: 2, cents: 7, spread: 0.25, delay: 0.009 }, lowpass: 3800, highpass: 75 },
  cithara: { repo: 'cithara', dir: 'Samples/finger', layers: [/_rr[12]/], kind: 'pluck', release: 0.5 },
  qanun: { repo: 'zither', dir: 'Samples/mel', layers: [/_rr[12]/], kind: 'pluck', release: 0.4, highpass: 160 },
  santur: { repo: 'vcsl', dir: 'Chordophones/Zithers/Psaltery, Bowed and Plucked/Pluck', layers: [/./], kind: 'pluck', release: 0.9, unison: { voices: 2, cents: 6, spread: 0.4, delay: 0.006 } },
  harp: { repo: 'vcsl', dir: 'Chordophones/Composite Chordophones/Folk Harp', layers: [/_v2_/, /_v3_/], kind: 'pluck', tuning: 'nominal', release: 1.2 },
  strumstick: { repo: 'vcsl', dir: 'Chordophones/Composite Chordophones/Strumstick/Finger', layers: [/_vl1_/, /_vl2_/], kind: 'pluck', tuning: 'nominal', release: 0.2 },
  kalimba: { repo: 'vcsl', dir: 'Idiophones/Plucked Idiophones/Kalimba, Kenya', layers: [/./], kind: 'pluck', tuning: 'partial', release: 0.8 },
  balafon: { repo: 'vcsl', dir: 'Idiophones/Struck Idiophones/Balafon/Soft Mallet', layers: [/_vl1_/, /_vl2_/], kind: 'pluck', tuning: 'partial', release: 0.6 },
  marimba: { repo: 'vcsl', dir: 'Idiophones/Struck Idiophones/Marimba', layers: [/_soft_/, /_med_/], kind: 'pluck', tuning: 'partial', release: 0.6 },
  chimes: { repo: 'vcsl', dir: 'Idiophones/Struck Idiophones/Hand Chimes', layers: [/./], kind: 'pluck', release: 1.5 },
  glocken: { repo: 'vcsl', dir: 'Idiophones/Struck Idiophones/Glockenspiel', layers: [/_soft_/, /_medium_/], kind: 'pluck', tuning: 'partial', release: 1.2 },
  violinPizz: { repo: 'vsco', dir: 'Strings/Violin Section/Pizz', layers: [/_v1_/, /_v2_/], kind: 'pluck', tuning: 'nominal', release: 0.4 },
  celloPizz: { repo: 'vsco', dir: 'Strings/Cello Section/pizzT', layers: [/_v1_/, /_v2_/], kind: 'pluck', tuning: 'nominal', release: 0.5 },
  bassPizz: { repo: 'vsco', dir: 'Strings/Solo Contrabass/Pizz', layers: [/_v1_/], kind: 'pluck', tuning: 'nominal', release: 0.4 },

  // Klangbett
  violins: { repo: 'vsco', dir: 'Strings/Violin Section/susVib', layers: [/_v1/, /_v2/], ...strings, attack: 0.12, unison: { voices: 2, cents: 9, spread: 0.35, delay: 0.022 } },
  violas: { repo: 'vsco', dir: 'Strings/Viola Section/susvib', layers: [/_v1/, /_v2/], ...strings, attack: 0.15, unison: { voices: 2, cents: 9, spread: 0.35, delay: 0.022 } },
  cellos: { repo: 'vsco', dir: 'Strings/Cello Section/susvib', layers: [/_v1/, /_v3/], ...strings, attack: 0.12, unison: { voices: 2, cents: 9, spread: 0.35, delay: 0.022 } },
  bass: { repo: 'vsco', dir: 'Strings/Solo Contrabass/SusVib', layers: [/_v1/, /_v3/], ...strings, attack: 0.1 },
  violinTrem: { repo: 'vsco', dir: 'Strings/Violin Section/Trem', layers: [/_v1/, /_v2/], ...strings, attack: 0.2 },
  celloTrem: { repo: 'vsco', dir: 'Strings/Cello Section/trem', layers: [/_v1/, /_v2/], ...strings, attack: 0.2 },
  celloSpic: { repo: 'vsco', dir: 'Strings/Cello Section/spic', layers: [/_v1_/, /_v2_/], kind: 'pluck', release: 0.25 },
  violinSpic: { repo: 'vsco', dir: 'Strings/Violin Section/Spic', layers: [/_v1_/i, /_v2_/i], kind: 'pluck', release: 0.25 },
  horn: { repo: 'vsco', dir: 'Brass/F Horn/sus', layers: [/_v1_/, /_v2_/], kind: 'sus', attack: 0.08, release: 0.3, legatoSkip: 0.1 },
  tuba: { repo: 'vsco', dir: 'Brass/Tuba/sus', layers: [/_v1_/, /_v2_/], kind: 'sus', attack: 0.03, release: 0.2, legatoSkip: 0.08 },
  organ: { repo: 'vcsl', dir: "Aerophones/Edge-blown Aerophones/Renaissance Organ/8'", layers: [/./], kind: 'sus', attack: 0.08, release: 0.3, legatoSkip: 0.1, lowpass: 4500 },
  drone: { repo: 'bagpipe', dir: 'samples', layers: [/^drone/], kind: 'sus', attack: 0.4, release: 0.8, legatoSkip: 0.3, lowpass: 2200 },
  glass: { repo: 'vcsl', dir: 'Idiophones/Friction Idiophones/Wine Glasses/Sustains/Slow', layers: [/./], kind: 'sus', attack: 0.5, release: 1.2, legatoSkip: 0.5 },
  choir: { repo: 'voice', dir: 'Samples/vowel_sustain/a', layers: [/./], kind: 'sus', tuning: 'nominal', attack: 0.22, release: 0.5, legatoSkip: 0.15, unison: { voices: 5, cents: 14, spread: 0.8, delay: 0.05 }, lowpass: 2600, highpass: 170 },

  // Große Besetzung
  celloSolo: { repo: 'cello', dir: 'Samples/sus', layers: [/_mp_d/, /_mf_d/], kind: 'sus', attack: 0.06, release: 0.25, legatoSkip: 0.14, vibrato: { depth: 0.14, rate: 5.2, delay: 0.3 } },
  horns: { repo: 'vsco', dir: 'Brass/F Horn/sus', layers: [/_v1_/, /_v2_/, /_v3_/], kind: 'sus', attack: 0.09, release: 0.4, legatoSkip: 0.1, unison: { voices: 3, cents: 10, spread: 0.45, delay: 0.025 } },
  trombones: { repo: 'vsco', dir: 'Brass/Tenor Trombone/sus', layers: [/_v1_/, /_v2_/, /_v3_/], kind: 'sus', attack: 0.06, release: 0.35, legatoSkip: 0.1, unison: { voices: 3, cents: 9, spread: 0.45, delay: 0.02 } },
  violaSpic: { repo: 'vsco', dir: 'Strings/Viola Section/spic', layers: [/_v1_/, /_v2_/], kind: 'pluck', release: 0.25 },
  bassSpic: { repo: 'vsco', dir: 'Strings/Solo Contrabass/Spic', layers: [/_v1_/, /_v3_/], kind: 'pluck', release: 0.3 },
  choirHigh: { repo: 'padChoir', dir: 'samples', layers: [/./], kind: 'sus', attack: 0.5, release: 1, legatoSkip: 0.4, unison: { voices: 2, cents: 8, spread: 0.7, delay: 0.03 }, lowpass: 5000, highpass: 200 },

  // Schlagwerk
  taiko: { repo: 'vsco', dir: 'VSCO 1 Percussion/drums/other/ethnic/giant/mallet', layers: [/_mf_/, /_f+_/], kind: 'hit', transpose: -4, unison: { voices: 3, cents: 60, spread: 0.6, delay: 0.014 } },
  taikoHand: { repo: 'vsco', dir: 'VSCO 1 Percussion/drums/other/ethnic/giant/hand', layers: [/hit_mp/, /hit_f+_/], kind: 'hit', transpose: -2, unison: { voices: 2, cents: 60, spread: 0.7, delay: 0.012 } },
  drumRoll: { repo: 'vcsl', dir: 'Membranophones/Struck Membranophones/Bass Drum 2', layers: [/cresc_med/], kind: 'hit', peakOnBeat: true },
  cymbalRise: { repo: 'vcsl', dir: 'Idiophones/Struck Idiophones/Suspended Cymbal 1', layers: [/cresc_2s/], kind: 'hit', peakOnBeat: true },
  doum: { repo: 'percussion', dir: 'samples/Darbuka', layers: [/^doom/], kind: 'hit' },
  tak: { repo: 'percussion', dir: 'samples/Darbuka', layers: [/^tak/], kind: 'hit' },
  pa: { repo: 'percussion', dir: 'samples/Darbuka', layers: [/^pa/], kind: 'hit' },
  frameLow: { repo: 'vcsl', dir: 'Membranophones/Struck Membranophones/Frame Drum', layers: [/DrumL_Hit_v2/, /DrumL_Hit_v3/], kind: 'hit' },
  frameHigh: { repo: 'vcsl', dir: 'Membranophones/Struck Membranophones/Frame Drum', layers: [/DrumS_Hit_v2/, /DrumS_Hit_v3/], kind: 'hit' },
  frameMuted: { repo: 'vcsl', dir: 'Membranophones/Struck Membranophones/Frame Drum', layers: [/DrumS_HitMuted_v2/, /DrumS_HitMuted_v3/], kind: 'hit' },
  bigDrum: { repo: 'vcsl', dir: 'Membranophones/Struck Membranophones/Bass Drum 2', layers: [/hit_mp/, /hit_mf/], kind: 'hit' },
  shaker: { repo: 'vcsl', dir: 'Idiophones/Struck Idiophones/Shaker, Small', layers: [/HighFaster_(Down|Up)/], kind: 'hit' },
  tambourine: { repo: 'vcsl', dir: 'Idiophones/Struck Idiophones/Tambourine 1', layers: [/Shake/, /Hit/], kind: 'hit' },
  zills: { repo: 'vcsl', dir: 'Idiophones/Struck Idiophones/Finger Cymbals', layers: [/./], kind: 'hit' },
  nepalBells: { repo: 'vcsl', dir: 'Idiophones/Struck Idiophones/Hand Bells, Nepalese', layers: [/./], kind: 'hit' },
  bellTree: { repo: 'vcsl', dir: 'Idiophones/Struck Idiophones/Bell Tree/Stroke', layers: [/./], kind: 'hit' },
  claps: { repo: 'percussion', dir: 'samples/HandClap', layers: [/./], kind: 'hit' },
  castanets: { repo: 'percussion', dir: 'samples/Castanets', layers: [/./], kind: 'hit' },
  gong: { repo: 'vcsl', dir: 'Idiophones/Struck Idiophones/Gong 1', layers: [/gong_p\b/, /gong_mf\b/], kind: 'hit' },
  gongScrape: { repo: 'vcsl', dir: 'Idiophones/Struck Idiophones/Gong 1', layers: [/scrape/], kind: 'hit' },
  ocean: { repo: 'vcsl', dir: 'Membranophones/Other Membranophones/Ocean Drum', layers: [/./], kind: 'hit' },
} as const satisfies Record<string, Instrument>

export type SampleId = keyof typeof instruments
export type InstrumentId = SampleId | SynthId
