/**
 * Spricht die Geschichte aus demo/story.ts und legt sie nach demo/voice/.
 *
 *   node render/voice.ts                 alle fehlenden Aufnahmen, danach alles abmischen
 *   node render/voice.ts threat turn     nur diese Sätze
 *   node render/voice.ts threat --take=4 Probeaufnahme mit anderem Startwert, nur nach .voice/takes/
 *
 * Das Sprachmodell VoxCPM2 läuft über llama.cpp auf dem eigenen Rechner. Es ahmt render/narrator.flac nach,
 * eine aus einer Beschreibung entworfene Stimme. Sie gehört keiner echten Person.
 */
import { execFile, spawn } from 'node:child_process'
import { createHash } from 'node:crypto'
import { createReadStream, createWriteStream, existsSync } from 'node:fs'
import { mkdir, readFile, rename, writeFile } from 'node:fs/promises'
import { join } from 'node:path'
import { Readable } from 'node:stream'
import { pipeline } from 'node:stream/promises'
import { parseArgs, promisify } from 'node:util'
import { story, type Line } from '../demo/story.ts'

const run = promisify(execFile)
const pkg = join(import.meta.dirname, '..')
const tools = join(pkg, '.voice')
const PORT = 9931
/** Lautheit der Stimme, rund 12 LU über der abgesenkten Musik */
const TARGET = -16
const PEAK = -2

const model = 'https://huggingface.co/ggml-org/VoxCPM2-GGUF/resolve/7ea3060b0878d56dc14325b24daadd18de7a943c/'
const files = {
  'llama.tar.gz': ['https://github.com/ggml-org/llama.cpp/releases/download/b13808/llama-b13808-bin-ubuntu-x64.tar.gz', '707589aee55524f22241837cf08284d08349dd9223d7adcba17d646b6fb23a19'],
  'VoxCPM2-Q8_0.gguf': [model + 'VoxCPM2-Q8_0.gguf', 'b09cd3afab454f23922632fd474aa0d5d667e128e8bf36e81e77ec7e71fac64b'],
  'mmproj-VoxCPM2-BF16.gguf': [model + 'mmproj-VoxCPM2-BF16.gguf', '2d0be367461d11e12a8544487491936a8f1d61d70d5313bb25dd50a4693be2ee'],
} as const

async function download(name: keyof typeof files): Promise<string> {
  const path = join(tools, name)
  if (existsSync(path)) return path
  const [url, want] = files[name]
  console.log(`Lade ${name} …`)
  const res = await fetch(url)
  if (!res.ok) throw new Error(`${url}: HTTP ${res.status}`)
  await pipeline(Readable.fromWeb(res.body as never), createWriteStream(path + '.part'))
  const hash = createHash('sha256')
  await pipeline(createReadStream(path + '.part'), hash)
  if (hash.digest('hex') !== want) throw new Error(`${name}: Prüfsumme falsch`)
  await rename(path + '.part', path)
  return path
}

/** Startet das Sprachmodell und liefert eine Funktion, die einen Satz spricht. */
async function speaker(): Promise<{ speak: (line: Line, take: number) => Promise<Buffer>; close: () => void }> {
  const llama = join(tools, 'llama')
  if (!existsSync(join(llama, 'llama-server'))) {
    await mkdir(llama, { recursive: true })
    await run('tar', ['xzf', await download('llama.tar.gz'), '-C', llama, '--strip-components=1'])
  }
  const weights = await download('VoxCPM2-Q8_0.gguf'), acoustic = await download('mmproj-VoxCPM2-BF16.gguf')
  // SPEECH_MMPROJ: eine kleinere Fassung des Klangteils, auf Prozessoren ohne BF16 doppelt so schnell
  const server = spawn(join(llama, 'llama-server'), ['-m', weights, '-mm', process.env.SPEECH_MMPROJ ?? acoustic, '--host', '127.0.0.1', '--port', String(PORT), '-t', '4', '--parallel', '1', '-c', '4096'], { stdio: 'ignore' })
  let gone = false
  server.on('exit', () => { gone = true })
  const close = () => { server.kill() }
  process.on('exit', close)
  while (!(await fetch(`http://127.0.0.1:${PORT}/health`).then((r) => r.ok, () => false))) {
    if (gone) throw new Error('Das Sprachmodell startet nicht')
    await new Promise((r) => setTimeout(r, 500))
  }
  if (gone) throw new Error(`Port ${PORT} ist schon belegt`)
  const { stdout } = await run('ffmpeg', ['-v', 'error', '-i', join(pkg, 'render', 'narrator.flac'), '-f', 'wav', '-'], { encoding: 'buffer', maxBuffer: 1 << 26 })
  const reference = stdout.toString('base64')
  const speak = async (line: Line, take: number) => {
    const res = await fetch(`http://127.0.0.1:${PORT}/tts`, {
      method: 'POST', headers: { 'content-type': 'application/json' },
      // Anführungszeichen liest das Modell manchmal als Pause mit
      body: JSON.stringify({ input: `(${line.tone})${line.text.replace(/[»«]/g, '')}`, seed: take, speaker_ref_b64: reference, n_predict: Math.round(line.text.length * 0.7) + 25 }),
      signal: AbortSignal.timeout(20 * 60_000),
    })
    if (!res.ok) throw new Error(`${line.id}: ${await res.text()}`)
    return Buffer.from(await res.arrayBuffer())
  }
  return { speak, close }
}

/** Stille an den Rändern weg, Bass und Präsenz anheben, Zischlaute zähmen, Dynamik verdichten */
const chain = [
  'silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05', 'areverse',
  'silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.25', 'areverse',
  'highpass=f=55', 'equalizer=f=110:t=q:w=0.9:g=2', 'equalizer=f=320:t=q:w=1:g=-2', 'equalizer=f=3400:t=q:w=1:g=1.5',
  'deesser=i=0.3', 'acompressor=threshold=-24dB:ratio=2.5:attack=12:release=180:knee=6',
].join(',')

async function master(from: string, to: string): Promise<string> {
  const measure = async (filters: string) => {
    const { stderr } = await run('ffmpeg', ['-hide_banner', '-i', from, '-af', `${filters},ebur128=peak=true`, '-f', 'null', '-'])
    const end = stderr.slice(stderr.lastIndexOf('Summary:'))
    return { lufs: Number(/I:\s+(-?[\d.]+) LUFS/.exec(end)![1]), peak: Number(/Peak:\s+(-?[\d.]+) dBFS/.exec(end)![1]) }
  }
  const gain = TARGET - (await measure(chain)).lufs
  const filters = `${chain},volume=${gain.toFixed(2)}dB,alimiter=limit=${10 ** (PEAK / 20)}:attack=4:release=60:level=false,afade=t=in:d=0.01`
  const { lufs, peak } = await measure(filters)
  await run('ffmpeg', ['-v', 'error', '-y', '-i', from, '-af', filters, '-ar', '48000', '-ac', '1', '-c:a', 'libopus', '-b:a', '96k', '-map_metadata', '-1', '-fflags', '+bitexact', '-f', 'webm', to])
  return `${lufs.toFixed(1)} LUFS / ${peak.toFixed(1)} dB`
}

const { values, positionals } = parseArgs({ allowPositionals: true, options: { take: { type: 'string' } } })
const all = story.flatMap((s) => s.lines)
const lines = positionals.length ? all.filter((l) => positionals.includes(l.id)) : all
if (positionals.length && lines.length !== new Set(positionals).size) throw new Error('Unbekannter Satz in: ' + positionals.join(', '))
await mkdir(join(tools, 'takes'), { recursive: true })
await mkdir(join(pkg, 'demo', 'voice'), { recursive: true })

const trial = values.take === undefined ? undefined : Number(values.take)
let voice: Awaited<ReturnType<typeof speaker>> | undefined
for (const line of lines) {
  const take = trial ?? line.take
  // Text und Regie gehören zum Namen, damit eine Änderung nie eine alte Aufnahme weiterverwendet
  const key = createHash('sha256').update(line.tone + line.text).update(await readFile(join(pkg, 'render', 'narrator.flac'))).digest('hex').slice(0, 8)
  const raw = join(tools, 'takes', `${line.id}.${take}.${key}.wav`)
  if (!existsSync(raw)) {
    voice ??= await speaker()
    await writeFile(raw, await voice.speak(line, take))
  }
  console.log(line.id.padEnd(10), `Aufnahme ${take}`, trial === undefined ? await master(raw, join(pkg, 'demo', 'voice', `${line.id}.webm`)) : raw)
}
voice?.close()
