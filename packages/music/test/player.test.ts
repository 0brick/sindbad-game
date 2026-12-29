import assert from 'node:assert/strict'
import { afterEach, beforeEach, test } from 'node:test'
import { Music } from '../src/player.ts'

/** Minimaler AudioContext, der mitschreibt, was wann geplant wurde. */
class Param {
  value = 1
  events: [string, number, number][] = []
  setValueAtTime(v: number, t: number) { this.events.push(['set', v, t]) }
  linearRampToValueAtTime(v: number, t: number) { this.events.push(['ramp', v, t]) }
  setTargetAtTime(v: number, t: number) { this.events.push(['target', v, t]) }
  cancelScheduledValues(t: number) { this.events = this.events.filter((e) => e[2] < t) }
}
class Node { gain = new Param(); frequency = new Param(); Q = new Param(); connect(n: unknown) { return n } disconnect() {} }
class Source extends Node {
  buffer: unknown; loop = false; loopStart = 0; loopEnd = 0; started: [number, number] | undefined; stopped: number | undefined
  onended: (() => void) | undefined
  start(at: number, offset = 0) { this.started = [at, offset] }
  stop(at: number) { this.stopped = at }
}
class Context {
  currentTime = 0
  destination = new Node()
  all: Source[] = []
  /** Nur die Spuren der Themen, ohne Einwürfe und Anläufe */
  get sources() { return this.all.filter((s) => s.loop) }
  get shots() { return this.all.filter((s) => !s.loop) }
  gains: Node[] = []
  createGain() { const n = new Node(); this.gains.push(n); return n }
  createBiquadFilter() { return new Node() }
  createBufferSource() { const s = new Source(); this.all.push(s); return s }
  async decodeAudioData() {
    return { sampleRate: 1000, duration: 4, numberOfChannels: 1, getChannelData: () => new Float32Array(61000) }
  }
}

const realFetch = globalThis.fetch
let requests: string[] = []
let fail = false
beforeEach(() => {
  requests = []; fail = false
  globalThis.fetch = (async (url: string) => { requests.push(url); return new Response(new Uint8Array(1), { status: fail ? 404 : 200 }) }) as typeof fetch
})
afterEach(() => { globalThis.fetch = realFetch })

const make = (cache?: number) => {
  const ctx = new Context()
  return { ctx, music: new Music({ baseUrl: '/music', context: ctx as unknown as BaseAudioContext, cache }) }
}
const near = (a: number, b: number) => assert.ok(Math.abs(a - b) < 1e-6, `${a} statt ${b}`)

test('Vier Spuren starten zugleich und schleifen exakt', async () => {
  const { ctx, music } = make()
  await music.play('basra')
  assert.equal(ctx.sources.length, 4)
  assert.equal(new Set(ctx.sources.map((s) => s.started!.join())).size, 1)
  for (const s of ctx.sources) { assert.equal(s.loop, true); near(s.loopEnd - s.loopStart, 60) }
})

test('Themenwechsel fällt auf den nächsten Taktstrich, altes und neues Thema überlappen', async () => {
  const { ctx, music } = make()
  await music.play('known-sea')
  const first = ctx.sources[0].started![0]
  ctx.currentTime = 7
  await music.play('spider', 'danger')
  const [start] = ctx.sources[4].started!
  near(Math.round((start - first) / 2.5) * 2.5, start - first)
  assert.ok(start > 6.9 && start <= 9.6, String(start))
  assert.ok(ctx.sources[0].stopped! > start + 1)
})

test('Rückkehr setzt am verlassenen Takt fort, nach langer Pause von vorn', async () => {
  const { ctx, music } = make()
  await music.play('known-sea')
  ctx.currentTime = 11
  await music.play('pirates')
  ctx.currentTime = 31
  await music.play('known-sea')
  near(ctx.sources[8].started![1], 0.25 - 0.03 + 12.5)
  ctx.currentTime = 40
  await music.play('pirates')
  ctx.currentTime = 400
  await music.play('known-sea')
  near(ctx.sources[16].started![1], 0.25 - 0.03)
})

test('Schnelle Wechsel während des Ladens: nur das letzte Thema startet', async () => {
  const { ctx, music } = make()
  await Promise.all([music.play('basra'), music.play('spider'), music.play('genie')])
  assert.equal(ctx.sources.length, 4)
  assert.equal(music.position!.theme, 'genie')
})

test('Fehlende Datei lässt die laufende Musik weiterspielen und ist später erneut ladbar', async (t) => {
  t.mock.method(console, 'warn', () => {})
  const { ctx, music } = make()
  await music.play('basra')
  fail = true
  await music.play('ayr')
  assert.equal(music.theme, 'basra')
  assert.equal(ctx.sources[0].stopped, undefined)
  fail = false
  await music.play('ayr')
  assert.equal(music.theme, 'ayr')
})

test('Dasselbe Thema erneut startet nicht neu, ändert aber die Stimmung', async () => {
  const { ctx, music } = make()
  await music.play('basra', 'calm')
  await music.play('basra', 'danger')
  assert.equal(ctx.sources.length, 4)
  assert.equal(music.mood, 'danger')
})

test('Speicher bleibt begrenzt, das laufende Thema wird nie verdrängt', async () => {
  const { music } = make(2)
  await music.play('basra')
  await music.preload('ayr', 'bur', 'nhill')
  requests = []
  await music.preload('basra')
  assert.equal(requests.length, 0)
  await music.preload('ayr')
  assert.equal(requests.length, 4)
})

test('Stoppen und neu beginnen', async () => {
  const { ctx, music } = make()
  await music.play('basra')
  ctx.currentTime = 5
  music.stop()
  assert.equal(music.position, undefined)
  await music.play('basra')
  assert.equal(ctx.sources.length, 8)
})

test('Anlauf landet genau auf dem Taktstrich des Themenwechsels', async () => {
  const { ctx, music } = make()
  await music.play('known-sea')
  assert.equal(ctx.shots.length, 0) // Zum Auftakt gibt es nichts zu überbrücken
  ctx.currentTime = 6.2
  await music.play('spider', 'danger')
  await new Promise((r) => setImmediate(r))
  const [from, offset] = ctx.shots[0].started!
  // Höhepunkt liegt 2,5 s nach Dateibeginn, die Einblendung des Themas 0,03 s vor dem Taktstrich
  near(from + 2.5 - offset, ctx.sources[4].started![0] + 0.03)
})

test('Themenwechsel klappt auch, wenn der Anlauf fehlt', async () => {
  globalThis.fetch = (async (url: string) => new Response(new Uint8Array(1), { status: url.includes('rise.') ? 404 : 200 })) as typeof fetch
  const { ctx, music } = make()
  await music.play('basra')
  await music.play('ayr')
  assert.equal(ctx.sources.length, 8)
  assert.equal(ctx.shots.length, 0)
})

test('Anlauf entfällt, wenn er erst nach dem Taktstrich geladen ist', async () => {
  const good = globalThis.fetch
  let arrive = () => {}
  globalThis.fetch = (async (url: string) => {
    if (url.includes('rise.')) await new Promise<void>((r) => { const before = arrive; arrive = () => { before(); r() } })
    return new Response(new Uint8Array(1))
  }) as typeof fetch
  const { ctx, music } = make()
  await music.play('basra')
  await music.play('ayr')
  ctx.currentTime = 9
  arrive()
  await new Promise((r) => setTimeout(r, 5))
  globalThis.fetch = good
  assert.equal(ctx.sources.length, 8)
  assert.equal(ctx.shots.length, 0)
})

const clip = { duration: 6 } as AudioBuffer

test('Unter der Stimme tritt die Musik zurück und kommt nach dem letzten Wort wieder', async () => {
  const { ctx, music } = make()
  ctx.currentTime = 10
  const done = music.say(clip)
  const [at] = ctx.shots[0].started!
  const under = ctx.gains.find((g) => g.gain.events.length === 2)!.gain.events
  assert.ok(under[0][1] < 1 && under[0][2] < at)
  assert.equal(under[1][1], 1)
  near(under[1][2], at + 6)
  ctx.shots[0].onended!()
  await done
})

test('Abgebrochene Stimme verstummt, und die Musik kommt sofort zurück', async () => {
  const { ctx, music } = make()
  const run = new AbortController()
  const done = music.say(clip, run.signal)
  ctx.currentTime = 2
  run.abort()
  await done
  assert.ok(ctx.shots[0].stopped! < 2.5)
  const last = ctx.gains.flatMap((g) => g.gain.events).filter((e) => e[1] === 1).at(-1)!
  near(last[2], 2)
  await music.say(clip, run.signal)
  assert.equal(ctx.shots.length, 1)
})
