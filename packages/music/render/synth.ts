/** Elektronische Klänge, die das Ensemble nach unten und in die Breite füllen. */
import { RATE } from './samples.ts'
import { rng, type Stereo } from './dsp.ts'

/**
 * sub    Sinus-Fundament unter dem Kontrabass
 * warm   breite, langsam atmende Fläche
 * growl  tiefer, aufreißender Blechersatz
 * boom   fallender Tiefschlag
 * riser  Rauschen, das bis zum Notenende ansteigt
 */
export const synths = ['sub', 'warm', 'growl', 'boom', 'riser'] as const
export type SynthId = (typeof synths)[number]
export const isSynth = (id: string): id is SynthId => (synths as readonly string[]).includes(id)

export interface Tone { midi: number; at: number; dur: number; gain: number; pan: number; seed: string }

const hz = (midi: number) => 440 * 2 ** ((midi - 69) / 12)

/** Sägezahn mit geglätteten Sprungstellen, damit hohe Töne nicht klirren */
function saw(phase: number, step: number): number {
  let v = 2 * phase - 1
  if (phase < step) { const t = phase / step; v -= t + t - t * t - 1 }
  else if (phase > 1 - step) { const t = (phase - 1) / step; v -= t * t + t + t + 1 }
  return v
}

/** Zustandsvariables Filter, dessen Grenzfrequenz sich laufend ändern darf */
class Svf {
  a = 0; b = 0
  run(x: number, cutoff: number, q: number, band = false): number {
    const g = Math.tan((Math.PI * Math.min(cutoff, 18000)) / RATE), k = 1 / q
    const v1 = (this.a + g * (x - this.b)) / (1 + g * (g + k)), v2 = this.b + g * v1
    this.a = 2 * v1 - this.a; this.b = 2 * v2 - this.b
    return band ? v1 : v2
  }
}

export function synth(out: Stereo, id: SynthId, n: Tone): void {
  const start = Math.round(n.at * RATE)
  const release = { sub: 0.35, warm: 1.6, growl: 0.7, boom: 0, riser: 0.12 }[id]
  const dur = id === 'boom' ? 2.6 : n.dur
  const len = Math.min(Math.floor((dur + release) * RATE), out[0].length - start)
  const rand = rng(n.seed + n.at + n.midi)
  const f = hz(n.midi)
  const env = (t: number, attack: number) => {
    const a = Math.min(1, t / attack), r = t > dur ? Math.max(0, 1 - (t - dur) / release) : 1
    return a * a * (3 - 2 * a) * r * r
  }
  const left = Math.cos(((n.pan + 1) * Math.PI) / 4) * Math.SQRT2 * n.gain
  const right = Math.sin(((n.pan + 1) * Math.PI) / 4) * Math.SQRT2 * n.gain

  if (id === 'sub') {
    for (let i = 0; i < len; i++) {
      const t = i / RATE, w = 2 * Math.PI * f * t
      const v = (Math.sin(w) + 0.3 * Math.sin(2 * w) + 0.1 * Math.sin(3 * w)) * env(t, 0.06) * 0.25
      out[0][start + i] += v * n.gain; out[1][start + i] += v * n.gain
    }
  } else if (id === 'boom') {
    const click = new Svf()
    let phase = 0
    for (let i = 0; i < len; i++) {
      const t = i / RATE
      phase += (36 + 95 * Math.exp(-t / 0.075)) / RATE
      const tail = Math.min(1, (len - i) / 4800)
      const v = (Math.tanh(1.8 * Math.sin(2 * Math.PI * phase)) * Math.exp(-t / 0.6) * tail + click.run(rand() * 2 - 1, 900, 0.7) * Math.exp(-t / 0.02) * 0.8) * 0.5
      out[0][start + i] += v * n.gain; out[1][start + i] += v * n.gain
    }
  } else if (id === 'riser') {
    const filters = [new Svf(), new Svf()]
    for (let i = 0; i < len; i++) {
      const p = Math.min(1, i / RATE / dur)
      const amp = p ** 2.6 * env(i / RATE, 0.01) * 0.6, cut = 260 * 26 ** p
      out[0][start + i] += filters[0].run(rand() * 2 - 1, cut, 1.4, true) * amp * left
      out[1][start + i] += filters[1].run(rand() * 2 - 1, cut * 1.07, 1.4, true) * amp * right
    }
  } else {
    const cents = id === 'warm' ? [-12, -7, -3, 3, 7, 12] : [-8, 0, 8, -1206, -1194]
    const steps = cents.map((c) => (f * 2 ** (c / 1200)) / RATE)
    const phases = cents.map(() => rand())
    const lp = [new Svf(), new Svf(), new Svf(), new Svf()]
    let cut = 400
    for (let i = 0; i < len; i++) {
      const t = i / RATE
      if (i % 16 === 0) {
        // Die Periode von 10 s teilt jede Schleifenlänge, die Fläche atmet also nahtlos weiter
        cut = id === 'warm' ? Math.max(f * 1.5, 480 + 520 * (1 + Math.sin((2 * Math.PI * (n.at + t)) / 10 + n.midi)))
          : 140 + 1500 * Math.min(1, t / 0.3) ** 2 * Math.exp(-Math.max(0, t - 0.3) / Math.max(0.5, dur * 0.4))
      }
      let l = 0, r = 0
      for (let k = 0; k < steps.length; k++) {
        phases[k] += steps[k]
        if (phases[k] >= 1) phases[k] -= 1
        const v = saw(phases[k], steps[k]), side = k % 2 ? 0.85 : 0.15
        l += v * side; r += v * (1 - side)
      }
      const amp = env(t, id === 'warm' ? 1.1 : 0.05) * 0.16
      l = lp[1].run(lp[0].run(l, cut, 0.6), cut, 0.8); r = lp[3].run(lp[2].run(r, cut, 0.6), cut, 0.8)
      if (id === 'growl') { l = Math.tanh(1.6 * l); r = Math.tanh(1.6 * r) }
      out[0][start + i] += l * amp * left; out[1][start + i] += r * amp * right
    }
  }
}
