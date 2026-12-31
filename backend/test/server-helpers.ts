import type { FastifyInstance } from 'fastify'
import assert from 'node:assert/strict'
import type { TestContext } from 'node:test'
import { buildApp } from '../src/server/app.ts'
import type { Config } from '../src/server/config.ts'
import { openDatabase } from '../src/server/db.ts'
import { Games, type GameDetail, type ServerMessage } from '../src/server/games.ts'

export const PASSWORD = 'ein langes Kennwort'

export interface Response { status: number; body: any; cookie: string; headers: Record<string, unknown> }

export async function startServer(t: TestContext, options: { path?: string; now?: () => number; config?: Partial<Config> } = {}) {
  const config: Config = {
    adminUser: 'leitung', adminPassword: PASSWORD, origin: 'http://localhost:8080', secure: false, port: 0, dbPath: ':memory:', ...options.config,
  }
  const db = openDatabase(options.path ?? ':memory:')
  const games = new Games(db, options.now)
  const app = await buildApp(config, games)
  let open = true
  const stop = async () => {
    if (!open) return
    open = false
    await app.close()
    db.close()
  }
  t.after(stop)

  const call = async (method: string, url: string, body?: unknown, headers: Record<string, string> = {}): Promise<Response> => {
    const r = await app.inject({ method: method as 'GET', url, headers, ...(body !== undefined && { payload: body as object }) })
    const cookie = [r.headers['set-cookie'] ?? []].flat().map((c) => c.split(';')[0]).join('; ')
    return { status: r.statusCode, body: r.body.startsWith('{') || r.body.startsWith('[') ? r.json() : r.body, cookie, headers: r.headers }
  }
  const login = async () => {
    const r = await call('POST', '/api/admin/login', { user: 'leitung', password: PASSWORD })
    assert.equal(r.status, 200)
    const cookie = r.cookie
    return (method: string, url: string, body?: unknown) => call(method, `/api/admin${url}`, body, { cookie })
  }
  return { app, db, games, call, login, stop }
}

/** Legt eine Partie an und setzt so viele Spieler hinein. Liefert deren Zugänge. */
export async function lobby(server: Awaited<ReturnType<typeof startServer>>, players: number, extra: object = {}) {
  const admin = await server.login()
  const game: GameDetail = (await admin('POST', '/games', { title: 'Runde', maxSeats: 5, ...extra })).body
  const seats: string[] = []
  for (let i = 0; i < players; i++) {
    const color = ['rot', 'blau', 'gelb', 'gruen', 'weiss'][i]
    const r = await server.call('POST', '/api/join', { code: game.code, name: `Spieler ${i}`, color }, { 'x-test': '1' })
    assert.equal(r.status, 201, JSON.stringify(r.body))
    seats.push(r.body.token)
  }
  return { admin, id: game.id, code: game.code!, seats }
}

type ViewMessage = Extract<ServerMessage, { type: 'view' }>

/** Spieler-Verbindung über das echte Netzwerk */
export class Client {
  messages: ServerMessage[] = []
  closed: { code: number; reason: string } | undefined
  socket: WebSocket
  #waiting: (() => void)[] = []

  /** `token` ist beim Zuschauen der Einladungscode. */
  constructor(app: FastifyInstance, token: string, headers: Record<string, string> = {}, path = '/api/play/ws') {
    const address = app.server.address()
    assert.ok(address && typeof address === 'object', 'Server lauscht nicht')
    // Node erlaubt hier anders als der Browser eigene Kopfzeilen.
    this.socket = new WebSocket(`ws://127.0.0.1:${address.port}${path}`, { protocols: ['sindbad', token], headers } as never)
    this.socket.onmessage = ({ data }) => {
      this.messages.push(JSON.parse(String(data)))
      this.#wake()
    }
    this.socket.onclose = ({ code, reason }) => {
      this.closed = { code, reason }
      this.#wake()
    }
    this.socket.onerror = () => {}
  }

  #wake() { for (const wake of this.#waiting.splice(0)) wake() }

  async until<T>(find: () => T | undefined | false): Promise<T> {
    const end = Date.now() + 5000
    for (;;) {
      const found = find()
      if (found) return found
      assert.ok(Date.now() < end, `Zeit abgelaufen: ${JSON.stringify(this.messages.slice(-2)).slice(0, 500)}`)
      await new Promise<void>((resolve) => {
        const timer = setTimeout(resolve, 200)
        this.#waiting.push(() => { clearTimeout(timer); resolve() })
      })
    }
  }

  get view(): ViewMessage | undefined { return this.messages.findLast((m) => m.type === 'view') }
  first<T extends ServerMessage['type']>(type: T) {
    return this.until(() => this.messages.find((m) => m.type === type) as Extract<ServerMessage, { type: T }> | undefined)
  }
  send(message: unknown) { this.socket.send(typeof message === 'string' ? message : JSON.stringify(message)) }
  close() { this.socket.close() }
}
