/**
 * Rendert die Partitur zu Audiodateien und schreibt src/manifest.ts.
 *
 *   node render/render.ts            alles
 *   node render/render.ts basra duel nur diese Stücke
 */
import { execFile, spawn } from 'node:child_process'
import { mkdir, readFile, readdir, writeFile } from 'node:fs/promises'
import { createHash } from 'node:crypto'
import { availableParallelism } from 'node:os'
import { join } from 'node:path'
import { promisify } from 'node:util'
import { isMainThread, parentPort, Worker, workerData } from 'node:worker_threads'
import { pieces, risers, stingers } from '../score/index.ts'
import { stemNames, type Piece, type StemName, type Sting, type Track } from '../score/piece.ts'
import { biquad, db, filter, limit, loudness, master, peak, reverb, rng, spaces, stereo, type Stereo } from './dsp.ts'
import { instruments, type Instrument, type SampleId } from './instruments.ts'
import { BAR_SECONDS, type Note } from './notation.ts'
import { loadIndex, loadPcm, RATE, type Zone } from './samples.ts'
import { isSynth, synth } from './synth.ts'

const pkg = join(import.meta.dirname, '..')
/** Vor und hinter der Schleife liegt je ein Stück ihrer selbst. So stören Encoder-Ränder nie. */
const PAD = 0.25
const TAIL = 9
/** Lautheit der Mischung „normal“, bewusst leise genug für stundenlanges Spielen */
const TARGET = -17.5
/** So viel lauter als das Klangbett ist die Melodie, so viel lauter als „normal“ ist „danger“ (LU) */
const LEAD = 2.5
const THREAT = 2
/** Hallanteil insgesamt, bewusst zurückhaltend, damit Melodien klar bleiben */
const WET = 0.75
export const moods = {
  calm: { base: 1, melody: 0.5, drums: 0, danger: 0 },
  normal: { base: 1, melody: 1, drums: 1, danger: 0 },
  danger: { base: 0.8, melody: 0.35, drums: 1, danger: 1 },
} as const satisfies Record<string, Record<StemName, number>>
const bitrate: Record<StemName | 'sting', number> = { base: 112, melody: 96, drums: 88, danger: 112, sting: 128 }

const index: Record<SampleId, Zone[]> = await loadIndex().catch(() => { throw new Error('Erst „npm run samples“ ausführen') })

function pick(id: SampleId, midi: number, vel: number, rand: () => number, last: Map<SampleId, string>): Zone {
  const inst: Instrument = instruments[id]
  const all = index[id]
  const layer = Math.min(inst.layers.length - 1, Math.floor(vel * inst.layers.length))
  let zones = all.filter((z) => z.layer === layer)
  if (!zones.length) zones = all
  if (inst.kind !== 'hit') {
    const near = Math.min(...zones.map((z) => Math.abs(z.pitch - midi)))
    // Liegt in dieser Stärke nichts in der Nähe, lieber eine andere Stärke als stark verstimmen
    const best = Math.min(...all.map((z) => Math.abs(z.pitch - midi)))
    if (near > best + 1.5) zones = all
    const d = Math.min(...zones.map((z) => Math.abs(z.pitch - midi)))
    zones = zones.filter((z) => Math.abs(z.pitch - midi) < d + 0.5)
  }
  const fresh = zones.filter((z) => z.file !== last.get(id))
  const zone = (fresh.length ? fresh : zones)[Math.floor(rand() * (fresh.length || zones.length))]
  last.set(id, zone.file)
  return zone
}

interface Voice {
  x: Float32Array
  zone: Zone
  midi: number
  /** Sekunden */
  at: number
  dur: number
  gain: number
  pan: number
  from?: number
  legato: boolean
  ornament?: Note['ornament']
  aux: number
  /** Sekunden, die am Anfang der Aufnahme fehlen dürfen */
  skip?: number
}

/** Mischt einen Ton in den Puffer: Tonhöhenverlauf, Hüllkurve und nahtloses Verlängern. */
function sing(out: Stereo, v: Voice, inst: Instrument): void {
  const { x, zone } = v
  const sus = inst.kind === 'sus'
  const attack = v.legato ? 0.05 : (inst.attack ?? 0)
  const release = inst.release ?? 0.3
  const start = Math.round(v.at * RATE)
  const skip = v.legato && sus ? (inst.legatoSkip ?? 0) * RATE : 0
  let pos = zone.onset + Math.min(skip, (zone.end - zone.onset) * 0.3) + (v.skip ?? 0) * RATE
  const total = inst.kind === 'hit' ? (zone.end - zone.onset) / RATE / 2 ** (v.midi / 12) : v.dur + release
  const n = Math.min(Math.floor(total * RATE), out[0].length - start)
  const loopStart = zone.onset + (zone.end - zone.onset) * 0.3
  const loopEnd = zone.end - 0.08 * RATE
  const fade = Math.min(0.5 * RATE, (loopEnd - loopStart) * 0.4)
  const angle = ((Math.max(-1, Math.min(1, v.pan)) + 1) * Math.PI) / 4
  const gl = Math.cos(angle) * Math.SQRT2 * v.gain * zone.gain, gr = Math.sin(angle) * Math.SQRT2 * v.gain * zone.gain
  const base = inst.kind === 'hit' ? v.midi : v.midi - zone.pitch
  let pos2 = -1, ratio = 1
  const read = (p: number, c: number) => {
    const i = Math.floor(p), f = p - i
    const a = x[2 * (i - 1) + c] ?? 0, b = x[2 * i + c] ?? 0, d = x[2 * (i + 1) + c] ?? 0, e = x[2 * (i + 2) + c] ?? 0
    return b + 0.5 * f * (d - a + f * (2 * a - 5 * b + 4 * d - e + f * (3 * (b - d) + e - a)))
  }
  for (let i = 0; i < n; i++) {
    const t = i / RATE
    if (i % 32 === 0) {
      let bend = 0
      if (v.from !== undefined && t < 0.07) bend += (v.from - v.midi) * (0.5 + 0.5 * Math.cos((Math.PI * t) / 0.07))
      if (v.ornament === 'scoop') bend -= 1.8 * Math.exp(-t / 0.09)
      if (v.ornament === 'mordent' && sus) {
        const step = Math.min(0.085, v.dur / 5)
        if (t > step && t < 2 * step) bend += (v.aux - v.midi) * Math.sin((Math.PI * (t - step)) / step) ** 0.5
      }
      if (v.ornament === 'trill' && sus) bend += Math.sin(2 * Math.PI * 7 * t - Math.PI / 2) > 0 ? v.aux - v.midi : 0
      if (inst.vibrato) {
        const depth = inst.vibrato.depth * Math.max(0, Math.min(1, (t - inst.vibrato.delay) / 0.4))
        bend += depth * Math.sin(2 * Math.PI * inst.vibrato.rate * t)
      }
      ratio = 2 ** ((base + bend) / 12)
    }
    let env = attack > 0 ? Math.min(1, t / attack) : 1
    env *= env * (3 - 2 * env)
    if (sus && v.dur > 0.9) env *= 0.86 + 0.14 * Math.sin((Math.PI * Math.min(t, v.dur)) / v.dur)
    if (inst.kind !== 'hit' && t > v.dur) env *= Math.max(0, 1 - (t - v.dur) / release) ** 2
    let l: number, r: number
    if (sus) {
      if (pos >= loopEnd - fade && pos2 < 0) pos2 = loopStart
      if (pos2 >= 0) {
        const f = Math.min(1, (pos2 - loopStart) / fade)
        const a = Math.cos((f * Math.PI) / 2), b = Math.sin((f * Math.PI) / 2)
        l = read(pos, 0) * a + read(pos2, 0) * b
        r = read(pos, 1) * a + read(pos2, 1) * b
        pos2 += ratio
        if (f >= 1) { pos = pos2; pos2 = -1 }
      } else { l = read(pos, 0); r = read(pos, 1) }
    } else {
      if (pos >= zone.end - 1) break
      l = read(pos, 0); r = read(pos, 1)
    }
    pos += ratio
    out[0][start + i] += l * env * gl
    out[1][start + i] += r * env * gr
  }
}

export async function renderTrack(track: Track, bars: number, wrap: boolean, seed: string): Promise<Stereo> {
  const rand = rng(seed)
  const human = (s: number) => (rand() + rand() - 1) * s
  const loop = Math.round(bars * BAR_SECONDS * RATE)
  const out = stereo(loop + TAIL * RATE)
  const pcm = new Map<string, Float32Array>()
  const last = new Map<SampleId, string>()
  const get = async (id: SampleId, zone: Zone) => {
    if (!pcm.has(zone.file)) pcm.set(zone.file, await loadPcm(id, zone))
    return pcm.get(zone.file)!
  }
  const pan = track.pan ?? 0

  for (const hit of track.hits ?? []) {
    const id = track.kit![hit.char]
    if (!id) throw new Error(`Schlagzeichen „${hit.char}“ fehlt im Satz`)
    const at = Math.max(0, hit.at * BAR_SECONDS + human(0.005))
    if (isSynth(id)) { synth(out, id, { midi: 60, at, dur: BAR_SECONDS, gain: hit.vel ** 1.5, pan, seed }); continue }
    const inst: Instrument = instruments[id]
    const uni = inst.unison ?? { voices: 1, cents: 0, spread: 0, delay: 0 }
    for (let u = 0; u < uni.voices; u++) {
      const k = uni.voices > 1 ? (2 * u) / (uni.voices - 1) - 1 : 0
      const zone = pick(id, 0, hit.vel, rand, last)
      // Anläufe beginnen so viel früher, dass ihr Höhepunkt auf die Zählzeit fällt
      const early = inst.peakOnBeat ? (zone.peak - zone.onset) / RATE : 0
      sing(out, {
        x: await get(id, zone), zone, midi: (inst.transpose ?? 0) + (k * uni.cents) / 100 + human(0.35), at: Math.max(0, at - early + uni.delay * u * rand()), dur: 0,
        gain: hit.vel ** 1.5 * (1 + human(0.12)) / Math.sqrt(uni.voices), pan: pan + k * uni.spread, legato: false, aux: 0,
        skip: Math.max(0, early - at),
      }, inst)
    }
  }

  if (track.notes && isSynth(track.inst!)) {
    for (const n of track.notes) {
      synth(out, track.inst, { midi: n.midi, at: n.at * BAR_SECONDS, dur: n.dur * BAR_SECONDS, gain: n.vel, pan, seed })
    }
  } else if (track.notes) {
    const id = track.inst as SampleId
    const inst: Instrument = instruments[id]
    const range = index[id].map((z) => z.pitch)
    const lo = Math.min(...range) - 4, hi = Math.max(...range) + 4
    let prev: Note | undefined
    for (const note of track.notes) {
      let midi = note.midi
      while (midi < lo) midi += 12
      while (midi > hi) midi -= 12
      // Atem der Phrase: über vier Takte leicht an- und abschwellen
      const phrase = 0.93 + 0.12 * Math.sin((Math.PI * (note.at % 4)) / 4)
      const vel = Math.min(1, note.vel * phrase)
      const span = note.dur * BAR_SECONDS
      const legato = !!note.legato && inst.kind === 'sus' && !note.short
      const at = Math.max(0, note.at * BAR_SECONDS + human(0.009) - (legato ? 0.02 : 0))
      const dur = note.short ? Math.min(span * 0.5, 0.22) : span + (legato || inst.kind === 'sus' ? 0.015 : 0)
      const zone = pick(id, midi, vel, rand, last)
      const uni = inst.unison ?? { voices: 1, cents: 0, spread: 0, delay: 0 }
      const strokes = inst.kind === 'pluck' && note.ornament === 'mordent' && !note.short
        ? [{ t: 0, m: midi, v: 0.75 }, { t: 0.085, m: midi + (note.aux! - note.midi), v: 0.6 }, { t: 0.17, m: midi, v: 1 }]
        : [{ t: 0, m: midi, v: 1 }]
      for (const [s, stroke] of strokes.entries()) {
        for (let u = 0; u < uni.voices; u++) {
          const k = uni.voices > 1 ? (2 * u) / (uni.voices - 1) - 1 : 0
          sing(out, {
            x: await get(id, zone), zone,
            midi: stroke.m + (k * uni.cents) / 100 + human(0.03),
            at: at + stroke.t + uni.delay * (uni.voices > 2 ? rand() : u),
            dur: s < strokes.length - 1 ? 0.08 : dur - stroke.t,
            gain: vel ** 1.5 * stroke.v * (1 + human(0.06)) / Math.sqrt(uni.voices),
            pan: pan + k * uni.spread,
            from: legato && prev && Math.abs(prev.midi - note.midi) <= 5 ? midi + (prev.midi - note.midi) : undefined,
            legato, ornament: note.ornament, aux: midi + ((note.aux ?? note.midi) - note.midi),
          }, inst)
        }
      }
      prev = note
    }
  }

  if (track.arc) {
    const pts = track.arc.map(([b, d]) => [b * BAR_SECONDS * RATE, d])
    let k = 0, g = 1
    for (let i = 0; i < out[0].length; i++) {
      if (i % 64 === 0) {
        while (k < pts.length - 2 && i >= pts[k + 1][0]) k++
        const f = Math.max(0, Math.min(1, (i - pts[k][0]) / (pts[k + 1][0] - pts[k][0])))
        g = db(pts[k][1] + (pts[k + 1][1] - pts[k][1]) * f)
      }
      out[0][i] *= g; out[1][i] *= g
    }
  }

  const buf = (wrap ? out.map((c) => { const y = c.slice(0, loop); for (let i = loop; i < c.length; i++) y[i % loop] += c[i]; return y }) : out) as Stereo
  const insts: Instrument[] = track.inst && !isSynth(track.inst) ? [instruments[track.inst]] : []
  for (const c of buf) {
    for (const i of insts) {
      if (i.lowpass) filter(c, biquad('lp', i.lowpass), wrap)
      if (i.highpass) filter(c, biquad('hp', i.highpass), wrap)
      if (i.eq) filter(c, biquad('peak', i.eq[0], 0.8, i.eq[1]), wrap)
    }
    if (track.high) filter(c, biquad('high', 3500, 0.707, track.high), wrap)
    filter(c, biquad('hp', 28), wrap)
  }
  const g = db(track.level - loudness(buf))
  if (!Number.isFinite(g)) throw new Error(`${seed}: Spur ist stumm`)
  for (const c of buf) for (let i = 0; i < c.length; i++) c[i] *= g
  return buf
}

async function mix(tracks: Track[], bars: number, space: Piece['space'], wrap: boolean, seed: string): Promise<Stereo> {
  let sum: Stereo | undefined
  const sends = new Map<keyof typeof spaces, Stereo>()
  for (const [i, t] of tracks.entries()) {
    const x = await renderTrack(t, bars, wrap, `${seed}/${i}`)
    const amount = t.send ?? 0.2, room = t.space ?? space
    sum ??= stereo(x[0].length)
    if (amount && !sends.has(room)) sends.set(room, stereo(x[0].length))
    const send = sends.get(room)
    for (const c of [0, 1]) {
      const s = sum[c], w = amount ? send![c] : undefined, v = x[c]
      for (let k = 0; k < v.length; k++) { s[k] += v[k]; if (w) w[k] += v[k] * amount }
    }
  }
  for (const [room, send] of sends) {
    const wet = reverb(send, room, wrap)
    for (const c of [0, 1]) for (let k = 0; k < sum![c].length; k++) sum![c][k] += wet[c][k] * WET
  }
  return sum!
}

function encode(x: Stereo, file: string, kbps: number): Promise<void> {
  const data = new Float32Array(x[0].length * 2)
  for (let i = 0; i < x[0].length; i++) { data[2 * i] = x[0][i]; data[2 * i + 1] = x[1][i] }
  return new Promise((done, fail) => {
    const p = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'f32le', '-ar', String(RATE), '-ac', '2', '-i', '-',
      '-c:a', 'libopus', '-b:a', `${kbps}k`, '-vbr', 'on', '-map_metadata', '-1', '-fflags', '+bitexact', '-f', 'webm', file], { stdio: ['pipe', 'inherit', 'inherit'] })
    p.on('error', fail)
    p.on('close', (code) => (code ? fail(new Error(`ffmpeg endet mit ${code} für ${file}`)) : done()))
    p.stdin.end(Buffer.from(data.buffer))
  })
}

const blend = (stems: Record<StemName, Stereo>, g: Record<StemName, number>): Stereo => {
  const out = stereo(stems.base[0].length)
  for (const s of stemNames) if (g[s]) for (const c of [0, 1]) for (let i = 0; i < out[c].length; i++) out[c][i] += stems[s][c][i] * g[s]
  return out
}

async function renderPiece(p: Piece): Promise<string> {
  const stems = {} as Record<StemName, Stereo>
  for (const s of stemNames) stems[s] = await mix(p.stems[s], p.bars, p.space, true, `${p.id}/${s}`)
  const scale = (x: Stereo, g: number) => { for (const c of x) for (let i = 0; i < c.length; i++) c[i] *= g }
  for (const s of stemNames) master(stems[s], s === 'melody' ? 1.05 : 1.3, true)
  // Klangbett entschlacken: weniger Mulm um 300 Hz, etwas mehr Luft
  for (const c of stems.base) { filter(c, biquad('peak', 300, 0.7, -2.5)); filter(c, biquad('high', 3500, 0.707, 2.5)) }
  scale(stems.base, db(loudness(stems.melody) - LEAD - loudness(stems.base)))
  const g = db(TARGET - loudness(blend(stems, moods.normal)))
  for (const s of stemNames) scale(stems[s], g)
  // Gefahrenspur so einstellen, dass die Mischung ihr Ziel trifft: Leistungen addieren sich
  const power = (lufs: number) => 10 ** (lufs / 10)
  const rest = power(loudness(blend(stems, { ...moods.danger, danger: 0 })))
  scale(stems.danger, Math.sqrt((power(TARGET + THREAT) - rest) / power(loudness(stems.danger))))
  for (const s of stemNames) limit(stems[s], 0.55)
  const report = Object.entries(moods).map(([name, m]) => {
    const x = blend(stems, m)
    return `${name} ${loudness(x).toFixed(1)} LUFS / ${(20 * Math.log10(peak(x))).toFixed(1)} dB`
  })
  const padLen = PAD * RATE
  for (const s of stemNames) {
    const n = stems[s][0].length
    const padded = stems[s].map((c) => {
      const y = new Float32Array(n + 2 * padLen)
      y.set(c.subarray(n - padLen), 0); y.set(c, padLen); y.set(c.subarray(0, padLen), padLen + n)
      return y
    }) as Stereo
    await encode(padded, join(pkg, 'assets', `${p.id}.${s}.webm`), bitrate[s])
  }
  return `${p.id.padEnd(14)} ${(p.bars * BAR_SECONDS).toFixed(0)} s  ${report.join('   ')}`
}

async function renderSting(s: Sting, kind: 'sting' | 'rise', target: number): Promise<string> {
  const x = await mix(s.tracks, s.bars, s.space, false, `${kind}/${s.id}`)
  master(x, 1.25, false)
  const g = db(target - loudness(x))
  for (const c of x) for (let i = 0; i < c.length; i++) c[i] *= g
  limit(x, 0.7)
  // Ausklang bis -60 dB behalten, danach weich abschneiden
  let end = x[0].length
  const floor = peak(x) * 0.0015
  while (end > 1 && Math.max(Math.abs(x[0][end - 1]), Math.abs(x[1][end - 1])) < floor) end--
  end = Math.min(end, Math.round((s.bars * BAR_SECONDS + 2.5) * RATE))
  const cut = x.map((c) => {
    const y = c.slice(0, end), f = Math.min(1.2 * RATE, end >> 2)
    for (let i = 0; i < f; i++) y[end - 1 - i] *= i / f
    return y
  }) as Stereo
  await encode(cut, join(pkg, 'assets', `${kind}.${s.id}.webm`), bitrate.sting)
  return `${kind} ${s.id.padEnd(9)} ${(end / RATE).toFixed(1)} s  ${loudness(cut).toFixed(1)} LUFS / ${(20 * Math.log10(peak(cut))).toFixed(1)} dB`
}

async function writeManifest(): Promise<void> {
  const files = (await readdir(join(pkg, 'assets'))).filter((f) => f.endsWith('.webm')).sort()
  const hash = createHash('sha256')
  let bytes = 0
  for (const f of files) { const data = await readFile(join(pkg, 'assets', f)); hash.update(f).update(data); bytes += data.length }
  const themes = pieces.map((p) => `  '${p.id}': { title: '${p.title}', seconds: ${p.bars * BAR_SECONDS} },`).join('\n')
  const cues = stingers.map((s) => `  '${s.id}': { title: '${s.title}' },`).join('\n')
  await writeFile(join(pkg, 'src', 'manifest.ts'), `// Erzeugt von render/render.ts, nicht von Hand ändern.

/** Ändert sich mit dem Inhalt der Audiodateien und verhindert veraltete Browser-Caches. */
export const version = '${hash.digest('hex').slice(0, 10)}'

/** Jeder Takt jedes Themas dauert gleich lang. */
export const barSeconds = ${BAR_SECONDS}

/** So viel Schleifenmaterial liegt in jeder Datei vor dem eigentlichen Beginn. */
export const padSeconds = ${PAD}

export const stems = [${stemNames.map((s) => `'${s}'`).join(', ')}] as const

/** Lautstärke der vier Spuren je Stimmung */
export const moods = {
${Object.entries(moods).map(([k, m]) => `  ${k}: { ${Object.entries(m).map(([s, v]) => `${s}: ${v}`).join(', ')} },`).join('\n')}
} as const

/** Anläufe für Themenwechsel, ihr Höhepunkt liegt nach genau einem Takt */
export const rises = [${risers.map((s) => `'${s.id}'`).join(', ')}] as const

export const themes = {
${themes}
} as const

export const stings = {
${cues}
} as const
`)
  console.log(`${files.length} Dateien, ${(bytes / 1e6).toFixed(1)} MB`)
}

if (isMainThread) {
  if (import.meta.main) {
    const only = process.argv.slice(2)
    const jobs = [...pieces.map((p) => p.id), ...stingers.map((s) => 'sting.' + s.id), ...risers.map((s) => 'rise.' + s.id)].filter((id) => !only.length || only.includes(id))
    if (only.length !== 0 && jobs.length !== only.length) throw new Error('Unbekanntes Stück in: ' + only.join(', '))
    await mkdir(join(pkg, 'assets'), { recursive: true })
    await promisify(execFile)('ffmpeg', ['-version'])
    const workers = Math.min(4, availableParallelism(), jobs.length)
    await Promise.all(Array.from({ length: workers }, () => new Promise<void>((done, fail) => {
      const w = new Worker(new URL(import.meta.url), { workerData: 'render' })
      const next = () => { const id = jobs.shift(); if (id) w.postMessage(id); else { w.terminate(); done() } }
      w.on('message', (line) => { console.log(line); next() })
      w.on('error', fail)
      next()
    })))
    await writeManifest()
  }
} else if (workerData === 'render') {
  parentPort!.on('message', async (id: string) => {
    const sting = stingers.find((s) => 'sting.' + s.id === id), rise = risers.find((s) => 'rise.' + s.id === id)
    parentPort!.postMessage(sting ? await renderSting(sting, 'sting', -15) : rise ? await renderSting(rise, 'rise', rise.id === 'danger' ? -17 : -24)
      : await renderPiece(pieces.find((p) => p.id === id)!))
  })
}
