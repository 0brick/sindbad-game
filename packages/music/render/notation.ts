/**
 * Kurzschrift für Noten.
 *
 * Melodie: `5*3 6 5~*2 | 4 3/ 2. 1' _ -`
 *   Ziffer   Tonstufe in der Skala des Stücks, davor # oder b für Vorzeichen
 *   ' und ,  Oktave höher oder tiefer
 *   *n       Dauer in Zähleinheiten (Standard 1)
 *   _        Pause
 *   ~        Pralltriller      t  Triller
 *   /        von unten hineingleiten
 *   .        kurz              !  betont
 *   1+3+5    Akkord
 *   |        Taktstrich, die Summe jedes Taktes wird geprüft
 *
 * Schlagwerk: `D.T.|DDT.` Jedes Zeichen ist ein gleich langer Teil des Taktes.
 */

/** Jeder Takt jedes Stücks dauert gleich lang. Darauf beruhen alle Übergänge. */
export const BAR_SECONDS = 2.5

export interface Note {
  /** Beginn und Dauer in Takten */
  at: number
  dur: number
  midi: number
  vel: number
  ornament?: 'mordent' | 'trill' | 'scoop'
  /** Obere Nebennote für Triller */
  aux?: number
  short?: boolean
  /** Schließt ohne Lücke an die vorige Note an */
  legato?: boolean
}

export interface Hit { at: number; char: string; vel: number }

export const scales = {
  dur: [0, 2, 4, 5, 7, 9, 11],
  mixolydisch: [0, 2, 4, 5, 7, 9, 10],
  dorisch: [0, 2, 3, 5, 7, 9, 10],
  moll: [0, 2, 3, 5, 7, 8, 10],
  harmonisch: [0, 2, 3, 5, 7, 8, 11],
  phrygisch: [0, 1, 3, 5, 7, 8, 10],
  lokrisch: [0, 1, 3, 5, 6, 8, 10],
  pentatonik: [0, 3, 5, 7, 10],
  hijaz: [0, 1, 4, 5, 7, 8, 10],
  hijazkar: [0, 1, 4, 5, 7, 8, 11],
  nikriz: [0, 2, 3, 6, 7, 9, 10],
  // Maqamat mit Vierteltönen
  bayati: [0, 1.5, 3, 5, 7, 8, 10],
  saba: [0, 1.5, 3, 4, 7, 8, 10],
} as const

export interface Key { tonic: number; scale: readonly number[]; units: number }

const TONE = /^(#|b)?([1-7])('+|,+|)/

function degree(token: string, key: Key): { midi: number; rest: string } {
  const m = TONE.exec(token)
  if (!m) throw new Error(`Unlesbare Note „${token}“`)
  const step = Number(m[2]) - 1
  if (step >= key.scale.length) throw new Error(`Stufe ${m[2]} fehlt in der Skala („${token}“)`)
  const octave = m[3].startsWith(',') ? -m[3].length : m[3].length
  return { midi: key.tonic + key.scale[step] + 12 * octave + (m[1] === '#' ? 1 : m[1] === 'b' ? -1 : 0), rest: token.slice(m[0].length) }
}

export function melody(src: string, key: Key, startBar = 0): Note[] {
  const out: Note[] = []
  src.trim().split('|').forEach((bar, b) => {
    let at = 0
    for (const token of bar.trim().split(/\s+/).filter(Boolean)) {
      const [body, length] = token.split('*')
      const dur = length ? Number(length) : 1
      if (!(dur > 0)) throw new Error(`Unlesbare Dauer „${token}“`)
      if (body !== '_') {
        const start = startBar + b + at / key.units
        const prev = out.at(-1)
        for (const tone of body.split('+')) {
          const { midi, rest } = degree(tone, key)
          const above = key.scale.map((s) => ((((key.tonic + s - midi) % 12) + 12) % 12)).filter((d) => d > 0.4)
          if (/[^~t/.!]/.test(rest)) throw new Error(`Unlesbarer Zusatz „${token}“`)
          out.push({
            at: start, dur: dur / key.units, midi,
            vel: (rest.includes('!') ? 0.95 : 0.72) + (at === 0 ? 0.08 : 0),
            ornament: rest.includes('~') ? 'mordent' : rest.includes('t') ? 'trill' : rest.includes('/') ? 'scoop' : undefined,
            aux: midi + Math.min(...above),
            short: rest.includes('.'),
            legato: !!prev && !prev.short && !rest.includes('!') && Math.abs(prev.at + prev.dur - start) < 1e-6,
          })
        }
      }
      at += dur
    }
    if (Math.abs(at - key.units) > 1e-6) throw new Error(`Takt ${b + 1} hat ${at} statt ${key.units} Einheiten: „${bar.trim()}“`)
  })
  return out
}

/** Akkorde je Takt, z. B. `1 3 5 | 4, 6, 1`. Gleiche Töne werden über Taktstriche gehalten. */
export function chords(src: string, key: Key): number[][] {
  return src.trim().split('|').map((bar) => bar.trim().split(/\s+/).map((t) => degree(t, key).midi))
}

export function pad(prog: number[][], vel = 0.6): Note[] {
  const out: Note[] = []
  prog.forEach((chord, bar) => {
    for (const midi of chord) {
      const held = out.find((n) => n.midi === midi && Math.abs(n.at + n.dur - bar) < 1e-6 && n.dur < 2)
      if (held) held.dur++
      else out.push({ at: bar, dur: 1, midi, vel, legato: false })
    }
  })
  return out
}

/** Begleitfigur: a, b, c, d stehen für die Akkordtöne von unten, sonst gilt die Melodieschrift. */
export function figure(prog: number[][], patterns: string, units: number): Note[] {
  const bars = patterns.split('|').map((p) => p.trim())
  const out: Note[] = []
  prog.forEach((chord, bar) => {
    let at = 0
    for (const token of bars[bar % bars.length].split(/\s+/)) {
      const [body, length] = token.split('*')
      const dur = length ? Number(length) : 1
      if (body !== '_') {
        for (const part of body.split('+')) {
          const m = /^([a-d])('+|,+|)(\.?)(!?)$/.exec(part)
          if (!m) throw new Error(`Unlesbare Figur „${token}“`)
          const i = m[1].charCodeAt(0) - 97
          const base = chord[i % chord.length] + 12 * Math.floor(i / chord.length)
          out.push({
            at: bar + at / units, dur: dur / units,
            midi: base + 12 * (m[2].startsWith(',') ? -m[2].length : m[2].length),
            vel: (m[4] ? 0.85 : 0.62) + (at === 0 ? 0.1 : 0), short: !!m[3],
          })
        }
      }
      at += dur
    }
    if (Math.abs(at - units) > 1e-6) throw new Error(`Figur hat ${at} statt ${units} Einheiten: „${bars[bar % bars.length]}“`)
  })
  return out
}

/** Schlagmuster, wird bis `bars` wiederholt. Großbuchstaben sind laut, kleine leise. */
export function beats(src: string, bars: number): Hit[] {
  const patterns = src.trim().split('|').map((p) => p.replace(/\s+/g, ''))
  const out: Hit[] = []
  for (let b = 0; b < bars; b++) {
    const p = patterns[b % patterns.length]
    ;[...p].forEach((char, i) => {
      if (char !== '.') out.push({ at: b + i / p.length, char, vel: char === char.toLowerCase() ? 0.45 : i === 0 ? 0.95 : 0.8 })
    })
  }
  return out
}
