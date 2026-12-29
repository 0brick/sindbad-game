/**
 * Erweitert ein Kammerstück zur großen Besetzung: Fundament, breite Streicher, pulsierende
 * Ostinati, Blech, Taikos und ein Bogen, der sich über die Schleife aufbaut.
 * Die Melodie des Stücks bleibt unverändert und bekommt im letzten Abschnitt Verstärkung.
 */
import type { InstrumentId } from '../render/instruments.ts'
import { chords, figure, pad, scales, type Hit, type Note } from '../render/notation.ts'
import type { Piece, StemName, Track } from './piece.ts'

export interface Cinema {
  /** 0 intim, 1 volle Wucht */
  weight: number
  /** Ostinato der Celli über den Akkordtönen, eine Taktlänge */
  pulse: string
  /** Wer die Melodie im letzten Abschnitt mitspielt: Instrument, Halbtöne, Pegel */
  lift: [inst: InstrumentId, shift: number, level: number][]
  /** Akkorde, falls das Stück selbst keine Folge angibt */
  prog?: string
  /** Skala der Akkorde, falls sie von der Melodie abweicht */
  scale?: readonly number[]
}

const fold = (midi: number, lo: number) => lo + ((((midi - lo) % 12) + 12) % 12)
const SECTION = 8

export function cinematic(p: Piece, c: Cinema): Piece {
  const written = chords(c.prog ?? p.prog!, { ...p.key, scale: c.scale ?? p.key.scale })
  if (written.length !== p.bars) throw new Error(`${p.id}: ${written.length} Akkorde für ${p.bars} Takte`)
  // Haltetöne des Stücks haben Vorrang: Akkordtöne, die sich an ihnen reiben, entfallen
  const own = p.stems.base.flatMap((t) => t.notes ?? []).filter((n) => n.dur >= 0.95)
  const held = (bar: number) => own.filter((n) => Math.min(n.at + n.dur, bar + 1) - Math.max(n.at, bar) > 0.2).map((n) => n.midi)
  const rubs = (midi: number, bar: number) => held(bar).some((h) => { const d = Math.abs(fold(midi - h, -6)); return d > 0.4 && d < 1.6 })
  const prog = written.map((ch, bar) => {
    const kept = held(bar).some((h) => fold(h - ch[0], 0) === 0)
    const root = rubs(ch[0], bar) && !kept ? Math.min(...held(bar)) : ch[0]
    return [root, ...ch.slice(1).filter((m) => !rubs(m, bar))]
  })
  const lvl = (level: number, range = 8) => level + (c.weight - 1) * range
  const last = p.bars - SECTION
  /** Akkorde in feste Lage gefaltet: gemeinsame Töne bleiben liegen, Stimmen gehen kleine Wege */
  const voiced = (lo: number) => prog.map((ch) => [...new Set(ch.map((m) => fold(m, lo)))].sort((a, b) => a - b))
  const root = (lo: number) => prog.map((ch) => [fold(ch[0], lo)])
  const every = (n: number, make: (bar: number) => Hit): Hit[] => Array.from({ length: p.bars / n }, (_, i) => make(i * n))
  const add: Record<StemName, Track[]> = { base: [], melody: [], drums: [], danger: [] }
  const grow: Track['arc'] = p.bars > 16 ? [[0, -8], [7, -5], [8, -4], [16, 0], [p.bars, 0]] : [[0, -6], [8, -1], [p.bars, 0]]
  const late: Track['arc'] = p.bars > 16 ? [[0, -40], [6, -18], [8, -7], [15, -4], [16, 0], [p.bars, 0]] : [[0, -14], [6, -9], [8, -1], [p.bars, 0]]
  const saal = { space: 'saal' } as const

  // Klangbett: Tiefe, Wärme und eine hohe Streicherdecke, die sich langsam öffnet
  add.base.push(
    { inst: 'sub', notes: pad(root(26)), level: lvl(-27, 6), send: 0 },
    { inst: 'warm', notes: pad(voiced(50)), level: lvl(-29, 5), send: 0.3, ...saal },
    { inst: 'bass', notes: pad(root(31)), level: lvl(-28), pan: 0.12, send: 0.35, ...saal },
    { inst: 'cellos', notes: pad(voiced(43)), level: lvl(-28), pan: 0.4, send: 0.45, ...saal },
    { inst: 'violins', notes: pad(voiced(67)), level: lvl(-28), pan: -0.4, send: 0.55, arc: late, ...saal },
    { inst: 'choirHigh', notes: pad(voiced(60)), level: lvl(-31), send: 0.6, arc: late, ...saal },
  )

  // Rhythmus: Streicherpuls und Taikos, die mit jedem Abschnitt wachsen
  const pulse = figure(prog.map((ch, bar) => { const r = fold(ch[0], 36); return [r, rubs(r + 7, bar) ? r : r + 7, r + 12] }), c.pulse, p.key.units)
  const beat = (at: number, char: string, vel: number): Hit => ({ at, char, vel })
  add.drums.push(
    { inst: 'celloSpic', notes: pulse, level: lvl(-26), pan: 0.35, send: 0.35, arc: grow, ...saal },
    { inst: 'violaSpic', notes: pulse.map((n) => ({ ...n, midi: n.midi + 12, vel: n.vel * 0.9 })), level: lvl(-29), pan: -0.25, send: 0.4, arc: late, ...saal },
    { kit: { T: 'taiko', H: 'taikoHand' }, level: lvl(-26), send: 0.45, arc: grow, ...saal,
      hits: every(2, (b) => beat(b, 'T', 0.8)).concat(every(2, (b) => beat(b + 1, 'H', 0.55)), every(4, (b) => beat(b + 3.5, 'H', 0.7)), every(4, (b) => beat(b + 3.75, 'T', 0.6))) },
    { kit: { U: 'boom' }, level: lvl(-27, 6), send: 0.1, hits: every(SECTION, (b) => beat(b, 'U', 0.9)) },
    // Anläufe, deren Höhepunkt genau auf den nächsten Abschnitt fällt
    { kit: { C: 'cymbalRise', R: 'drumRoll' }, level: lvl(-31), send: 0.4, ...saal,
      hits: every(SECTION, (b) => beat(b + SECTION, 'C', 0.8)).concat(every(SECTION, (b) => beat(b + SECTION, 'R', 0.7))) },
  )

  // Gefahr: dasselbe Ostinato in vier Lagen, Blechsatz, Taikos
  const danger = p.stems.danger
  const ost = danger.find((t) => t.inst === 'celloSpic')
  const shifted = (t: Track, inst: InstrumentId, by: number, level: number, pan: number): Track =>
    ({ inst, notes: t.notes!.map((n) => ({ ...n, midi: n.midi + by, aux: n.aux && n.aux + by })), level: lvl(level, 5), pan, send: 0.4, ...saal })
  if (ost) add.danger.push(shifted(ost, 'bassSpic', 0, -25, 0.1), shifted(ost, 'violaSpic', 12, -26, 0.15), shifted(ost, 'violinSpic', 24, -29, -0.4))
  const line = danger.find((t) => t.inst && ['horn', 'tuba', 'bassoon', 'organ'].includes(t.inst))
  if (line) {
    add.danger.push(shifted(line, 'horns', 0, -25, -0.3))
    const low = line.notes!.map((n): Note => ({ ...n, midi: fold(n.midi, 41), aux: undefined }))
    add.danger.push({ inst: 'trombones', notes: low, level: lvl(-24, 5), pan: 0.3, send: 0.45, ...saal })
  }
  const trem = danger.find((t) => t.inst === 'violinTrem' || t.inst === 'celloTrem')
  if (trem) add.danger.push(shifted(trem, 'violinTrem', trem.inst === 'celloTrem' ? 24 : 12, -31, -0.35))
  const drums = danger.find((t) => t.kit && 'G' in t.kit)
  add.danger.push(
    { inst: 'growl', level: lvl(-25, 6), send: 0.3, ...saal, notes: prog.flatMap((ch, b): Note[] => (b % 4 === 0 ? [{ at: b, dur: 1.6, midi: fold(ch[0], 36), vel: 0.9 }] : [])) },
    { inst: 'sub', level: lvl(-26, 5), send: 0, notes: prog.map((ch, b): Note => ({ at: b, dur: 0.45, midi: fold(ch[0], 26), vel: 0.9 })) },
    { kit: { U: 'boom' }, level: lvl(-26, 5), send: 0.1, hits: every(4, (b) => beat(b, 'U', 0.9)) },
    { kit: { R: 'drumRoll', C: 'cymbalRise' }, level: lvl(-28, 5), send: 0.35, ...saal, hits: every(SECTION, (b) => beat(b + SECTION, 'R', 0.8)).concat(every(SECTION, (b) => beat(b + SECTION, 'C', 0.8))) },
  )
  if (drums) add.danger.push({ kit: { G: 'taiko', g: 'taiko', B: 'taikoHand' }, hits: drums.hits, level: lvl(-22, 5), send: 0.4, ...saal })

  // Melodie: im letzten Abschnitt übernimmt ein Ensemble mit
  const lead = p.stems.melody
    .filter((t) => t.notes?.some((n) => n.at >= last))
    .sort((a, b) => b.level - a.level)[0]
  for (const [inst, by, level] of c.lift) {
    add.melody.push({
      inst, level, pan: by > 0 ? -0.3 : 0.3, send: 0.45, ...saal,
      notes: lead.notes!.filter((n) => n.at >= last - 1e-6).map((n) => ({ ...n, midi: n.midi + by, aux: n.aux && n.aux + by })),
    })
  }

  const stems = Object.fromEntries(Object.entries(p.stems).map(([k, v]) => [k, [...v, ...add[k as StemName]]])) as Piece['stems']
  return { ...p, stems }
}

const joined = (a: string, b: string) => a + '|' + b

export const settings: Record<string, Cinema> = {
  title: { weight: 0.85, pulse: 'a c b c a c', lift: [['violins', 12, -23], ['celloSolo', -12, -23.5], ['horns', -12, -26]] },
  peril: { weight: 0.85, pulse: 'a. _ a. _ a. _ a. b.', lift: [['celloSolo', 0, -23], ['violins', 12, -26]],
    prog: joined('1 3 5|1 3 5|6, 1 3|2 4 6|1 3 5|2 4 6|6, 1 3|7, 2 4', '6, 1 3|1 3 5|1 3 5|4, 6, 1|2 4 6|1 3 5|7, 2 4|1 3 5') },
  gamble: { weight: 0.3, pulse: 'a. _ c. a. _ a. c. _', lift: [['violinSpic', 12, -26]] },
  victory: { weight: 0.9, pulse: 'a c a c a c a c a c a c', lift: [['violins', 0, -23], ['horns', -12, -23.5], ['trombones', -12, -27]] },
  basra: { weight: 0.6, pulse: 'a a c a b a c a', lift: [['violins', 12, -24], ['celloSolo', 0, -25]] },
  nhill: { weight: 0.5, pulse: 'a _ c a _ c a _ c a c b', scale: scales.moll, lift: [['violas', -12, -25], ['flute', 0, -25]] },
  ayr: { weight: 0.55, pulse: 'a _ c _ a _ c _ b', lift: [['celloSolo', 0, -23], ['violins', 12, -26]] },
  souan: { weight: 0.55, pulse: 'a c a a c a c a b c', lift: [['violins', 0, -24], ['celloSolo', -12, -26]] },
  bur: { weight: 0.4, pulse: 'a. c. c. a. c. b. c. a. c. c. a. c. b. c.', lift: [['violinSpic', 0, -27]] },
  'thieves-cave': { weight: 0.45, pulse: 'a. _ _ c. _ a. _ c.', lift: [['celloSpic', 0, -25]],
    prog: joined("1 3 5|1 3 5|1 3 5|1 3 5|1 3 5|1 3 5|2 4 6|1 3 5", '1 3 5|4, 6, 1|1 3 5|1 3 5|1 3 5|4, 6, 1|2 4 6|1 3 5') },
  'pirates-cave': { weight: 0.45, pulse: 'a*2 c. c. c. c. a*2 c. c. c. c.', lift: [['violins', 12, -25], ['cellos', 0, -26]] },
  'known-sea': { weight: 0.75, pulse: 'a c c a c c a c c b c c', lift: [['violins', 0, -23.5], ['horns', -12, -24]] },
  'unknown-sea': { weight: 0.9, pulse: 'a c b c a c b c', lift: [['violins', 0, -23], ['celloSolo', -12, -23.5], ['horns', -12, -26]] },
  spider: { weight: 0.85, pulse: 'a. a. c. a. a. c. a. b. a. c.', lift: [['celloSolo', -12, -23], ['violinTrem', 12, -28]],
    prog: joined('1 3|1 3|1 3|1 3|1 3 5|1 3 5|2 4 6|1 3', '1 3 5|2 4 6|1 3 5|3 5 7|1 3|2 4 6|7, 2 4|1 3') },
  giant: { weight: 1, pulse: 'a a a c a a b c', lift: [['trombones', 0, -23], ['horns', 12, -24]],
    prog: joined('1 3 5|1 3 5|1 3 5|1 3 5|1 3 5|4, 6, 1|2 4 6|1 3 5', '1 3 5|4, 6, 1|1 3 5|1 3 5|1 3 5|1 3 5|7, 2 4|1 3 5') },
  genie: { weight: 0.8, pulse: 'a. _ c. _ a. _ c. b. c.', lift: [['celloSolo', -12, -23.5], ['violas', 0, -25]],
    prog: joined('1 3 5|1 3 5|6, 1 3|1 5|3 5 7|1 5|1 5|1 5', '6, 1 3|1 5|3 5 7|1 5|6, 1 3|1 5|1 5|1 5') },
  serpent: { weight: 0.9, pulse: 'a c b c a c b c a c b c', lift: [['horns', 0, -23], ['violins', 24, -25]],
    prog: joined('1 3 5|1 3 5|1 3 5|1 3 5|1 3 5|3 5 7|3 5 7|1 3 5', '6, 1 3|3 5 7|2 4 6|1 3 5|2 4 6|1 3 5|7, 2 4|1 3 5') },
  pirates: { weight: 0.95, pulse: 'a a c a a c a a c b b c', lift: [['violins', 0, -23.5], ['horns', -12, -23.5]] },
  duel: { weight: 0.85, pulse: 'a a c a a c b c', lift: [['celloSolo', 0, -24], ['violins', 12, -26]] },
}
