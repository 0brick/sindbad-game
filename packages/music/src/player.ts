import { barSeconds, moods, padSeconds, rises, stems, stings, themes, version } from './manifest.ts'

export type ThemeId = keyof typeof themes
export type StingId = keyof typeof stings
export type Mood = keyof typeof moods
type Stem = (typeof stems)[number]

export interface MusicOptions {
  /** Adresse, unter der der Ordner `assets` ausgeliefert wird, z. B. `/music/` */
  baseUrl: string
  /** 0 bis 1, Standard 0.8 */
  volume?: number
  /** So viele Themen bleiben fertig dekodiert im Speicher, je Thema 60 bis 95 MB. Standard 3 */
  cache?: number
  /** Eigener AudioContext, falls das Spiel schon einen für Geräusche hat */
  context?: BaseAudioContext
}

interface Playing {
  id: ThemeId
  out: GainNode
  gains: Record<Stem, GainNode>
  sources: AudioBufferSourceNode[]
  /** Kontextzeit, zu der das Thema bei Position 0 begonnen hätte */
  origin: number
}

/** Kürzester Vorlauf, damit der Browser den Einsatz sicher pünktlich trifft */
const LOOKAHEAD = 0.06
/** Wer innerhalb dieser Zeit zurückkehrt, hört das Thema dort weiter, wo es aufhörte */
const RESUME_SECONDS = 180
/** So lange vor dem ersten Wort beginnt die Musik zurückzutreten */
const SPEECH_LEAD = 0.25
/** Einblendung vor dem Taktstrich, damit der erste Schlag voll und ohne Knacken kommt */
const LEAD_IN = 0.03

/**
 * Spielt genau ein Thema zur Zeit, bestehend aus vier synchronen Spuren.
 *
 * Weil in jedem Thema jeder Takt gleich lang ist, läuft ein gemeinsames Taktraster durch.
 * Themenwechsel fallen auf den nächsten Taktstrich, Stimmungswechsel wirken sofort.
 * Kein Aufruf wirft: Fehlt eine Datei, läuft die bisherige Musik weiter.
 */
export class Music {
  readonly context: BaseAudioContext
  #base: string
  #cache: number
  #volume: number
  #master: GainNode
  #duck: GainNode
  /** Senken für eine Sprechstimme: insgesamt leiser und eine Mulde dort, wo Sprache verständlich wird */
  #under: GainNode
  #dip: BiquadFilterNode
  #buffers = new Map<ThemeId, Promise<Record<Stem, AudioBuffer>>>()
  #shots = new Map<string, Promise<AudioBuffer>>()
  #rise: { gain: GainNode; at: number } | undefined
  #left = new Map<ThemeId, { position: number; at: number }>()
  #now: Playing | undefined
  #wanted: ThemeId | undefined
  #mood: Mood = 'normal'
  #grid: number | undefined
  #duckedUntil = 0
  #unlock = () => {
    const ctx = this.context
    if ('resume' in ctx && ctx.state !== 'running') void (ctx as AudioContext).resume().then(this.#lock, () => {})
    else this.#lock()
  }
  #lock = () => { for (const e of ['pointerdown', 'keydown']) globalThis.removeEventListener?.(e, this.#unlock, true) }

  constructor(options: MusicOptions) {
    this.#base = options.baseUrl.replace(/\/?$/, '/')
    this.#cache = Math.max(1, options.cache ?? 3)
    this.#volume = options.volume ?? 0.8
    this.context = options.context ?? new AudioContext({ latencyHint: 'interactive' })
    this.#master = this.context.createGain()
    this.#duck = this.context.createGain()
    this.#master.gain.value = this.#volume ** 2
    this.#under = this.context.createGain()
    this.#dip = this.context.createBiquadFilter()
    this.#dip.type = 'peaking'
    this.#dip.frequency.value = 2200
    this.#dip.Q.value = 0.6
    this.#duck.connect(this.#under).connect(this.#dip).connect(this.#master).connect(this.context.destination)
    // Browser erlauben Ton erst nach einer Eingabe
    for (const e of ['pointerdown', 'keydown']) globalThis.addEventListener?.(e, this.#unlock, true)
    // Einwürfe müssen ohne Ladezeit kommen
    for (const name of [...Object.keys(stings).map((id) => `sting.${id}`), ...rises.map((id) => `rise.${id}`)]) this.#shot(name).catch(() => {})
  }

  /** Aktuelles oder gerade ladendes Thema */
  get theme(): ThemeId | undefined { return this.#wanted }
  get mood(): Mood { return this.#mood }

  /** Position im laufenden Thema, für Anzeigen und Tests */
  get position(): { theme: ThemeId; seconds: number; bar: number } | undefined {
    if (!this.#now) return undefined
    const length = themes[this.#now.id].seconds
    const seconds = (((this.context.currentTime - this.#now.origin) % length) + length) % length
    return { theme: this.#now.id, seconds, bar: Math.floor(seconds / barSeconds) + 1 }
  }

  get volume(): number { return this.#volume }
  /** 0 ist stumm. Quadratisch, damit sich ein Schieberegler gleichmäßig anfühlt. */
  set volume(value: number) {
    this.#volume = Math.min(1, Math.max(0, value))
    this.#master.gain.setTargetAtTime(this.#volume ** 2, this.context.currentTime, 0.03)
  }

  /** Lädt Themen vorab, z. B. das Ungeheuer auf dem nächsten Feld. */
  async preload(...ids: ThemeId[]): Promise<void> {
    await Promise.all(ids.map((id) => this.#load(id).catch(() => {})))
  }

  /**
   * Wechselt das Thema zum nächsten Taktstrich, also nach höchstens 2,5 Sekunden.
   * Die Stimmung gilt sofort, noch im alten Thema. Das überbrückt Taktstrich und Ladezeit.
   * Ein Anlauf führt hörbar auf den Wechsel hin und landet genau auf dem Taktstrich.
   */
  async play(id: ThemeId, mood: Mood = 'normal'): Promise<void> {
    this.setMood(mood)
    if (this.#wanted === id) return
    this.#wanted = id
    let buffers: Record<Stem, AudioBuffer>
    try {
      buffers = await this.#load(id)
    } catch (error) {
      console.warn(`Musik „${id}“ nicht geladen`, error)
      if (this.#wanted === id) this.#wanted = this.#now?.id
      return
    }
    // Inzwischen wurde etwas anderes verlangt, oder das Thema läuft noch
    if (this.#wanted !== id || this.#now?.id === id) return

    const ctx = this.context
    const at = this.#nextBar()
    if (this.#now) void this.#riseTo(at)
    this.#release(at, 0.35)

    const left = this.#left.get(id)
    const length = themes[id].seconds
    const position = left && at - left.at < RESUME_SECONDS ? left.position : 0
    const out = ctx.createGain()
    out.connect(this.#duck)
    out.gain.setValueAtTime(0, at - LEAD_IN)
    out.gain.linearRampToValueAtTime(1, at)
    const gains = {} as Record<Stem, GainNode>
    const sources = stems.map((stem) => {
      const gain = (gains[stem] = ctx.createGain())
      gain.gain.value = moods[this.#mood][stem]
      const source = ctx.createBufferSource()
      source.buffer = buffers[stem]
      source.loop = true
      source.loopStart = padSeconds
      source.loopEnd = padSeconds + length
      source.connect(gain)
      if (stem === 'melody') gain.connect(this.#breathe(at, position, length)).connect(out)
      else gain.connect(out)
      source.start(at - LEAD_IN, padSeconds + position - LEAD_IN)
      return source
    })
    this.#now = { id, out, gains, sources, origin: at - position }
  }

  /** Blendet die Spuren des laufenden Themas um. Gefahr kommt schnell, Ruhe langsam. */
  setMood(mood: Mood): void {
    if (mood === this.#mood) return
    this.#mood = mood
    if (this.#now) this.#fade(this.#now, mood)
  }

  /** Kurzer Einwurf über der laufenden Musik, die dafür kurz leiser wird. */
  async sting(id: StingId): Promise<void> {
    const ctx = this.context
    let buffer: AudioBuffer
    try {
      buffer = await this.#shot(`sting.${id}`)
    } catch (error) {
      console.warn(`Einwurf „${id}“ nicht geladen`, error)
      return
    }
    const now = ctx.currentTime
    const source = ctx.createBufferSource()
    source.buffer = buffer
    source.connect(this.#master)
    source.start(now)
    // Überlappen sich Einwürfe, bestimmt der längste, wann die Musik zurückkommt
    this.#duckedUntil = Math.max(this.#duckedUntil, now + buffer.duration * 0.55)
    this.#duck.gain.cancelScheduledValues(now)
    this.#duck.gain.setTargetAtTime(0.45, now, 0.04)
    this.#duck.gain.setTargetAtTime(1, this.#duckedUntil, 0.5)
  }

  /**
   * Spielt eine Sprachaufnahme. Die Musik tritt dafür zurück und kommt danach sanft wieder.
   * Löst auf, wenn die Aufnahme zu Ende ist oder über `signal` abgebrochen wurde.
   */
  say(clip: AudioBuffer, signal?: AbortSignal): Promise<void> {
    if (signal?.aborted) return Promise.resolve()
    const ctx = this.context
    const now = ctx.currentTime
    const start = now + SPEECH_LEAD
    const gain = ctx.createGain()
    const source = ctx.createBufferSource()
    source.buffer = clip
    source.connect(gain).connect(this.#master)
    source.start(start)
    const bed = (level: number, dip: number, at: number, tau: number) => {
      this.#under.gain.setTargetAtTime(level, at, tau)
      this.#dip.gain.setTargetAtTime(dip, at, tau)
    }
    const clear = (at: number) => { for (const p of [this.#under.gain, this.#dip.gain]) p.cancelScheduledValues(at) }
    clear(now)
    bed(0.4, -4, now, 0.12)
    bed(1, 0, start + clip.duration, 0.7)
    return new Promise((done) => {
      const abort = () => {
        const at = ctx.currentTime
        gain.gain.setTargetAtTime(0, at, 0.03)
        source.stop(at + 0.2)
        clear(at)
        bed(1, 0, at, 0.3)
        done()
      }
      signal?.addEventListener('abort', abort, { once: true })
      source.onended = () => { signal?.removeEventListener('abort', abort); gain.disconnect(); done() }
    })
  }

  /** Lässt die Musik ausklingen. */
  stop(seconds = 2): void {
    this.#wanted = undefined
    this.#release(this.context.currentTime, seconds / 4)
    this.#rise?.gain.gain.setTargetAtTime(0, this.context.currentTime, 0.1)
    this.#rise = undefined
    this.#now = undefined
  }

  /** Gibt alles frei. Ein übergebener AudioContext bleibt offen. */
  dispose(): void {
    this.stop(0.1)
    this.#lock()
    this.#buffers.clear()
    this.#shots.clear()
    this.#master.disconnect()
  }

  /** Startet den Anlauf mitten in der Datei, sodass sein Höhepunkt auf `at` fällt. */
  async #riseTo(at: number): Promise<void> {
    const name = `rise.${this.#mood === 'danger' ? 'danger' : 'calm'}`
    let buffer: AudioBuffer
    try { buffer = await this.#shot(name) } catch { return } // Der Wechsel klappt auch ohne
    const ctx = this.context
    const now = ctx.currentTime
    // Zu spät geladen oder inzwischen angehalten
    if (now >= at || !this.#wanted) return
    // Bei schnellen Wechseln zum selben Taktstrich genügt der neueste Anlauf
    if (this.#rise && this.#rise.at >= now) this.#rise.gain.gain.setTargetAtTime(0, now, 0.05)
    const gain = ctx.createGain()
    const source = ctx.createBufferSource()
    source.buffer = buffer
    gain.gain.setValueAtTime(0, now)
    gain.gain.linearRampToValueAtTime(1, now + 0.05)
    source.connect(gain).connect(this.#duck) // Ein gleichzeitiger Einwurf hat Vorrang
    source.start(now, Math.max(0, barSeconds - (at - now)))
    this.#rise = { gain, at }
  }

  #nextBar(): number {
    const soon = this.context.currentTime + LOOKAHEAD
    if (this.#grid === undefined || !this.#now) return (this.#grid = soon)
    return this.#grid + Math.ceil((soon - this.#grid) / barSeconds) * barSeconds
  }

  #release(at: number, tau: number): void {
    const old = this.#now
    if (!old) return
    old.out.gain.setTargetAtTime(0, at, tau)
    for (const s of old.sources) s.stop(at + tau * 8)
    old.sources[0].onended = () => old.out.disconnect()
    const length = themes[old.id].seconds
    // Auf ganze Takte gerundet, damit die Rückkehr im Raster liegt
    const bars = Math.round((at - old.origin) / barSeconds)
    this.#left.set(old.id, { position: (((bars * barSeconds) % length) + length) % length, at })
  }

  #fade(playing: Playing, mood: Mood): void {
    for (const stem of stems) {
      const target = moods[mood][stem]
      const tau = mood === 'danger' ? 0.12 : stem === 'danger' ? 0.7 : 0.4
      playing.gains[stem].gain.setTargetAtTime(target, this.context.currentTime, tau)
    }
  }

  /** Nach zwei Durchläufen pausiert die Melodie einen lang. Das hält lange Partien angenehm. */
  #breathe(at: number, position: number, length: number): GainNode {
    const gain = this.context.createGain()
    for (let pass = 2; pass < 90; pass++) {
      if (pass % 3 === 2) gain.gain.setTargetAtTime(0, at - position + pass * length, 0.25)
      if (pass % 3 === 0) gain.gain.setTargetAtTime(1, at - position + pass * length, 0.02)
    }
    return gain
  }

  async #fetch(name: string): Promise<AudioBuffer> {
    const res = await fetch(`${this.#base}${name}.webm?v=${version}`)
    if (!res.ok) throw new Error(`HTTP ${res.status}`)
    return this.context.decodeAudioData(await res.arrayBuffer())
  }

  #shot(name: string): Promise<AudioBuffer> {
    let job = this.#shots.get(name)
    if (!job) {
      job = this.#fetch(name)
      this.#shots.set(name, job)
      job.catch(() => this.#shots.delete(name))
    }
    return job
  }

  #load(id: ThemeId): Promise<Record<Stem, AudioBuffer>> {
    let job = this.#buffers.get(id)
    if (!job) {
      job = Promise.all(stems.map(async (stem) => [stem, smoothSeam(await this.#fetch(`${id}.${stem}`), themes[id].seconds)] as const))
        .then((list) => Object.fromEntries(list) as Record<Stem, AudioBuffer>)
      job.catch(() => this.#buffers.delete(id))
    }
    // Neu einreihen: Am längsten unbenutzte Themen fallen zuerst heraus, nie das laufende
    this.#buffers.delete(id)
    this.#buffers.set(id, job)
    for (const old of this.#buffers.keys()) {
      if (this.#buffers.size <= this.#cache) break
      if (old !== id && old !== this.#now?.id) this.#buffers.delete(old)
    }
    return job
  }
}

/** Opus ist verlustbehaftet, Schleifenende und -anfang passen nur fast zusammen. 20 ms Überblendung beheben das. */
function smoothSeam(buffer: AudioBuffer, seconds: number): AudioBuffer {
  const start = Math.round(padSeconds * buffer.sampleRate)
  const end = start + Math.round(seconds * buffer.sampleRate)
  const fade = Math.round(0.02 * buffer.sampleRate)
  for (let c = 0; c < buffer.numberOfChannels; c++) {
    const x = buffer.getChannelData(c)
    for (let i = 1; i <= fade; i++) {
      const old = (i - 1) / fade
      x[end - i] = x[end - i] * old + x[start - i] * (1 - old)
    }
  }
  return buffer
}
