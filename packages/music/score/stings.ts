import { scales } from '../render/notation.ts'
import { band, big, drum, small, type Sting, type Track } from './piece.ts'

const minor = { tonic: 62, scale: scales.moll, units: 12 }
const major = { tonic: 62, scale: scales.dur, units: 12 }
const m = band(minor), M = band(major), h = band({ ...minor, scale: scales.hijaz })
const saal = { space: 'saal' } as const

const epic = { T: 'taiko', t: 'taikoHand', U: 'boom', R: 'drumRoll', C: 'cymbalRise', N: 'riser' } as const
const hits = (level: number, ...list: [bar: number, char: string, vel: number][]): Track =>
  ({ kit: epic, level, send: 0.4, ...saal, hits: list.map(([at, char, vel]) => ({ at, char, vel })) })
const low = (level: number, ...list: [bar: number, dur: number, midi: number][]): Track[] => [
  { inst: 'growl', level, send: 0.3, ...saal, notes: list.map(([at, dur, midi]) => ({ at, dur, midi, vel: 0.9 })) },
  { inst: 'sub', level: level - 1, send: 0, notes: list.map(([at, dur, midi]) => ({ at, dur, midi: midi - 12, vel: 0.9 })) },
]

/** Kurze Einwürfe, die über jedes laufende Thema passen: alle kreisen um D und A. */
export function stings(): Sting[] {
  return [
    { id: 'danger', title: 'Gefahr', bars: 2, space: 'saal', tracks: [
      hits(-19, [0, 'T', 1], [0, 'U', 1], [0.25, 't', 0.6], [0.5, 'T', 0.9], [0.75, 't', 0.7], [0.875, 't', 0.8], [1, 'T', 1], [1, 'U', 0.8]),
      ...low(-21, [0, 0.45, 38], [0.5, 0.35, 39], [1, 0.5, 38]),
      m.play('trombones', '1!*6 b2!*6 | 1!*6 _*6', -21, -12, { pan: 0.3, send: 0.45 }),
      m.play('horns', '5!*6 b6!*6 | 5!*6 _*6', -22, -12, { pan: -0.3, send: 0.45 }),
      m.play('violinTrem', '1+b2*12 | 1+b2*6 _*6', -25, 12, { pan: -0.2, send: 0.45 }),
      m.play('celloSpic', '1! 1 1 1! 1 1 b2! 1 1 b2! 1 1 | 1! _*11', -21, -24, { pan: 0.35, send: 0.3 }),
      m.play('violaSpic', '1! 1 1 1! 1 1 b2! 1 1 b2! 1 1 | 1! _*11', -23, -12, { pan: 0.1, send: 0.35 }),
      m.play('violinSpic', '1! 1 1 1! 1 1 b2! 1 1 b2! 1 1 | 1! _*11', -24, 0, { pan: -0.4, send: 0.35 }),
    ] },
    { id: 'escaped', title: 'Entkommen', bars: 3, space: 'saal', tracks: [
      M.play('recorder', '_*2 5 6*2 5 3*2 2 1*3 | 1*9 _*3 | _*12', -22, 12, { send: 0.45 }),
      M.play('celloSolo', '5*3 4*3 3*3 2*3 | 1*12 | _*12', -23, -12, { pan: 0.25, send: 0.45 }),
      M.play('harp', "5' 3' 1' 5 3 1 5, 3 5 1' _*2 | 1+5+3'*6 _*6 | _*12", -24, 0, { pan: 0.35, send: 0.45 }),
      M.play('violins', '1+3*6 4+6*6 | 3+5*12 | _*12', -25, 12, { pan: -0.4, send: 0.55 }),
      M.play('violas', '5*6 6*6 | 5*12 | _*12', -26, -12, { pan: 0.1, send: 0.5 }),
      M.play('warm', '1+5*6 4+6*6 | 1+5*9 _*3 | _*12', -27, -12, { send: 0.3 }),
      M.play('sub', '1*6 4,*6 | 1*9 _*3 | _*12', -28, -24, { send: 0 }),
    ] },
    { id: 'trophy', title: 'Ungeheuer besiegt', bars: 4, space: 'saal', tracks: [
      hits(-20, [0, 'T', 1], [0, 'U', 0.8], [0.25, 'T', 0.8], [0.5, 'T', 0.9], [0.75, 't', 0.8], [0.875, 'T', 0.9], [1, 'T', 1], [1, 'U', 1], [1, 'C', 0.9], [1, 'R', 0.7]),
      M.play('horns', "1! 1 1 5!*3 6 6 5 5*3 | 1'*12 | _*12 | _*12", -19.5, -12, { pan: -0.3, send: 0.45 }),
      M.play('trombones', '1!*3 1*3 4*3 5*3 | 1+5*12 | _*12 | _*12', -21, -12, { pan: 0.3, send: 0.45 }),
      M.play('violins', "1! 1 1 5!*3 6 6 5 5*3 | 1'+3'*12 | _*12 | _*12", -21, 12, { pan: -0.4, send: 0.5 }),
      M.play('erhu', "1 1 1 5*3 6 6 5 5*3 | 1'*12 | _*12 | _*12", -23, 0, { pan: 0.1, send: 0.35 }),
      M.play('cellos', '1*6 4*3 5*3 | 1+5*12 | _*12 | _*12', -22, -24, { pan: 0.4, send: 0.4 }),
      M.play('choirHigh', '1+5*6 1+4*3 2+5*3 | 1+3+5*12 | _*12 | _*12', -25, 0, { send: 0.6 }),
      M.play('sub', '1*6 4*3 5*3 | 1*12 | _*12 | _*12', -24, -36, { send: 0 }),
      drum(small, '............ | z.....w.....', 2, -34, { send: 0.4 }),
    ] },
    { id: 'treasure', title: 'Schatz', bars: 3, space: 'saal', tracks: [
      h.play('qanun', "1 3 5 1' 3' 5' 1''*6 | _*12 | _*12", -21, 12, { pan: -0.25, send: 0.4 }),
      h.play('glocken', "_*3 1 3 5 1'*6 | 5 3 1 _*9 | _*12", -28, 24, { pan: 0.35, send: 0.5 }),
      h.play('harp', "1 5 1' 3' 5' 1'' _*6 | _*12 | _*12", -24, -12, { pan: 0.2, send: 0.45 }),
      M.play('violins', '_*6 1+3+5*6 | 1+3+5*9 _*3 | _*12', -25, 12, { pan: -0.35, send: 0.55 }),
      M.play('warm', '1+5*12 | 1+5*6 _*6 | _*12', -27, -12, { send: 0.3 }),
      M.play('sub', '_*6 1*6 | 1*6 _*6 | _*12', -28, -24, { send: 0 }),
      drum(small, 'w...........', 1, -31, { pan: 0.3, send: 0.35 }),
    ] },
    { id: 'loss', title: 'Verlust', bars: 3, space: 'saal', tracks: [
      h.play('celloSolo', '5*2 4 3*2 2 1*6 | 1*3 _*9 | _*12', -20, -12, { pan: 0.15, send: 0.4 }),
      h.play('bassoon', '5*2 4 3*2 2 1*6 | _*12 | _*12', -23, -12, { pan: -0.2, send: 0.35 }),
      m.play('violas', '1+5*6 1+4*6 | 1+3*9 _*3 | _*12', -25, -12, { pan: -0.1, send: 0.5 }),
      m.play('trombones', '_*6 1*6 | 1*6 _*6 | _*12', -26, -12, { pan: 0.3, send: 0.45 }),
      m.play('sub', '_*6 1*6 | 1*6 _*6 | _*12', -25, -24, { send: 0 }),
      hits(-26, [0.5, 'T', 0.6], [0.5, 'U', 0.6]),
    ] },
    { id: 'death', title: 'Tod', bars: 5, space: 'saal', tracks: [
      drum(big, 'Q...', 1, -25, { send: 0.3 }),
      hits(-22, [0, 'U', 1], [0, 'T', 0.8], [2, 'T', 0.5]),
      m.play('celloSolo', '_*3 1*3 5*6 | 6*2 5 4*2 3 1*6 | _*12 | _*12 | _*12', -20, 0, { pan: 0.1, send: 0.5 }),
      m.play('violins', '1+3*12 | 1+3*6 7,+2*6 | 1*9 _*3 | _*12 | _*12', -26, 12, { pan: -0.4, send: 0.6 }),
      m.play('cellos', '1+5*12 | 6,+3*6 1+5*6 | 1+5*9 _*3 | _*12 | _*12', -24, -12, { pan: 0.35, send: 0.5 }),
      m.play('choir', '1+5*12 | 6,+3*6 1+5*6 | 1*9 _*3 | _*12 | _*12', -23, -24, { pan: 0.1, send: 0.65 }),
      m.play('choirHigh', '_*12 | 3+6*6 2+5*6 | 1+5*9 _*3 | _*12 | _*12', -27, 0, { send: 0.6 }),
      m.play('sub', '1*12 | 6,*6 1*6 | 1*9 _*3 | _*12 | _*12', -25, -24, { send: 0 }),
    ] },
    { id: 'turn', title: 'Du bist am Zug', bars: 2, space: 'saal', tracks: [
      m.play('qanun', "1 5 1'*4 _*6 | _*12", -22, 12, { pan: -0.2, send: 0.4 }),
      m.play('cithara', "1 5 1'*4 _*6 | _*12", -24, 0, { pan: 0.25, send: 0.35 }),
      m.play('celloPizz', '1*6 _*6 | _*12', -24, -24, { pan: 0.1, send: 0.35 }),
      m.play('violins', '_*2 1+5*6 _*4 | _*12', -29, 12, { pan: -0.35, send: 0.6 }),
    ] },
    { id: 'story', title: 'Erzählung', bars: 3, space: 'nebel', tracks: [
      m.play('ney', '5/*2 4 5*3 7*2 5 4 5*2 | _*12 | _*12', -20, 0, { send: 0.45 }),
      m.play('harp', "1 5 1' 3' 5' _ 4 1' 2' _*3 | 1+5+1'*6 _*6 | _*12", -23, -12, { pan: 0.35, send: 0.45 }),
      m.play('violas', '1+5*6 7,+4*6 | 1+5*9 _*3 | _*12', -26, 0, { pan: -0.3, send: 0.5 }),
      m.play('warm', '1+5*6 7,+4*6 | 1+5*6 _*6 | _*12', -28, -12, { send: 0.3 }),
      m.play('choir', '1*6 7,*6 | 1*9 _*3 | _*12', -28, -12, { send: 0.6 }),
    ] },
  ]
}

/**
 * Anläufe für Themenwechsel. Der erste Takt baut sich auf, sein Ende ist der Taktstrich,
 * auf dem das neue Thema einsetzt. Das Abspielmodul startet sie passend später.
 */
export function rises(): Sting[] {
  const swell: Track['arc'] = [[0, -24], [0.5, -10], [0.98, 0], [1, 0], [3, 0]]
  return [
    { id: 'calm', title: 'Anlauf ruhig', bars: 3, space: 'saal', tracks: [
      { kit: epic, level: -27, send: 0.5, ...saal, hits: [{ at: 1, char: 'C', vel: 0.8 }] },
      m.play('harp', "_*4 1 4 5 1' 4' 5' 1'' 4'' | 5''*3 _*9 | _*12", -27, -12, { pan: 0.25, send: 0.5 }),
      m.play('violins', '1+5*12 | _*12 | _*12', -27, 12, { pan: -0.35, send: 0.6, arc: swell }),
      { inst: 'riser', level: -33, send: 0.3, notes: [{ at: 0, dur: 1, midi: 60, vel: 0.8 }] },
      { kit: epic, level: -30, send: 0.3, hits: [{ at: 1, char: 'U', vel: 0.8 }] },
    ] },
    { id: 'danger', title: 'Anlauf Gefahr', bars: 3, space: 'saal', tracks: [
      hits(-21, [1, 'R', 0.9], [1, 'C', 0.9], [0.75, 't', 0.6], [0.875, 'T', 0.7], [1, 'T', 1], [1, 'U', 1]),
      m.play('violinTrem', '1+b2*12 | _*12 | _*12', -23, 12, { pan: -0.3, send: 0.5, arc: swell }),
      m.play('celloTrem', '1+5*12 | _*12 | _*12', -23, -12, { pan: 0.3, send: 0.45, arc: swell }),
      m.play('trombones', '1+5*12 | _*12 | _*12', -23, -12, { pan: 0.2, send: 0.45, arc: swell }),
      { inst: 'riser', level: -26, send: 0.3, notes: [{ at: 0, dur: 1, midi: 60, vel: 0.9 }] },
      { inst: 'growl', level: -26, send: 0.3, notes: [{ at: 1, dur: 0.5, midi: 38, vel: 0.9 }] },
    ] },
  ]
}
