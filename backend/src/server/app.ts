import cookie from '@fastify/cookie'
import rateLimit, { normalizeIP } from '@fastify/rate-limit'
import fastifyStatic from '@fastify/static'
import websocket from '@fastify/websocket'
import Fastify, { type FastifyInstance, type FastifyReply, type FastifyRequest, type FastifyServerOptions } from 'fastify'
import { existsSync } from 'node:fs'
import { BlockList, isIPv6 } from 'node:net'
import { fileURLToPath } from 'node:url'
import type { WebSocket } from 'ws'
import { z } from 'zod'
import { actionSchema, IllegalAction } from '../rules/index.ts'
import type { Config } from './config.ts'
import { ApiError, COLORS, send, sendOff, type Games, type WatchEnd } from './games.ts'
import { FailLimiter, hash, newToken, sameText } from './secrets.ts'

const LOGIN_MS = 12 * 60 * 60_000
const MESSAGES_PER_SECOND = 10
const DASHBOARD = fileURLToPath(new URL('../../admin/dist', import.meta.url))
const GAME = fileURLToPath(new URL('../../../app/build/web', import.meta.url))

/** Steigt, wenn ältere Apps den Server nicht mehr verstehen. Die Serverliste der App vergleicht sie. */
export const PROTOCOL = 2
/** Unterprotokoll des WebSockets. An zweiter Stelle nennt die App ihren Zugang, denn Browser können dort keine Kopfzeilen setzen. */
export const SUBPROTOCOL = 'sindbad'

/**
 * Wege der Spieler. Die App kann von überall kommen: als Programm oder im Browser von einem anderen Server.
 * Sie brauchen keinen Herkunftsschutz, weil der Zugang nie von selbst mitgeschickt wird wie ein Cookie.
 */
const isPlayerPath = (url: string) => /^\/api\/(server|join|play|watch)\b/.test(url)

const DASHBOARD_CSP = "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'"
/** Flutter übersetzt WebAssembly und verbindet sich mit den Servern, die jemand in seine Liste einträgt. */
const GAME_CSP = "default-src 'self'; script-src 'self' 'wasm-unsafe-eval'; worker-src 'self' blob:; connect-src 'self' data: blob: http: https: ws: wss:; img-src 'self' data: blob:; media-src 'self' data: blob:; font-src 'self' data:; style-src 'self' 'unsafe-inline'; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'"

/** Sichtbare Zeichen und einfache Leerzeichen, keine Steuer- oder unsichtbaren Formatzeichen */
const text = (max: number) => z.string().trim().normalize('NFC').min(1).max(max).regex(/^[\p{L}\p{M}\p{N}\p{P}\p{S} ]+$/u)
const id = z.coerce.number().int().min(1)
const seat = z.coerce.number().int().min(0).max(4)
const code = z.string().max(20).transform((c) => c.toUpperCase().replace(/[\s-]/g, ''))

const loginBody = z.strictObject({ user: z.string().max(200), password: z.string().max(200) })
const gameBody = z.strictObject({
  title: text(60),
  maxSeats: z.int().min(2).max(5),
  variants: z.strictObject({ mutualChallenge: z.boolean().default(false), strictAdventures: z.boolean().default(false) }).prefault({}),
  turnMinutes: z.int().min(1).max(1440).nullable().default(null),
})
const joinBody = z.union([
  z.strictObject({ code, name: text(20), color: z.enum(COLORS) }),
  z.strictObject({ code, seat: z.int().min(0).max(4) }),
])
const messageBody = z.strictObject({
  id: z.string().max(40).optional(),
  version: z.int().min(0).optional(),
  action: z.union([
    actionSchema,
    z.strictObject({ type: z.literal('setReady'), ready: z.boolean() }),
    z.strictObject({ type: z.literal('leaveLobby') }),
  ]),
})

const privateNet = new BlockList()
for (const [net, bits] of [['127.0.0.0', 8], ['10.0.0.0', 8], ['172.16.0.0', 12], ['192.168.0.0', 16]] as const) privateNet.addSubnet(net, bits)
privateNet.addAddress('::1', 'ipv6')
privateNet.addSubnet('fc00::', 7, 'ipv6')

/** Nur der direkte Nachbar darf die Client-Adresse nennen, und nur aus einem privaten Netz. */
const trustedProxy = (address: string, hop: number) => hop === 0 && privateNet.check(address, isIPv6(address) ? 'ipv6' : 'ipv4')

export async function buildApp(config: Config, games: Games, logger: FastifyServerOptions['logger'] = false): Promise<FastifyInstance> {
  const app = Fastify({
    logger: logger && {
      ...(typeof logger === 'object' ? logger : {}),
      // Ohne IP-Adressen, Cookies und Inhalte
      serializers: { req: (req: FastifyRequest) => ({ method: req.method, url: req.url }) },
    },
    bodyLimit: 16 * 1024,
    requestTimeout: 30_000,
    trustProxy: config.secure ? trustedProxy : false,
  })

  const prefix = config.secure ? '__Host-' : ''
  const adminCookie = `${prefix}sindbad-admin`
  const cookieOptions = { path: '/', httpOnly: true, secure: config.secure, sameSite: 'strict' } as const

  /** Anmeldungen leben nur im Speicher: Ein Neustart, etwa nach einem neuen Passwort, beendet alle. */
  const logins = new Map<string, number>()
  const loginFails = new FailLimiter(5)
  const codeFails = new FailLimiter(10)
  const client = (request: FastifyRequest) => normalizeIP(request.ip, 64)

  await app.register(cookie)
  // Nur Anfragen, die etwas auslösen. Beim Öffnen lädt das Spiel auf einen Schlag viele Dateien.
  await app.register(rateLimit, { max: 300, timeWindow: 60_000, allowList: (request) => !request.url.startsWith('/api/') })
  await app.register(websocket, { options: { maxPayload: 4096 } })

  app.setErrorHandler((error: Error & { statusCode?: number }, request, reply) => {
    if (error instanceof ApiError) return reply.code(error.status).send({ error: error.message })
    if (error instanceof z.ZodError) return reply.code(400).send({ error: 'invalid' })
    if (error instanceof IllegalAction) return reply.code(409).send({ error: 'illegal' })
    if (error.statusCode === 429) return reply.code(429).send({ error: 'rate_limited' })
    if (error.statusCode && error.statusCode < 500) return reply.code(error.statusCode).send({ error: 'invalid' })
    request.log.error(error)
    return reply.code(500).send({ error: 'internal' })
  })
  app.setNotFoundHandler((_request, reply) => reply.code(404).send({ error: 'not_found' }))

  app.addHook('onRequest', async (request, reply) => {
    reply.headers({
      'content-security-policy': /^\/(admin|api)\b/.test(request.url) ? DASHBOARD_CSP : GAME_CSP,
      'x-content-type-options': 'nosniff',
      'referrer-policy': 'no-referrer',
      'x-robots-tag': 'noindex, nofollow',
      'cross-origin-opener-policy': 'same-origin',
      // Zusammen mit der Zeile darüber darf Flutter in mehreren Threads zeichnen
      'cross-origin-embedder-policy': 'require-corp',
      'cross-origin-resource-policy': 'same-origin',
      ...(config.secure && { 'strict-transport-security': 'max-age=31536000' }),
      ...(request.url.startsWith('/api/') && { 'cache-control': 'no-store' }),
    })
    if (isPlayerPath(request.url)) {
      reply.headers({
        'access-control-allow-origin': '*',
        'access-control-allow-headers': 'authorization, content-type',
        'access-control-max-age': '86400',
        'cross-origin-resource-policy': 'cross-origin',
      })
      return
    }
    // Browser nennen bei Änderungen und beim WebSocket immer ihre Herkunft. Fehlt sie, ist es kein Browser,
    // und fremde Seiten können dann auch keine Cookies mitschicken.
    const { origin } = request.headers
    if (origin !== undefined && origin !== config.origin && (request.ws || request.method !== 'GET')) throw new ApiError(403, 'origin')
  })

  app.get('/healthz', async () => ({ ok: true }))
  app.get('/robots.txt', async (_request, reply) => reply.type('text/plain').send('User-agent: *\nDisallow: /\n'))

  // Dashboard

  app.post('/api/admin/login', async (request, reply) => {
    const ip = client(request)
    if (loginFails.blocked(ip)) throw new ApiError(429, 'rate_limited')
    const { user, password } = loginBody.parse(request.body)
    const userOk = sameText(user, config.adminUser)
    const passwordOk = sameText(password, config.adminPassword)
    if (!userOk || !passwordOk) {
      loginFails.fail(ip)
      request.log.warn('admin login failed')
      throw new ApiError(401, 'login_failed')
    }
    const token = newToken()
    logins.set(hash(token), Date.now() + LOGIN_MS)
    reply.setCookie(adminCookie, token, { ...cookieOptions, maxAge: LOGIN_MS / 1000 })
    return { user: config.adminUser }
  })

  await app.register(async (admin) => {
    const session = (request: FastifyRequest) => hash(request.cookies[adminCookie] ?? '')
    admin.addHook('onRequest', async (request) => {
      if ((logins.get(session(request)) ?? 0) <= Date.now()) throw new ApiError(401, 'login_required')
    })
    const gameId = (request: FastifyRequest) => z.object({ id }).parse(request.params).id
    const gameSeat = (request: FastifyRequest) => z.object({ id, seat }).parse(request.params)

    admin.post('/logout', async (request, reply) => {
      logins.delete(session(request))
      reply.clearCookie(adminCookie, cookieOptions)
      return { ok: true }
    })
    admin.get('/me', async () => ({ user: config.adminUser }))
    admin.get('/games', async () => games.list())
    admin.post('/games', async (request, reply) => reply.code(201).send(games.create(gameBody.parse(request.body))))
    admin.get('/games/:id', async (request) => games.detail(gameId(request)))
    admin.delete('/games/:id', async (request) => {
      games.delete(gameId(request))
      return { ok: true }
    })
    admin.post('/games/:id/start', async (request) => {
      games.start(gameId(request))
      return games.detail(gameId(request))
    })
    admin.post('/games/:id/code', async (request) => games.renewCode(gameId(request)))
    admin.post('/games/:id/abort', async (request) => {
      games.abort(gameId(request))
      return games.detail(gameId(request))
    })
    admin.post('/games/:id/seats/:seat/release', async (request) => {
      const target = gameSeat(request)
      games.release(target.id, target.seat)
      return games.detail(target.id)
    })
    admin.delete('/games/:id/seats/:seat', async (request) => {
      const target = gameSeat(request)
      games.removeSeat(target.id, target.seat)
      return games.detail(target.id)
    })
  }, { prefix: '/api/admin' })

  // Spieler

  /** Führt `run` aus und zählt falsche Codes, damit niemand sie durchprobieren kann. */
  const guardCode = <T>(request: FastifyRequest, run: () => T): T => {
    const ip = client(request)
    if (codeFails.blocked(ip)) throw new ApiError(429, 'rate_limited')
    try {
      return run()
    } catch (error) {
      if (error instanceof ApiError && error.message === 'code_invalid') codeFails.fail(ip)
      throw error
    }
  }

  /** Für die Serverliste der App: Antwortet hier ein Sindbad-Server, und versteht er sie? */
  app.get('/api/server', async () => ({ game: 'sindbad', protocol: PROTOCOL }))
  for (const url of ['/api/join', '/api/join/check']) app.options(url, async (_request, reply) => reply.code(204).send())

  app.post('/api/join/check', async (request) => {
    const body = z.strictObject({ code }).parse(request.body)
    return guardCode(request, () => games.checkCode(body.code))
  })

  /** Der Zugang steht nur in dieser Antwort. Er gilt bis zum Ende der Partie, längstens bis zur Löschfrist von 90 Tagen. */
  app.post('/api/join', async (request, reply: FastifyReply) => {
    const body = joinBody.parse(request.body)
    const current = request.headers.authorization?.match(/^Bearer (\S+)$/)?.[1]
    return reply.code(201).send(guardCode(request, () => games.join(body, current)))
  })

  /** Zugang oder Code aus dem WebSocket-Unterprotokoll, leer ohne das eigene */
  const passOf = (request: FastifyRequest) => {
    const [name, pass = ''] = (request.headers['sec-websocket-protocol'] ?? '').split(',').map((part) => part.trim())
    return name === SUBPROTOCOL ? pass : ''
  }
  const seatOf = (request: FastifyRequest) => games.seatOf(passOf(request))

  app.get('/api/play/ws', {
    websocket: true,
    preValidation: async (request) => {
      if (!seatOf(request)) throw new ApiError(401, 'no_seat')
    },
  }, (socket: WebSocket, request) => {
    const place = seatOf(request)
    if (!place) return socket.close(4001, 'removed')
    let windowStart = 0
    let count = 0
    socket.on('message', (data) => {
      // Nach dem Entzug des Zugangs kann noch etwas ankommen, bis die Gegenseite das Schließen bestätigt.
      if (socket.readyState !== socket.OPEN) return
      const now = Date.now()
      if (now - windowStart >= 1000) [windowStart, count] = [now, 0]
      if (++count > MESSAGES_PER_SECOND) return socket.close(1008, 'rate_limited')
      try {
        receive(socket, place, String(data))
      } catch (error) {
        request.log.error(error)
        socket.close(1011, 'internal')
      }
    })
    socket.on('close', () => games.detach(place.gameId, place.seat, socket))
    games.attach(place.gameId, place.seat, socket)
  })

  /**
   * Zuschauen, etwa am Fernseher. Der Code wird erst nach dem Verbinden geprüft: Einen abgelehnten
   * Verbindungsaufbau kann ein Browser nicht von einem Netzausfall unterscheiden und versuchte es endlos.
   */
  app.get('/api/watch/ws', { websocket: true }, (socket: WebSocket, request) => {
    try {
      const gameId = guardCode(request, () => games.watch(passOf(request).toUpperCase(), socket))
      socket.on('close', () => games.unwatch(gameId, socket))
      socket.on('message', () => socket.close(1008, 'read_only'))
    } catch (error) {
      if (!(error instanceof ApiError)) throw error
      sendOff(socket, error.message as WatchEnd)
    }
  })

  function receive(socket: WebSocket, { gameId, seat }: { gameId: number; seat: number }, data: string) {
    let json: unknown
    try {
      json = JSON.parse(data)
    } catch { /* unten als ungültig abgelehnt */ }
    const parsed = messageBody.safeParse(json)
    if (!parsed.success) return send(socket, { type: 'rejected', id: null, reason: 'invalid' })
    const { id: messageId = null, version, action } = parsed.data
    try {
      if (action.type === 'setReady') return games.setReady(gameId, seat, action.ready)
      if (action.type === 'leaveLobby') return games.leaveLobby(gameId, seat)
      if (version === undefined) return send(socket, { type: 'rejected', id: messageId, reason: 'invalid' })
      if (!games.act(gameId, seat, version, action)) send(socket, { type: 'rejected', id: messageId, reason: 'stale' })
    } catch (error) {
      if (!(error instanceof IllegalAction)) throw error
      send(socket, { type: 'rejected', id: messageId, reason: 'illegal' })
    }
  }

  // Oberfläche

  if (existsSync(DASHBOARD)) await app.register(fastifyStatic, { root: DASHBOARD, prefix: '/admin/' })
  app.get('/admin', async (_request, reply) => reply.redirect('/admin/'))
  if (existsSync(`${GAME}/index.html`)) {
    await app.register(fastifyStatic, { root: GAME, prefix: '/', decorateReply: !existsSync(DASHBOARD) })
    // Übersicht für alle im Raum. Dieselbe App, sie erkennt den Weg an der Adresse.
    for (const url of ['/viewgame', '/viewgame/']) app.get(url, async (_request, reply) => reply.sendFile('index.html', GAME))
  } else app.get('/', async (_request, reply) => reply.redirect('/admin/'))

  // Regelmäßige Aufgaben

  /** Verbindungen, die seit der letzten Runde geantwortet haben */
  const alive = new WeakSet<WebSocket>()
  app.websocketServer.on('connection', (socket: WebSocket) => {
    alive.add(socket)
    socket.on('pong', () => alive.add(socket))
  })
  const every = (ms: number, run: () => void) => {
    const timer = setInterval(() => {
      try {
        run()
      } catch (error) {
        app.log.error(error)
      }
    }, ms)
    app.addHook('onClose', async () => clearInterval(timer))
  }
  every(1000, () => games.playTimeouts())
  every(30_000, () => {
    for (const socket of app.websocketServer.clients) {
      if (!alive.delete(socket)) socket.terminate()
      else socket.ping()
    }
  })
  every(60_000, () => {
    loginFails.cleanup()
    codeFails.cleanup()
    for (const [key, until] of logins) if (until <= Date.now()) logins.delete(key)
  })
  every(60 * 60_000, () => games.deleteExpired())

  return app
}
