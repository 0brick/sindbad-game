/** Signalbausteine für das Rendern. Stereo liegt immer als [links, rechts] vor. */
import { RATE } from './samples.ts'

export type Stereo = [Float32Array, Float32Array]
export const stereo = (n: number): Stereo => [new Float32Array(n), new Float32Array(n)]
export const db = (x: number) => 10 ** (x / 20)

export function rng(seed: string): () => number {
  let h = 2166136261
  for (const c of seed) h = Math.imul(h ^ c.charCodeAt(0), 16777619)
  return () => {
    h = (h + 0x6d2b79f5) | 0
    let t = Math.imul(h ^ (h >>> 15), 1 | h)
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296
  }
}

type Coeffs = [number, number, number, number, number]

/** Filterformeln nach dem Audio EQ Cookbook von R. Bristow-Johnson */
export function biquad(type: 'lp' | 'hp' | 'high' | 'low' | 'peak', freq: number, q = 0.707, gain = 0): Coeffs {
  const w = (2 * Math.PI * freq) / RATE, c = Math.cos(w), al = Math.sin(w) / (2 * q), A = 10 ** (gain / 40)
  let b0: number, b1: number, b2: number, a0: number, a1: number, a2: number
  if (type === 'lp') { b1 = 1 - c; b0 = b2 = b1 / 2; a0 = 1 + al; a1 = -2 * c; a2 = 1 - al }
  else if (type === 'hp') { b1 = -(1 + c); b0 = b2 = -b1 / 2; a0 = 1 + al; a1 = -2 * c; a2 = 1 - al }
  else if (type === 'peak') { b0 = 1 + al * A; b1 = a1 = -2 * c; b2 = 1 - al * A; a0 = 1 + al / A; a2 = 1 - al / A }
  else {
    const s = type === 'high' ? 1 : -1, r = 2 * Math.sqrt(A) * al
    b0 = A * (A + 1 + s * (A - 1) * c + r); b1 = -2 * s * A * (A - 1 + s * (A + 1) * c); b2 = A * (A + 1 + s * (A - 1) * c - r)
    a0 = A + 1 - s * (A - 1) * c + r; a1 = 2 * s * (A - 1 - s * (A + 1) * c); a2 = A + 1 - s * (A - 1) * c - r
  }
  return [b0 / a0, b1 / a0, b2 / a0, a1 / a0, a2 / a0]
}

/** Filtert im Kreis: Der Zustand am Ende ist der am Anfang, die Schleife bleibt nahtlos. */
export function filter(x: Float32Array, [b0, b1, b2, a1, a2]: Coeffs, circular = true): void {
  const n = x.length
  let z1 = 0, z2 = 0
  // Der winzige Versatz hält den Prozessor aus den langsamen denormalisierten Zahlen heraus
  if (circular) {
    for (let i = Math.max(0, n - RATE); i < n; i++) {
      const v = x[i] + 1e-18, y = b0 * v + z1
      z1 = b1 * v - a1 * y + z2
      z2 = b2 * v - a2 * y
    }
  }
  for (let i = 0; i < n; i++) {
    const v = x[i] + 1e-18, y = b0 * v + z1
    z1 = b1 * v - a1 * y + z2
    z2 = b2 * v - a2 * y
    x[i] = y
  }
}

const tables = new Map<number, { cos: Float64Array; sin: Float64Array }>()
function twiddles(n: number) {
  let t = tables.get(n)
  if (!t) {
    t = { cos: new Float64Array(n >> 1), sin: new Float64Array(n >> 1) }
    for (let i = 0; i < n >> 1; i++) { t.cos[i] = Math.cos((2 * Math.PI * i) / n); t.sin[i] = Math.sin((2 * Math.PI * i) / n) }
    tables.set(n, t)
  }
  return t
}

function fft(re: Float64Array, im: Float64Array, inverse: boolean): void {
  const n = re.length
  for (let i = 1, j = 0; i < n; i++) {
    let bit = n >> 1
    for (; j & bit; bit >>= 1) j ^= bit
    j ^= bit
    if (i < j) { let t = re[i]; re[i] = re[j]; re[j] = t; t = im[i]; im[i] = im[j]; im[j] = t }
  }
  const { cos, sin } = twiddles(n)
  const dir = inverse ? 1 : -1
  for (let len = 2; len <= n; len <<= 1) {
    const half = len >> 1, stride = n / len
    for (let i = 0; i < n; i += len) {
      for (let k = 0, w = 0; k < half; k++, w += stride) {
        const a = i + k, b = a + half
        const wr = cos[w], wi = dir * sin[w]
        const r = re[b] * wr - im[b] * wi, m = re[b] * wi + im[b] * wr
        re[b] = re[a] - r; im[b] = im[a] - m; re[a] += r; im[a] += m
      }
    }
  }
  if (inverse) for (let i = 0; i < n; i++) { re[i] /= n; im[i] /= n }
}

const spectra = new WeakMap<Stereo, [Float64Array, Float64Array]>()

/**
 * Faltet beide Kanäle auf einmal: links als Realteil, rechts als Imaginärteil.
 * Blockweise (Overlap-Add), das passt in den Prozessor-Cache und ist deutlich schneller.
 */
function convolve([l, r]: Stereo, ir: Stereo): Stereo {
  const tail = ir[0].length
  let n = 1
  while (n < tail * 2) n <<= 1
  const hop = n - tail, half = n >> 1
  const re = new Float64Array(n), im = new Float64Array(n)
  let spectrum = spectra.get(ir)
  if (!spectrum) {
    spectrum = [new Float64Array(n), new Float64Array(n)]
    spectrum[0].set(ir[0]); spectrum[1].set(ir[1])
    fft(spectrum[0], spectrum[1], false)
    spectra.set(ir, spectrum)
  }
  const [hre, him] = spectrum
  const out = stereo(l.length + tail)
  for (let at = 0; at < l.length; at += hop) {
    re.fill(0); im.fill(0)
    re.set(l.subarray(at, at + hop)); im.set(r.subarray(at, at + hop))
    fft(re, im, false)
    for (let k = 0; k <= half; k++) {
      const m = (n - k) & (n - 1)
      // Spektren der beiden reellen Kanäle trennen, je Kanal multiplizieren, wieder zusammensetzen
      const Lr = (re[k] + re[m]) / 2, Li = (im[k] - im[m]) / 2, Rr = (im[k] + im[m]) / 2, Ri = (re[m] - re[k]) / 2
      const Hr = (hre[k] + hre[m]) / 2, Hi = (him[k] - him[m]) / 2, Gr = (him[k] + him[m]) / 2, Gi = (hre[m] - hre[k]) / 2
      const Ar = Lr * Hr - Li * Hi, Ai = Lr * Hi + Li * Hr, Br = Rr * Gr - Ri * Gi, Bi = Rr * Gi + Ri * Gr
      re[k] = Ar - Bi; im[k] = Ai + Br
      // Das Spektrum eines reellen Signals ist an der Mitte gespiegelt
      re[m] = Ar + Bi; im[m] = Br - Ai
    }
    fft(re, im, true)
    const end = Math.min(n, out[0].length - at)
    for (let i = 0; i < end; i++) { out[0][at + i] += re[i]; out[1][at + i] += im[i] }
  }
  return out
}

export interface Space { seconds: number; predelay: number; damping: number; early: number }

/** Räume: Nachhallzeit, Vorverzögerung, Höhendämpfung (Hz) und Anteil früher Reflexionen */
export const spaces = {
  hof: { seconds: 1.9, predelay: 0.012, damping: 4200, early: 0.8 },
  basar: { seconds: 1.4, predelay: 0.008, damping: 3600, early: 1 },
  see: { seconds: 2.8, predelay: 0.03, damping: 3800, early: 0.3 },
  hoehle: { seconds: 3.6, predelay: 0.04, damping: 2600, early: 0.9 },
  taverne: { seconds: 1.2, predelay: 0.006, damping: 3000, early: 1.1 },
  // Orchestersaal, verbindet alle großen Schichten zu einem Klangkörper
  saal: { seconds: 2.6, predelay: 0.028, damping: 4600, early: 0.5 },
  nebel: { seconds: 4.2, predelay: 0.05, damping: 3200, early: 0.3 },
} as const satisfies Record<string, Space>

function impulse(s: Space, seed: string): Stereo {
  const n = Math.floor((s.seconds * 1.15 + s.predelay) * RATE)
  const out = stereo(n)
  for (const [c, buf] of out.entries()) {
    const rand = rng(seed + c)
    const pre = Math.floor(s.predelay * RATE)
    // Hohe Frequenzen klingen schneller ab als tiefe: das Filter schließt sich mit der Zeit
    let low = 0
    for (let i = pre; i < n; i++) {
      const t = (i - pre) / RATE
      const cutoff = 500 + (s.damping * 1.6 - 500) * Math.exp((-2.2 * t) / s.seconds)
      const k = 1 - Math.exp((-2 * Math.PI * cutoff) / RATE)
      low += k * ((rand() * 2 - 1) - low)
      buf[i] = low * Math.exp((-6.9 * t) / s.seconds) * Math.min(1, t / 0.012) * Math.sqrt(2 / k) * 0.5
    }
    for (let e = 0; e < 9; e++) {
      const at = pre + Math.floor((0.004 + 0.055 * rand() ** 1.3) * RATE)
      const g = s.early * (rand() < 0.5 ? -1 : 1) * (1 - e / 14) * 6
      for (let k = 0; k < 24; k++) buf[at + k] += (g * (1 - k / 24)) / 12
    }
    filter(buf, biquad('hp', 160), false)
  }
  const energy = Math.sqrt(out.reduce((a, b) => a + b.reduce((x, v) => x + v * v, 0), 0) / 2)
  for (const buf of out) for (let i = 0; i < n; i++) buf[i] /= energy
  return out
}

const rooms = new Map<string, Stereo>()

/** Hall als Kreis: Was am Ende ausklingt, klingt am Schleifenanfang weiter. */
export function reverb(send: Stereo, space: keyof typeof spaces, wrap: boolean): Stereo {
  if (!rooms.has(space)) rooms.set(space, impulse(spaces[space], space))
  const wet = convolve(send, rooms.get(space)!)
  const n = send[0].length
  return wet.map((w) => {
    const out = w.slice(0, n)
    if (wrap) for (let i = n; i < w.length; i++) out[i % n] += w[i]
    return out
  }) as Stereo
}

/** Lautheit nach ITU-R BS.1770 mit absolutem und relativem Gate, in LUFS */
export function loudness(x: Stereo): number {
  const w = x.map((c) => {
    const y = c.slice()
    filter(y, biquad('high', 1681.97, 0.7072, 4), false)
    filter(y, biquad('hp', 38.135, 0.5003), false)
    return y
  })
  const block = 0.4 * RATE, hop = 0.1 * RATE
  const power: number[] = []
  for (let i = 0; i + block <= w[0].length; i += hop) {
    let s = 0
    for (const c of w) for (let k = i; k < i + block; k++) s += c[k] * c[k]
    power.push(s / block)
  }
  const lufs = (p: number) => -0.691 + 10 * Math.log10(Math.max(p, 1e-12))
  const mean = (a: number[]) => a.reduce((s, v) => s + v, 0) / Math.max(1, a.length)
  const loud = power.filter((p) => lufs(p) > -70)
  const gate = lufs(mean(loud)) - 10
  return lufs(mean(loud.filter((p) => lufs(p) > gate)))
}

export function peak(x: Stereo): number {
  let m = 0
  for (const c of x) for (let i = 0; i < c.length; i++) { const v = Math.abs(c[i]); if (v > m) m = v }
  return m
}

/** Vorausschauender Begrenzer. Glättet nur einzelne Spitzen, läuft im Kreis. */
export function limit(x: Stereo, ceiling: number): void {
  const n = x[0].length, look = Math.floor(0.004 * RATE), release = Math.exp(-1 / (0.09 * RATE))
  const need = new Float32Array(n)
  for (let i = 0; i < n; i++) need[i] = Math.min(1, ceiling / Math.max(Math.abs(x[0][i]), Math.abs(x[1][i]), 1e-9))
  // Kleinster nötiger Faktor im Vorausfenster
  const min = new Float32Array(n)
  const deque: number[] = []
  let head = 0
  for (let j = 0; j < n + look; j++) {
    const v = need[j % n]
    while (deque.length > head && need[deque[deque.length - 1] % n] >= v) deque.pop()
    deque.push(j)
    if (j >= look) { while (deque[head] < j - look) head++; min[j - look] = need[deque[head] % n] }
  }
  let g = 1
  const gain = new Float32Array(n)
  for (let pass = 0; pass < 2; pass++) for (let i = 0; i < n; i++) { g = Math.min(min[i], 1 - (1 - g) * release); gain[i] = g }
  // Gleitender Mittelwert über das Fenster macht die Regelung knackfrei
  let sum = 0
  for (let k = 0; k < look; k++) sum += gain[(n - look + k) % n]
  for (let i = 0; i < n; i++) {
    sum += gain[i] - gain[(i - look + n) % n]
    const f = Math.min(sum / look, need[i])
    x[0][i] *= f; x[1][i] *= f
  }
}

/**
 * Summenbearbeitung je Spur: Bässe in die Mitte, Höhen in die Breite, sanfte Verdichtung,
 * etwas Bandsättigung. Alles läuft im Kreis, wenn das Material eine Schleife ist.
 */
export function master(x: Stereo, width: number, circular: boolean): void {
  const n = x[0].length
  const side = new Float32Array(n)
  for (let i = 0; i < n; i++) side[i] = (x[0][i] - x[1][i]) / 2
  filter(side, biquad('hp', 150), circular)
  for (let i = 0; i < n; i++) { const m = (x[0][i] + x[1][i]) / 2; x[0][i] = m + side[i] * width; x[1][i] = m - side[i] * width }

  const threshold = 10 ** ((loudness(x) - 1) / 10)
  const attack = 1 - Math.exp(-1 / (0.03 * RATE)), release = 1 - Math.exp(-1 / (0.25 * RATE))
  let level = threshold
  const step = (i: number) => {
    const e = (x[0][i] * x[0][i] + x[1][i] * x[1][i]) / 2
    level += (e - level) * (e > level ? attack : release)
    return level > threshold ? (threshold / level) ** 0.25 : 1 // Verhältnis 2:1
  }
  if (circular) for (let i = Math.max(0, n - 2 * RATE); i < n; i++) step(i)
  const gain = new Float32Array(n)
  for (let i = 0; i < n; i++) gain[i] = step(i)
  for (const c of x) for (let i = 0; i < n; i++) c[i] *= gain[i]

  const drive = 0.9 / Math.max(peak(x), 1e-6)
  for (const c of x) for (let i = 0; i < n; i++) c[i] = Math.tanh(c[i] * drive) / drive
}
