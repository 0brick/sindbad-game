import assert from 'node:assert/strict'
import { mkdtempSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { test, type TestContext } from 'node:test'
import { autoAction, type State } from '../src/rules/index.ts'
import { Client, lobby, startServer } from './server-helpers.ts'

type Server = Awaited<ReturnType<typeof startServer>>

async function running(t: TestContext, players = 2, options: Parameters<typeof startServer>[1] = {}, extra = {}) {
  const server = await startServer(t, options)
  await server.app.listen({ host: '127.0.0.1', port: 0 })
  const game = await lobby(server, players, extra)
  const clients = game.seats.map((token) => new Client(server.app, token))
  for (const c of clients) await c.first('view')
  return { server, ...game, clients }
}
const stateOf = (server: Server, id: number) =>
  JSON.parse((server.db.prepare('SELECT state FROM games WHERE id = ?').get(id) as { state: string }).state) as State

test('Verbindung nur mit gültigem Zugang, die Herkunft ist egal', async (t) => {
  const { server, admin, id, seats, clients } = await running(t, 2)
  for (const token of ['falsch', 'x'.repeat(43)]) {
    const c = new Client(server.app, token)
    await c.until(() => c.closed)
    assert.equal(c.messages.length, 0)
  }
  // Ohne das eigene Unterprotokoll zählt auch ein gültiger Zugang nicht.
  const { statusCode } = await server.app.inject({ url: '/api/play/ws', headers: { 'sec-websocket-protocol': `anderes, ${seats[0]}` } })
  assert.notEqual(statusCode, 101)
  const own = new Client(server.app, seats[0]!, { origin: 'https://anderer-server.example' })
  assert.equal((await own.first('view')).you, 0)
  assert.equal(own.socket.protocol, 'sindbad', 'der Zugang wird nicht zurückgeschickt')
  await clients[1]!.until(() => clients[1]!.messages.some((m) => m.type === 'presence' && m.connected.length === 2))
  await admin('POST', `/games/${id}/seats/0/release`).then(() => admin('POST', `/games/${id}/abort`))
})

test('jede Partie bekommt ihren eigenen Plan, alle sehen denselben', async (t) => {
  const { server, admin, id, seats, clients: [a, b] } = await running(t, 2)
  assert.equal(a!.messages.some((m) => m.type === 'board'), false, 'im Wartebereich gibt es noch keinen Plan')
  await admin('POST', `/games/${id}/start`)
  await a!.until(() => a!.view!.status === 'running')
  const { plan } = await a!.first('board')
  assert.deepEqual((await b!.first('board')).plan, plan)
  assert.ok(a!.messages.findIndex((m) => m.type === 'board') < a!.messages.findIndex((m) => m.type === 'view' && m.game), 'der Plan kommt vor der Ansicht')
  const { world } = stateOf(server, id)
  assert.deepEqual(Object.keys(plan.nodes), Object.keys(world.nodes))
  assert.ok(Object.values(a!.view!.game!.figures).every((node) => plan.nodes[node!]))
  const again = new Client(server.app, seats[0]!)
  assert.deepEqual((await again.first('board')).plan, plan, 'nach dem Wiederverbinden derselbe Plan')

  const other = await lobby(server, 2)
  await admin('POST', `/games/${other.id}/start`)
  assert.notEqual(stateOf(server, other.id).world.seed, world.seed)
  assert.notDeepEqual(stateOf(server, other.id).world.nodes, world.nodes)
  assert.equal((await admin('GET', `/games/${id}`)).body.kinds.basra, 'city')
})

test('Partien aus der Zeit vor den erzeugten Plänen laufen weiter', async (t) => {
  const { server, admin, id, seats, clients } = await running(t, 2)
  await admin('POST', `/games/${id}/start`)
  await clients[0]!.until(() => clients[0]!.view!.status === 'running')
  for (const c of clients) c.close()
  await clients[1]!.until(() => clients[1]!.closed)
  const { world: _world, ...old } = stateOf(server, id)
  server.db.prepare('UPDATE games SET state = ? WHERE id = ?').run(JSON.stringify({ ...old, figures: { spider: 'nhill-4' } }), id)
  const c = new Client(server.app, seats[0]!)
  assert.ok((await c.first('board')).plan.nodes['nhill-4'])
})

test('Wartebereich: bereit melden und verlassen, Start nur durch die Spielleitung', async (t) => {
  const { admin, id, clients: [a, b, c] } = await running(t, 3)
  a!.send({ action: { type: 'setReady', ready: true } })
  await b!.until(() => b!.view!.seats[0]!.ready)
  for (const x of [a, b, c]) x!.send({ action: { type: 'setReady', ready: true } })
  c!.send({ action: { type: 'leaveLobby' } })
  assert.equal((await c!.first('closed')).reason, 'left')
  await b!.until(() => b!.view!.seats.length === 2)
  assert.equal((await admin('GET', `/games/${id}`)).body.status, 'lobby', 'alle bereit startet nichts')
  await admin('POST', `/games/${id}/start`)
  await a!.until(() => a!.view!.status === 'running')
  a!.send({ id: 'x', action: { type: 'leaveLobby' } })
  assert.equal((await a!.first('rejected')).reason, 'illegal')
})

test('Sabotage: ungültige, veraltete, fremde und doppelte Aktionen ändern nichts', async (t) => {
  const { server, admin, id, clients } = await running(t, 2)
  await admin('POST', `/games/${id}/start`)
  for (const c of clients) await c.until(() => c.view!.status === 'running')
  const before = JSON.stringify(stateOf(server, id))
  const turn = clients[0]!.view!.game!.turn
  const [active, other] = [clients[turn]!, clients[1 - turn]!]
  const reason = async (c: Client, message: unknown) => {
    const seen = c.messages.length
    c.send(message)
    const reply = await c.until(() => c.messages.slice(seen).find((m) => m.type === 'rejected'))
    return reply.type === 'rejected' && reply.reason
  }
  assert.equal(await reason(other, { version: 1, action: { type: 'rollMove' } }), 'illegal')
  assert.equal(await reason(active, { version: 0, action: { type: 'rollMove' } }), 'stale')
  assert.equal(await reason(active, { action: { type: 'rollMove' } }), 'invalid')
  assert.equal(await reason(active, { version: 1, action: { type: 'rollMove', value: 6 } }), 'invalid')
  assert.equal(await reason(active, { version: 1, action: { type: 'giveMoney' } }), 'invalid')
  assert.equal(await reason(active, { version: 1, action: { type: 'deposit', amount: -5 } }), 'invalid')
  assert.equal(await reason(active, { version: 1, action: { type: 'rollMove' }, seat: 0 }), 'invalid')
  assert.equal(await reason(active, 'kein json'), 'invalid')
  assert.equal(JSON.stringify(stateOf(server, id)), before)

  active.send({ version: 1, action: { type: 'rollMove' } })
  active.send({ version: 1, action: { type: 'rollMove' } })
  await active.until(() => active.view!.version === 2)
  await active.until(() => active.messages.some((m) => m.type === 'rejected' && m.reason === 'stale' && active.view!.version === 2))
  assert.equal(server.db.prepare('SELECT count(*) AS n FROM journal WHERE game_id = ?').get(id)!.n, 2)
})

test('Sabotage: Fluten und zu große Nachrichten trennen nur den Verursacher', async (t) => {
  const { clients: [a, b, c] } = await running(t, 3)
  for (let i = 0; i < 40; i++) a!.send({ action: { type: 'setReady', ready: i % 2 === 0 } })
  assert.equal((await a!.until(() => a!.closed)).code, 1008)
  b!.send('x'.repeat(5000))
  assert.equal((await b!.until(() => b!.closed)).code, 1009)
  const changes = c!.messages.filter((m) => m.type === 'view').length
  assert.ok(changes <= 11, `${changes} Änderungen`)
  assert.equal(c!.closed, undefined)
})

test('Platz freigeben und entfernen kappt die Verbindung, die Partie läuft weiter', async (t) => {
  const { server, admin, id, seats, clients: [a, b, c] } = await running(t, 3)
  await admin('POST', `/games/${id}/start`)
  await admin('POST', `/games/${id}/seats/0/release`)
  assert.equal((await a!.first('closed')).reason, 'released')
  const late = new Client(server.app, seats[0]!)
  await late.until(() => late.closed)
  await admin('DELETE', `/games/${id}/seats/1`)
  assert.equal((await b!.first('closed')).reason, 'removed')
  await c!.until(() => c!.view!.seats[1]!.removed && c!.view!.seats[0]!.released)
  await admin('POST', `/games/${id}/abort`)
  assert.equal((await c!.first('closed')).reason, 'aborted')
})

test('höchstens drei Verbindungen je Platz', async (t) => {
  const { server, seats, clients: [first] } = await running(t, 1)
  const more = [1, 2, 3].map(() => new Client(server.app, seats[0]!))
  for (const c of more) await c.first('view')
  assert.equal((await first!.until(() => first!.closed)).code, 4000)
})

test('Zeitlimit: Der Server handelt für den Säumigen, Hin und Her verlängert nichts, ohne Verbundene steht die Uhr', async (t) => {
  let now = 1_000_000
  const { server, admin, id, seats, clients } = await running(t, 2, { now: () => now }, { turnMinutes: 2 })
  await admin('POST', `/games/${id}/start`)
  for (const c of clients) await c.until(() => c.view!.status === 'running')
  const seat = clients[0]!.view!.game!.turn
  assert.equal(clients[0]!.view!.deadline, now + 120_000)

  // In Basra beliebig oft einzahlen und abheben hält die Uhr nicht an.
  const state = stateOf(server, id)
  state.phase = { type: 'port', seat, city: 'basra', told: [], offers: 0 }
  server.db.prepare('UPDATE games SET state = ? WHERE id = ?').run(JSON.stringify(state), id)
  now += 119_000
  server.games.act(id, seat, 1, { type: 'deposit', amount: 1 })
  server.games.playTimeouts()
  assert.equal(stateOf(server, id).phase.seat, seat)
  now += 1_000
  server.games.playTimeouts()
  assert.equal(stateOf(server, id).phase.seat, 1 - seat)
  await clients[0]!.until(() => clients[0]!.messages.some((m) => m.type === 'view' && m.events.some((e) => e.type === 'timedOut' && e.seat === seat)))
  assert.equal((await admin('GET', `/games/${id}`)).body.deadline, now + 120_000)

  for (const c of clients) c.close()
  await clients[0]!.until(() => !server.games.detail(id).seats.some((s) => s.connected))
  now += 10_000_000
  server.games.playTimeouts()
  assert.equal(stateOf(server, id).phase.seat, 1 - seat, 'niemand verbunden, also wartet die Partie')
  const back = new Client(server.app, seats[seat]!)
  assert.equal((await back.first('view')).deadline, now + 120_000)
})

const watcher = (server: Server, code: string) => new Client(server.app, code, {}, '/api/watch/ws')

test('Zuschauen: mit dem Code auch bei vollem Tisch, vom Wartebereich bis ins Spiel, nur Öffentliches', async (t) => {
  const { server, admin, id, code, clients: [a] } = await running(t, 2, {}, { maxSeats: 2 })
  const tv = watcher(server, code.toLowerCase())
  const waiting = await tv.first('view')
  assert.deepEqual([waiting.status, waiting.you, waiting.game, waiting.options], ['lobby', null, null, []])
  a!.send({ action: { type: 'setReady', ready: true } })
  await tv.until(() => tv.view!.seats[0]!.ready)
  await admin('POST', `/games/${id}/start`)
  await tv.until(() => tv.view!.status === 'running')
  assert.deepEqual((await tv.first('board')).plan, (await a!.first('board')).plan)
  assert.ok(tv.messages.findIndex((m) => m.type === 'board') < tv.messages.findIndex((m) => m.type === 'view' && m.game), 'der Plan kommt vor der Ansicht')
  assert.ok(tv.view!.events.some((e) => e.type === 'started'))

  // Alle sehen dasselbe, bis auf Handkarten und Entscheidungen
  const { you: _you, options: _options, game, ...seen } = a!.view!
  const { you, options, game: open, ...shown } = tv.view!
  assert.deepEqual([you, options, open!.hand], [null, [], null])
  assert.deepEqual({ ...shown, game: open }, { ...seen, game: { ...game, hand: null } })

  // Wer mitten in der Partie dazukommt, sieht die Zahl der Handkarten, aber nicht welche
  const state = stateOf(server, id)
  for (const p of state.players) p.hand = state.decks.green.splice(0, 3)
  server.db.prepare('UPDATE games SET state = ? WHERE id = ?').run(JSON.stringify(state), id)
  const late = watcher(server, code), { game: later } = await late.first('view')
  assert.equal(late.messages[0]!.type, 'board')
  assert.deepEqual([later!.hand, later!.players.map((p) => p.cards)], [null, [3, 3]])
  assert.ok(!JSON.stringify(later!.players).includes('hand'))
})

test('Zuschauen: wer etwas schickt, fliegt raus und ändert nichts', async (t) => {
  const { server, admin, id, code, clients: [a] } = await running(t, 2)
  await admin('POST', `/games/${id}/start`)
  await a!.until(() => a!.view!.status === 'running')
  const before = JSON.stringify(stateOf(server, id)), tv = watcher(server, code)
  const { version } = await tv.first('view')
  tv.send({ id: 'x', version, action: { type: 'rollMove' } })
  assert.equal((await tv.until(() => tv.closed)).code, 1008)
  assert.equal(JSON.stringify(stateOf(server, id)), before)
  assert.equal(a!.closed, undefined)
})

test('Zuschauen endet mit erneuertem Code, Abbruch und Löschen, der Platz am Tisch bleibt', async (t) => {
  const { server, admin, id, code, clients: [a] } = await running(t, 2)
  const first = watcher(server, code)
  await first.first('view')
  const next = (await admin('POST', `/games/${id}/code`)).body.code as string
  assert.equal((await first.first('closed')).reason, 'code_renewed')
  assert.equal(a!.closed, undefined)
  const old = watcher(server, code)
  assert.equal((await old.first('closed')).reason, 'code_invalid')
  assert.equal(old.messages.length, 1)
  const second = watcher(server, next)
  await second.first('view')
  await admin('POST', `/games/${id}/abort`)
  assert.equal((await second.first('closed')).reason, 'aborted')

  const other = await lobby(server, 0), third = watcher(server, other.code)
  await third.first('view')
  await admin('DELETE', `/games/${other.id}`)
  assert.equal((await third.first('closed')).reason, 'deleted')
})

test('Zuschauen: Codes raten zählt wie beim Beitritt, höchstens zehn je Partie', async (t) => {
  const { server, code } = await running(t, 1)
  const all = Array.from({ length: 10 }, () => watcher(server, code))
  for (const c of all) await c.first('view')
  const extra = watcher(server, code)
  assert.equal((await extra.first('closed')).reason, 'watch_full')
  all[0]!.close()
  await all[0]!.until(() => all[0]!.closed)
  await watcher(server, code).first('view')

  for (const guess of ['AAAAAAAA', 'x', ...Array(8).fill('BBBBBBBB')]) assert.equal((await watcher(server, guess).first('closed')).reason, 'code_invalid')
  assert.equal((await watcher(server, code).first('closed')).reason, 'rate_limited')
  assert.equal((await server.call('POST', '/api/join/check', { code })).status, 429)
})

test('Zuschauer halten die Uhr einer verlassenen Partie nicht am Laufen', async (t) => {
  let now = 1_000_000
  const { server, admin, id, code, clients } = await running(t, 2, { now: () => now }, { turnMinutes: 2 })
  await admin('POST', `/games/${id}/start`)
  const tv = watcher(server, code)
  assert.equal((await tv.first('view')).deadline, now + 120_000)
  for (const c of clients) c.close()
  await tv.until(() => tv.messages.some((m) => m.type === 'presence' && m.connected.length === 0))
  const before = JSON.stringify(stateOf(server, id))
  now += 10_000_000
  server.games.playTimeouts()
  assert.equal(JSON.stringify(stateOf(server, id)), before)
})

test('vollständige Partie über das Netz mit Serverneustart, keine Nachricht verrät fremde Karten', async (t) => {
  const dir = mkdtempSync(join(tmpdir(), 'sindbad-'))
  t.after(() => rmSync(dir, { recursive: true }))
  const path = join(dir, 'test.sqlite')
  let { server, admin, id, seats, clients } = await running(t, 3, { path })
  await admin('POST', `/games/${id}/start`)
  // Fast am Ziel, damit die Partie nicht Hunderte Züge dauert
  const rich = stateOf(server, id)
  for (const p of rich.players) p.vault = 985_000
  server.db.prepare('UPDATE games SET state = ? WHERE id = ?').run(JSON.stringify(rich), id)
  for (const c of clients) c.close()

  const connect = async () => {
    clients = seats.map((token) => new Client(server.app, token))
    for (const c of clients) await c.first('view')
  }
  await connect()
  let restarted = false
  for (let step = 0; ; step++) {
    assert.ok(step < 2000, 'Partie endet nicht')
    const state = stateOf(server, id)
    if (state.phase.type === 'over') break
    if (state.round === 3 && !restarted) {
      restarted = true
      const before = JSON.stringify(state)
      await server.stop()
      server = await startServer(t, { path })
      await server.app.listen({ host: '127.0.0.1', port: 0 })
      assert.equal(JSON.stringify(stateOf(server, id)), before)
      await connect()
    }
    const c = clients[state.phase.seat]!
    const { version } = server.db.prepare('SELECT version FROM games WHERE id = ?').get(id) as { version: number }
    const view = await c.until(() => c.view!.version === version && c.view)
    assert.ok(view.options.length > 0)
    const sell = view.options.find((o) => o.type === 'sell')
    c.send({ id: String(step), version, action: sell ? { type: 'sell', goods: sell.max } : autoAction(state) })
    await c.until(() => c.view!.version > version)
    if (step % 9 === 8) await new Promise((r) => setTimeout(r, 1000))
    // Kein Mitspieler erfährt Handkarten, die er nicht offen gesehen hat.
    const after = stateOf(server, id)
    for (const other of clients) {
      const latest = other.view!
      if (latest.version !== version + 1 || !latest.game) continue
      assert.deepEqual(latest.game.hand, after.players[latest.you!]!.hand)
      assert.ok(!JSON.stringify(latest.game.players).includes('hand'))
      assert.ok(latest.options.length === 0 || after.phase.seat === latest.you)
    }
  }
  assert.ok(restarted)
  await clients[0]!.until(() => clients[0]!.view!.status === 'finished')
  const detail = server.games.detail(id)
  assert.ok(detail.winner !== null && detail.code === null)
})
