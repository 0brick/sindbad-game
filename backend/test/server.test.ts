import assert from 'node:assert/strict'
import { existsSync } from 'node:fs'
import { test } from 'node:test'
import { readConfig } from '../src/server/config.ts'
import { lobby, PASSWORD, startServer } from './server-helpers.ts'

const ADMIN_ROUTES = [
  ['POST', '/logout'], ['GET', '/me'], ['GET', '/games'], ['POST', '/games'], ['GET', '/games/1'], ['DELETE', '/games/1'],
  ['POST', '/games/1/start'], ['POST', '/games/1/code'], ['POST', '/games/1/abort'],
  ['POST', '/games/1/seats/0/release'], ['DELETE', '/games/1/seats/0'],
] as const

test('Konfiguration: Pflichtangaben, Mindestlänge, keine Werte in der Fehlermeldung', () => {
  const ok = { ADMIN_USER: 'a', ADMIN_PASSWORD: 'zwölf Zeichen!' }
  assert.equal(readConfig({ ...ok, PUBLIC_URL: 'https://spiel.example/pfad' }).origin, 'https://spiel.example')
  assert.equal(readConfig({ ...ok, PUBLIC_URL: 'https://spiel.example' }).secure, true)
  assert.throws(() => readConfig({}), /ADMIN_PASSWORD: fehlt/)
  assert.throws(() => readConfig({ ...ok, ADMIN_PASSWORD: 'geheim' }), (e: Error) => /12 Zeichen/.test(e.message) && !e.message.includes('geheim'))
  assert.throws(() => readConfig({ ...ok, ADMIN_PASSWORD: '<bitte ein langes Kennwort setzen>' }), /Beispielwert/)
  assert.throws(() => readConfig({ ...ok, PUBLIC_URL: 'ftp://x' }), /PUBLIC_URL/)
})

test('ohne Anmeldung ist jede Dashboard-Route gesperrt', async (t) => {
  const server = await startServer(t)
  const { seats } = await lobby(server, 1)
  for (const [method, url] of ADMIN_ROUTES) {
    for (const cookie of ['', 'sindbad-admin=falsch', `sindbad-admin=${seats[0]!}`]) {
      const r = await server.call(method, `/api/admin${url}`, method === 'POST' ? {} : undefined, { cookie })
      assert.deepEqual([r.status, r.body], [401, { error: 'login_required' }], `${method} ${url} mit "${cookie}"`)
    }
  }
})

test('Anmeldung: gleiche Meldung bei falschem Namen und Passwort, Abmelden wirkt auf dem Server', async (t) => {
  const { call } = await startServer(t)
  const wrongName = await call('POST', '/api/admin/login', { user: 'x', password: PASSWORD })
  const wrongPassword = await call('POST', '/api/admin/login', { user: 'leitung', password: 'x' })
  assert.deepEqual([wrongName.status, wrongName.body], [401, { error: 'login_failed' }])
  assert.deepEqual(wrongPassword.body, wrongName.body)
  assert.equal((await call('POST', '/api/admin/login', { user: ['leitung'], password: PASSWORD })).status, 400)

  const { cookie, headers } = await call('POST', '/api/admin/login', { user: 'leitung', password: PASSWORD })
  assert.match(String(headers['set-cookie']), /HttpOnly; SameSite=Strict/)
  assert.equal((await call('GET', '/api/admin/me', undefined, { cookie })).body.user, 'leitung')
  await call('POST', '/api/admin/logout', undefined, { cookie })
  assert.equal((await call('GET', '/api/admin/me', undefined, { cookie })).status, 401)
})

test('Anmeldung: nach 5 Fehlversuchen gesperrt, auch mit richtigem Passwort', async (t) => {
  const { call } = await startServer(t)
  for (let i = 0; i < 5; i++) assert.equal((await call('POST', '/api/admin/login', { user: 'leitung', password: 'x' })).status, 401)
  const r = await call('POST', '/api/admin/login', { user: 'leitung', password: PASSWORD })
  assert.deepEqual([r.status, r.body], [429, { error: 'rate_limited' }])
})

test('hinter HTTPS: sichere Cookies, und nur der Proxy selbst darf die Adresse nennen', async (t) => {
  const server = await startServer(t, { config: { secure: true, origin: 'https://spiel.example' } })
  const good = await server.call('POST', '/api/admin/login', { user: 'leitung', password: PASSWORD })
  assert.match(String(good.headers['set-cookie']), /^__Host-sindbad-admin=.*Path=\/; HttpOnly; Secure; SameSite=Strict/)
  assert.ok(good.headers['strict-transport-security'])
  const attempt = async (forwarded: string, remoteAddress = '172.18.0.1') => (await server.app.inject({
    method: 'POST', url: '/api/admin/login', headers: { 'x-forwarded-for': forwarded }, remoteAddress, payload: { user: 'x', password: 'x' },
  })).statusCode
  // Der Angreifer erfindet vordere Einträge, der Proxy hängt die echte Adresse hinten an.
  for (let i = 0; i < 5; i++) assert.equal(await attempt(`1.1.1.${i}, 9.9.9.9`), 401)
  assert.equal(await attempt('1.1.1.99, 9.9.9.9'), 429)
  assert.equal(await attempt('8.8.8.8'), 401, 'andere Personen sind nicht betroffen')
  // Direkt aus dem Internet zählt die Kopfzeile nicht.
  for (let i = 0; i < 5; i++) await attempt(`2.2.2.${i}`, '7.7.7.7')
  assert.equal(await attempt('2.2.2.99', '7.7.7.7'), 429)
})

test('fremde Herkunft wird abgelehnt, Sicherheits-Kopfzeilen sind gesetzt', async (t) => {
  const { call } = await startServer(t)
  const body = { user: 'leitung', password: PASSWORD }
  for (const origin of ['https://boese.example', 'null']) {
    assert.deepEqual((await call('POST', '/api/admin/login', body, { origin })).body, { error: 'origin' })
  }
  const r = await call('POST', '/api/admin/login', body, { origin: 'http://localhost:8080' })
  assert.equal(r.status, 200)
  assert.match(String(r.headers['content-security-policy']), /default-src 'self'.*frame-ancestors 'none'/)
  assert.equal(r.headers['x-content-type-options'], 'nosniff')
  assert.equal(r.headers['cache-control'], 'no-store')
})

test('Spielerwege sind von jeder Herkunft erreichbar, das Dashboard nicht', async (t) => {
  const server = await startServer(t)
  const { code } = await lobby(server, 0)
  const origin = 'https://anderer-server.example'
  const info = await server.call('GET', '/api/server', undefined, { origin })
  assert.deepEqual(info.body, { game: 'sindbad', protocol: 2 })
  assert.equal(info.headers['access-control-allow-origin'], '*')
  assert.equal(info.headers['access-control-allow-credentials'], undefined, 'Cookies bleiben außen vor')
  const preflight = await server.call('OPTIONS', '/api/join', undefined, { origin, 'access-control-request-method': 'POST', 'access-control-request-headers': 'content-type' })
  assert.deepEqual([preflight.status, preflight.headers['access-control-allow-headers']], [204, 'authorization, content-type'])
  const joined = await server.call('POST', '/api/join', { code, name: 'Gast', color: 'rot' }, { origin })
  assert.equal(joined.status, 201)
  assert.deepEqual(server.games.seatOf(joined.body.token), { gameId: 1, seat: 0 })
  assert.equal(joined.headers['set-cookie'], undefined)
  for (const url of ['/api/admin/me', '/api/adminserver', '/admin/']) assert.equal((await server.call('GET', url, undefined, { origin })).headers['access-control-allow-origin'], undefined, url)
})

test('die Übersicht unter /viewgame ist dieselbe App', { skip: !existsSync(new URL('../../app/build/web/index.html', import.meta.url)) && 'Webfassung nicht gebaut' }, async (t) => {
  const { call } = await startServer(t)
  const home = await call('GET', '/')
  for (const url of ['/viewgame', '/viewgame/']) {
    const r = await call('GET', url)
    assert.deepEqual([r.status, r.body], [200, home.body], url)
    assert.match(String(r.headers['content-security-policy']), /wasm-unsafe-eval/)
  }
})

test('zu viele Anfragen einer Adresse werden gebremst', async (t) => {
  const { call } = await startServer(t)
  let last = 200
  for (let i = 0; i < 301; i++) last = (await call('GET', '/api/server')).status
  assert.equal(last, 429)
  assert.equal((await call('GET', '/healthz')).status, 200, 'Dateien und Zustandsprüfung sind ausgenommen')
})

test('Partie erstellen: gültig, ungültig, unbekannte Felder', async (t) => {
  const server = await startServer(t)
  const admin = await server.login()
  const r = await admin('POST', '/games', { title: '  Freitagsrunde ', maxSeats: 4, variants: { mutualChallenge: true }, turnMinutes: 5 })
  assert.equal(r.status, 201)
  assert.match(r.body.code, /^[2-9A-HJKMNP-Z]{8}$/)
  const { title, status, maxSeats, turnMinutes, variants, seats } = r.body
  assert.deepEqual({ title, status, maxSeats, turnMinutes, variants, seats }, {
    title: 'Freitagsrunde', status: 'lobby', maxSeats: 4, turnMinutes: 5, variants: { mutualChallenge: true, strictAdventures: false }, seats: [],
  })
  for (const bad of [
    {}, { title: '', maxSeats: 2 }, { title: 'x'.repeat(61), maxSeats: 2 }, { title: 'x', maxSeats: 1 }, { title: 'x', maxSeats: 6 },
    { title: 'x', maxSeats: 2, turnMinutes: 0 }, { title: 'x', maxSeats: 2, status: 'finished' }, { title: 'a\u202eb', maxSeats: 2 }, { title: 'a\nb', maxSeats: 2 },
  ]) assert.equal((await admin('POST', '/games', bad)).status, 400, JSON.stringify(bad))
  assert.equal((await admin('GET', '/games')).body.length, 1)
})

test('unbekannte Partie und ungültige Kennung', async (t) => {
  const server = await startServer(t)
  const admin = await server.login()
  for (const [method, url] of ADMIN_ROUTES.filter(([, u]) => u.startsWith('/games/'))) {
    assert.deepEqual((await admin(method, url)).body, { error: 'not_found' }, url)
    assert.equal((await admin(method, url.replace('/1', '/abc'))).status, 400)
  }
})

test('Partie steuern: Code erneuern, starten, Platz freigeben, entfernen, abbrechen, löschen', async (t) => {
  const server = await startServer(t)
  const { admin, id, code, seats } = await lobby(server, 1)
  assert.deepEqual((await admin('POST', `/games/${id}/start`)).body, { error: 'too_few_players' })
  assert.deepEqual((await admin('POST', `/games/${id}/seats/0/release`)).body, { error: 'not_running' })

  const renewed = (await admin('POST', `/games/${id}/code`)).body.code
  assert.notEqual(renewed, code)
  assert.equal((await server.call('POST', '/api/join/check', { code })).status, 404)
  for (const [name, color] of [['Zwei', 'blau'], ['Drei', 'gelb']]) await server.call('POST', '/api/join', { code: renewed, name, color })

  const started = (await admin('POST', `/games/${id}/start`)).body
  assert.equal(started.status, 'running')
  assert.equal(started.game.hand, null, 'die Spielleitung sieht keine Handkarten')
  assert.ok(started.waitingFor !== null && started.log[0].event.type === 'started')
  assert.deepEqual((await admin('POST', `/games/${id}/start`)).body, { error: 'not_in_lobby' })
  assert.equal((await server.call('POST', '/api/join', { code: renewed, name: 'Spät', color: 'weiss' })).status, 404, 'laufende Partie ohne freien Platz')

  const released = (await admin('POST', `/games/${id}/seats/0/release`)).body
  assert.equal(released.seats[0].released, true)
  assert.equal(server.games.seatOf(seats[0]!), null, 'der alte Zugang ist ungültig')
  const check = (await server.call('POST', '/api/join/check', { code: renewed })).body
  assert.deepEqual(check.seats, [{ seat: 0, name: 'Spieler 0', color: 'rot' }])
  assert.deepEqual((await server.call('POST', '/api/join', { code: renewed, seat: 1 })).body, { error: 'seat_taken' })
  assert.equal((await server.call('POST', '/api/join', { code: renewed, seat: 0 })).status, 201)

  assert.equal((await admin('DELETE', `/games/${id}/seats/4`)).status, 404)
  const removed = (await admin('DELETE', `/games/${id}/seats/0`)).body
  assert.equal(removed.seats[0].removed, true)
  assert.equal((await admin('DELETE', `/games/${id}/seats/0`)).status, 404)
  assert.equal((await admin('POST', `/games/${id}/seats/0/release`)).status, 404)

  const aborted = (await admin('POST', `/games/${id}/abort`)).body
  assert.deepEqual([aborted.status, aborted.code], ['aborted', null])
  assert.deepEqual((await admin('POST', `/games/${id}/code`)).body, { error: 'game_over' })
  assert.deepEqual((await admin('POST', `/games/${id}/abort`)).body, { error: 'game_over' })
  assert.equal((await admin('DELETE', `/games/${id}`)).status, 200)
  assert.equal((await admin('GET', `/games/${id}`)).status, 404)
  assert.deepEqual(server.db.prepare('SELECT (SELECT count(*) FROM seats) + (SELECT count(*) FROM journal) AS n').get()!.n, 0)
})

test('bleibt nur einer übrig, endet die Partie ohne Sieger', async (t) => {
  const server = await startServer(t)
  const { admin, id } = await lobby(server, 2)
  await admin('POST', `/games/${id}/start`)
  const { status, winner, code } = (await admin('DELETE', `/games/${id}/seats/1`)).body
  assert.deepEqual({ status, winner, code }, { status: 'finished', winner: null, code: null })
})

test('Beitritt: Schreibweise des Codes egal, Name und Farbe eindeutig, ein Platz je Gerät, volle Partie', async (t) => {
  const server = await startServer(t)
  const { code, seats } = await lobby(server, 1, { maxSeats: 2 })
  const typed = ` ${code.slice(0, 4).toLowerCase()}-${code.slice(4)} `
  const check = await server.call('POST', '/api/join/check', { code: typed })
  assert.deepEqual(check.body, { title: 'Runde', status: 'lobby', colors: ['blau', 'gelb', 'gruen', 'weiss'] })
  const join = async (body: object, token = '') => (await server.call('POST', '/api/join', { code: typed, ...body }, { authorization: `Bearer ${token}` })).body.error
  assert.equal(await join({ name: 'SPIELER 0', color: 'blau' }), 'name_taken')
  assert.equal(await join({ name: 'Neu', color: 'rot' }), 'color_taken')
  assert.equal(await join({ name: 'Neu', color: 'blau' }, seats[0]), 'already_joined')
  assert.equal(await join({ seat: 0 }), 'invalid')
  for (const bad of [{ name: '', color: 'blau' }, { name: 'x'.repeat(21), color: 'blau' }, { name: 'x', color: 'lila' }, { name: 'x', color: 'blau', seat: 1 }]) {
    assert.equal(await join(bad), 'invalid')
  }
  assert.equal(await join({ name: 'Neu', color: 'blau' }), undefined)
  assert.equal(await join({ name: 'Voll', color: 'gelb' }), 'code_invalid')
})

test('Codes raten: nach 10 Fehlversuchen gesperrt', async (t) => {
  const server = await startServer(t)
  const { code } = await lobby(server, 0)
  for (let i = 0; i < 10; i++) assert.equal((await server.call('POST', i % 2 ? '/api/join' : '/api/join/check', { code: 'AAAAAAAA', ...(i % 2 && { name: 'x', color: 'rot' }) })).status, 404)
  assert.equal((await server.call('POST', '/api/join/check', { code })).status, 429)
})

test('Löschfristen: 30 Tage nach dem Ende, 90 Tage ohne Aktivität', async (t) => {
  let now = 0
  const server = await startServer(t, { now: () => now })
  const ended = await lobby(server, 2)
  const idle = await lobby(server, 2)
  await ended.admin('POST', `/games/${ended.id}/abort`)
  const day = 24 * 60 * 60_000
  now = 29 * day
  assert.equal(server.games.deleteExpired(), 0)
  now = 31 * day
  assert.equal(server.games.deleteExpired(), 1)
  assert.deepEqual(server.games.list().map((g) => g.id), [idle.id])
  now = 91 * day
  assert.equal(server.games.deleteExpired(), 1)
})
