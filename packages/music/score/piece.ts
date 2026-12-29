import type { InstrumentId } from '../render/instruments.ts'
import type { spaces } from '../render/dsp.ts'
import { beats, chords, figure, melody, pad, type Hit, type Key, type Note } from '../render/notation.ts'

export interface Track {
  notes?: Note[]
  hits?: Hit[]
  inst?: InstrumentId
  kit?: Record<string, InstrumentId>
  /** Lautheit der Spur in LUFS vor dem Hall */
  level: number
  /** -1 links, 1 rechts */
  pan?: number
  /** Hallanteil */
  send?: number
  /** Eigener Raum statt dem des Stücks */
  space?: keyof typeof spaces
  /** Lautstärkeverlauf als Stützstellen [Takt, dB], dazwischen linear */
  arc?: [bar: number, db: number][]
  /** Klangfarbe: Höhen in dB anheben oder absenken */
  high?: number
}

export const stemNames = ['base', 'melody', 'drums', 'danger'] as const
export type StemName = (typeof stemNames)[number]

export interface Piece {
  id: string
  title: string
  bars: number
  key: Key
  /** Akkordfolge, Grundlage der großen Besetzung in `cinema.ts` */
  prog?: string
  space: keyof typeof spaces
  stems: Record<StemName, Track[]>
}

export interface Sting {
  id: string
  title: string
  bars: number
  space: keyof typeof spaces
  tracks: Track[]
}

type Options = Pick<Track, 'pan' | 'send' | 'high' | 'space' | 'arc'>

export const join = (...parts: string[]) => parts.map((p) => p.trim()).join('|')

/** Wiederholt eine Taktfolge, bis `bars` Takte voll sind. */
export const tile = (src: string, bars: number) => {
  const b = src.split('|')
  return Array.from({ length: bars }, (_, i) => b[i % b.length]).join('|')
}

/** Nur die Grundtöne einer Akkordfolge */
export const roots = (prog: string) => prog.split('|').map((c) => c.trim().split(/\s+/)[0]).join('|')

/** Baut die Spuren eines Stücks. Tonhöhen beziehen sich auf den Grundton plus `shift` Halbtöne. */
export const band = (key: Key) => {
  const at = (shift: number, scale = key.scale): Key => ({ ...key, tonic: key.tonic + shift, scale })
  return {
    play: (inst: InstrumentId, src: string, level: number, shift = 0, o: Options & { from?: number } = {}): Track =>
      ({ inst, notes: melody(src, at(shift), o.from ?? 0), level, ...o }),
    hold: (inst: InstrumentId, prog: string, level: number, shift = 0, o: Options & { from?: number } = {}): Track =>
      ({ inst, notes: pad(chords(prog, at(shift))).map((n) => ({ ...n, at: n.at + (o.from ?? 0) })), level, ...o }),
    figure: (inst: InstrumentId, prog: string, pattern: string, level: number, shift = 0, o: Options = {}): Track =>
      ({ inst, notes: figure(chords(prog, at(shift)), pattern, key.units), level, ...o }),
  }
}

export const darbuka = { D: 'doum', d: 'doum', T: 'tak', t: 'tak', K: 'pa', k: 'pa' } as const
export const frame = { B: 'frameLow', b: 'frameLow', H: 'frameHigh', h: 'frameMuted' } as const
export const small = {
  x: 'shaker', z: 'zills', J: 'tambourine', j: 'tambourine', c: 'claps', C: 'castanets', n: 'nepalBells', w: 'bellTree', o: 'ocean',
} as const
export const big = { G: 'bigDrum', g: 'bigDrum', Q: 'gong', q: 'gong', r: 'gongScrape' } as const

export const drum = (kit: Track['kit'], pattern: string, bars: number, level: number, o: Options = {}): Track =>
  ({ kit, hits: beats(pattern, bars), level, ...o })
