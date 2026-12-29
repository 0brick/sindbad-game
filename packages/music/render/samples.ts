/** Lädt die Aufnahmen, dekodiert sie und misst Tonhöhe, Einsatz und Pegel. */
import { execFile } from 'node:child_process'
import { existsSync } from 'node:fs'
import { mkdir, readFile, writeFile } from 'node:fs/promises'
import { dirname, join } from 'node:path'
import { promisify } from 'node:util'
import { instruments, repos, type Instrument, type SampleId } from './instruments.ts'

const run = promisify(execFile)
export const RATE = 48000
const MAX_SECONDS = 14
const root = join(import.meta.dirname, '..', '.samples')

export interface Zone {
  file: string
  layer: number
  /** Gemessene Tonhöhe als MIDI-Zahl mit Nachkommastellen, 0 bei Schlägen */
  pitch: number
  /** Beginn des Klangs in Samples */
  onset: number
  /** Ende des brauchbaren Klangs in Samples */
  end: number
  /** Lautester Moment in Samples */
  peak: number
  /** Faktor, der alle Aufnahmen auf gleiche Lautheit bringt */
  gain: number
}

const NOTE = /(?:^|[_ ])([A-Ga-g])(#|b)?(-?\d)(?=[_. ]|$)/
const STEP: Record<string, number> = { c: 0, d: 2, e: 4, f: 5, g: 7, a: 9, b: 11 }

/** Tonhöhe laut Dateiname. Die Oktave ist je Bibliothek anders gezählt. */
export function pitchFromName(name: string): number | undefined {
  const m = NOTE.exec(name)
  if (!m) return undefined
  return 12 * (Number(m[3]) + 1) + STEP[m[1].toLowerCase()] + (m[2] === '#' ? 1 : m[2] === 'b' ? -1 : 0)
}

/** YIN: Grundfrequenz eines Ausschnitts. `guess` begrenzt die Suche, falls bekannt. */
export function detectPitch(x: Float32Array, at: number, lo: number, hi: number): { midi: number; clarity: number } {
  const maxLag = Math.min(Math.floor(RATE / lo), 2400)
  const minLag = Math.max(2, Math.floor(RATE / hi))
  const size = Math.max(4096, maxLag * 3)
  const start = Math.max(0, Math.min(at, x.length - size - maxLag - 2))
  const d = new Float64Array(maxLag + 2)
  for (let lag = 1; lag <= maxLag + 1; lag++) {
    let s = 0
    for (let i = 0; i < size; i += 2) {
      const e = (x[start + i] ?? 0) - (x[start + i + lag] ?? 0)
      s += e * e
    }
    d[lag] = s
  }
  let sum = 0
  const n = new Float64Array(maxLag + 2).fill(1)
  for (let lag = 1; lag <= maxLag + 1; lag++) {
    sum += d[lag]
    n[lag] = sum > 0 ? (d[lag] * lag) / sum : 1
  }
  let best = -1
  for (let lag = minLag; lag <= maxLag; lag++) {
    if (n[lag] < 0.12 && n[lag] <= n[lag + 1]) { best = lag; break }
  }
  if (best < 0) {
    best = minLag
    for (let lag = minLag; lag <= maxLag; lag++) if (n[lag] < n[best]) best = lag
  }
  const [a, b, c] = [n[best - 1], n[best], n[best + 1]]
  const shift = a + c - 2 * b !== 0 ? (a - c) / (2 * (a + c - 2 * b)) : 0
  const freq = RATE / (best + Math.max(-1, Math.min(1, shift)))
  return { midi: 69 + 12 * Math.log2(freq / 440), clarity: 1 - b }
}

/** Tonhöhe des stärksten Teiltons im Umkreis eines Halbtons */
function strongestPartial(x: Float32Array, at: number, want: number): number {
  const size = 16384
  let best = want, energy = 0
  for (let c = -0.8; c <= 0.8; c += 0.02) {
    const w = (2 * Math.PI * 440 * 2 ** ((want + c - 69) / 12)) / RATE
    let re = 0, im = 0
    for (let i = 0; i < size; i++) {
      const v = (x[at + i] ?? 0) * (0.5 - 0.5 * Math.cos((2 * Math.PI * i) / size))
      re += v * Math.cos(w * i); im += v * Math.sin(w * i)
    }
    if (re * re + im * im > energy) { energy = re * re + im * im; best = want + c }
  }
  return best
}

const local = (repo: string, file: string) => join(root, repo, file)

async function listRepo(key: keyof typeof repos): Promise<string[]> {
  const cache = join(root, key + '.json')
  if (!existsSync(cache)) {
    const [repo, sha] = repos[key].split('@')
    const res = await fetch(`https://api.github.com/repos/${repo}/git/trees/${sha}?recursive=1`)
    if (!res.ok) throw new Error(`${repo}: HTTP ${res.status}`)
    const tree = (await res.json()) as { tree: { path: string; type: string }[] }
    await mkdir(root, { recursive: true })
    await writeFile(cache, JSON.stringify(tree.tree.filter((f) => f.type === 'blob').map((f) => f.path)))
  }
  return JSON.parse(await readFile(cache, 'utf8'))
}

async function pcm(file: string): Promise<Float32Array> {
  const out = file + '.f32'
  if (!existsSync(out)) {
    await run('ffmpeg', ['-v', 'error', '-y', '-i', file, '-t', String(MAX_SECONDS), '-ac', '2', '-ar', String(RATE), '-f', 'f32le', out])
  }
  const buf = await readFile(out)
  return new Float32Array(buf.buffer, buf.byteOffset, buf.byteLength >> 2)
}

export async function loadPcm(id: SampleId, zone: Zone): Promise<Float32Array> {
  return pcm(local(instruments[id].repo, zone.file))
}

function analyse(name: string, x: Float32Array, inst: Instrument, octave: number): Omit<Zone, 'file' | 'layer'> {
  const n = x.length >> 1
  const mono = new Float32Array(n)
  for (let i = 0; i < n; i++) mono[i] = (x[2 * i] + x[2 * i + 1]) / 2
  const hop = 240
  const env: number[] = []
  for (let i = 0; i + hop <= n; i += hop) {
    let s = 0
    for (let k = 0; k < hop; k++) s += mono[i + k] ** 2
    env.push(Math.sqrt(s / hop))
  }
  const peak = Math.max(...env)
  const first = env.findIndex((v) => v > peak * (inst.kind === 'sus' ? 0.1 : 0.12))
  const onset = Math.max(0, first * hop - (inst.kind === 'sus' ? 240 : 96))
  let last = env.length - 1
  const floor = inst.kind === 'sus' ? 0.3 : 0.002
  while (last > first && env[last] < peak * floor) last--
  const end = Math.min(n - 8, (last + 1) * hop)

  // Lautheit: gehaltene Töne über die Mitte, alles andere über den kräftigsten Moment
  const span = inst.kind === 'sus' ? env.slice(first + 40, last - 10) : inst.peakOnBeat ? env.filter((v) => v > peak * 0.5) : env.slice(first, first + 40)
  const rms = Math.sqrt(span.reduce((a, v) => a + v * v, 0) / Math.max(1, span.length))
  const gain = 0.1 / Math.max(rms, 1e-5)

  let pitch = 0
  if (inst.kind !== 'hit') {
    const named = pitchFromName(name)
    if (named === undefined) throw new Error('Keine Tonhöhe im Namen: ' + name)
    const want = named + octave
    const hz = 440 * 2 ** ((want - 69) / 12)
    const probes = (inst.kind === 'sus' ? [0.25, 0.32, 0.39, 0.46, 0.53, 0.6, 0.67] : [0.04, 0.08, 0.14])
      .map((f) => detectPitch(mono, onset + Math.floor((end - onset) * f), hz * 0.9, hz * 1.12))
      .filter((p) => p.clarity > 0.6 && Math.abs(p.midi - want) < 0.9)
      .map((p) => p.midi)
      .sort((a, b) => a - b)
    pitch = probes.length ? probes[probes.length >> 1] : want
    if (inst.tuning === 'partial') pitch = strongestPartial(mono, onset + 2400, want)
    if (inst.tuning === 'nominal' && Math.abs(pitch - want) > 0.25) pitch = want
  }
  return { pitch, onset, end, gain, peak: env.indexOf(peak) * hop }
}

/** Bestimmt aus den Aufnahmen selbst, um wie viele Halbtöne die Benennung verschoben ist. */
function findOctave(files: { name: string; x: Float32Array }[]): { octave: number; votes: Record<string, number> } {
  const votes: Record<string, number> = {}
  for (const { name, x } of files) {
    const named = pitchFromName(name)
    if (named === undefined) continue
    const mono = new Float32Array(x.length >> 1)
    for (let i = 0; i < mono.length; i++) mono[i] = (x[2 * i] + x[2 * i + 1]) / 2
    let at = 0, peak = 0
    for (let i = 0; i < mono.length; i++) if (Math.abs(mono[i]) > peak) { peak = Math.abs(mono[i]); at = i }
    const p = detectPitch(mono, at + 2400, 25, 3000)
    const diff = Math.round((p.midi - named) / 12) * 12
    if (p.clarity > 0.8 && Math.abs(p.midi - named - diff) < 0.8) votes[diff] = (votes[diff] ?? 0) + 1
  }
  const best = Object.entries(votes).sort((a, b) => b[1] - a[1])[0]
  return { octave: best ? Number(best[0]) : 0, votes }
}

export async function loadIndex(): Promise<Record<SampleId, Zone[]>> {
  return JSON.parse(await readFile(join(root, 'index.json'), 'utf8'))
}

async function main() {
  const index: Record<string, Zone[]> = {}
  const queue: (() => Promise<void>)[] = []
  const wanted: Record<string, { file: string; layer: number }[]> = {}
  for (const [id, inst] of Object.entries(instruments) as [string, Instrument][]) {
    const all = await listRepo(inst.repo)
    wanted[id] = []
    for (const file of all) {
      const name = file.slice(file.lastIndexOf('/') + 1)
      if ((file.includes('/') ? file.slice(0, file.lastIndexOf('/')) : '') !== inst.dir || !/\.(wav|flac)$/i.test(name)) continue
      const layer = inst.layers.findIndex((r) => r.test(name))
      if (layer < 0) continue
      wanted[id].push({ file, layer })
      const path = local(inst.repo, file)
      if (!existsSync(path)) {
        const [repo, sha] = repos[inst.repo].split('@')
        queue.push(async () => {
          if (existsSync(path)) return
          const res = await fetch(`https://raw.githubusercontent.com/${repo}/${sha}/${file.split('/').map(encodeURIComponent).join('/')}`)
          if (!res.ok) throw new Error(`${file}: HTTP ${res.status}`)
          await mkdir(dirname(path), { recursive: true })
          await writeFile(path, Buffer.from(await res.arrayBuffer()))
        })
      }
    }
    if (!wanted[id].length) throw new Error('Keine Aufnahmen für ' + id)
  }
  console.log(`${queue.length} Dateien fehlen`)
  await Promise.all(Array.from({ length: 12 }, async () => { for (let job; (job = queue.pop()); ) await job() }))

  for (const [id, list] of Object.entries(wanted)) {
    const inst: Instrument = instruments[id as SampleId]
    const loaded: { name: string; x: Float32Array; file: string; layer: number }[] = []
    for (const w of list) loaded.push({ ...w, name: w.file.slice(w.file.lastIndexOf('/') + 1), x: await pcm(local(inst.repo, w.file)) })
    const { octave, votes } = inst.kind === 'hit' ? { octave: 0, votes: {} } : findOctave(loaded)
    index[id] = loaded.map((l) => ({ file: l.file, layer: l.layer, ...analyse(l.name, l.x, inst, octave) }))
    const p = index[id].map((z) => z.pitch)
    const off = loaded.map((l, i) => index[id][i].pitch - (pitchFromName(l.name) ?? 0) - octave)
    const len = index[id].map((z) => (z.end - z.onset) / RATE)
    console.log(id.padEnd(13), String(list.length).padStart(3), inst.kind === 'hit' ? '' : `Umfang ${Math.min(...p).toFixed(1)}–${Math.max(...p).toFixed(1)}  Versatz ${octave} ${JSON.stringify(votes)}  Verstimmung ${Math.min(...off).toFixed(2)}…${Math.max(...off).toFixed(2)}`, ` Länge ${Math.min(...len).toFixed(1)}–${Math.max(...len).toFixed(1)} s`)
  }
  await writeFile(join(root, 'index.json'), JSON.stringify(index))
}

if (import.meta.main) await main()
