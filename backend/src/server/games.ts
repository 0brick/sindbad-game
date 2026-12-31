import { randomInt } from 'node:crypto'
import type { DatabaseSync } from 'node:sqlite'
import type { WebSocket } from 'ws'
import { dress, generate, type Plan } from '../../../packages/board/src/index.ts'
import {
  apply, autoAction, createGame, fixedWorld, forLog, IllegalAction, legalActions, removePlayer, viewFor,
  type Action, type GameEvent, type LogEvent, type NodeKind, type Option, type Result, type State, type Variants, type View,
} from '../rules/index.ts'
import { transaction } from './db.ts'
import { hash, newCode, newToken } from './secrets.ts'

export const COLORS = ['rot', 'blau', 'gelb', 'gruen', 'weiss'] as const
export type Color = (typeof COLORS)[number]
export type Status = 'lobby' | 'running' | 'finished' | 'aborted'

/** Erwarteter Fehler, dessen Kennung der Aufrufer sehen darf */
export class ApiError extends Error {
  status: number
  constructor(status: number, code: string) {
    super(code)
    this.status = status
  }
}

interface GameRow {
  id: number
  title: string
  code: string | null
  status: Status
  max_seats: number
  variants: string
  turn_minutes: number | null
  version: number
  state: string | null
  created_at: number
  updated_at: number
}

interface SeatRow {
  game_id: number
  seat: number
  name: string
  color: Color
  ready: number
  token_hash: string | null
}

export interface SeatInfo {
  seat: number
  name: string
  color: Color
  ready: boolean
  connected: boolean
  /** Freigegeben: Wer den Code kennt, darf den Platz übernehmen */
  released: boolean
  removed: boolean
}

export interface GameSummary {
  id: number
  title: string
  status: Status
  code: string | null
  maxSeats: number
  turnMinutes: number | null
  variants: Variants
  createdAt: number
  updatedAt: number
  seats: SeatInfo[]
  /** Platz, auf dessen Entscheidung die Partie wartet */
  waitingFor: number | null
  winner: number | null
}

export interface GameDetail extends GameSummary {
  /** Zeitpunkt, zu dem der Server für den wartenden Platz handelt */
  deadline: number | null
  game: View | null
  /** Art jedes Felds, damit das Logbuch Orte benennen kann */
  kinds: Record<string, NodeKind>
  log: { at: number; event: LogEvent }[]
}

export type ServerMessage =
  | {
      type: 'view'
      version: number
      status: Status
      title: string
      /** Eigener Platz, `null` für Zuschauer */
      you: number | null
      seats: SeatInfo[]
      game: View | null
      options: Option[]
      deadline: number | null
      events: GameEvent[]
    }
  /** Der eingerichtete Plan. Kommt einmal je Verbindung und vor der ersten Ansicht einer laufenden Partie. */
  | { type: 'board'; plan: Plan }
  | { type: 'presence'; connected: number[] }
  | { type: 'rejected'; id: string | null; reason: 'stale' | 'illegal' | 'invalid' }
  | { type: 'closed'; reason: 'aborted' | 'deleted' | 'released' | 'removed' | 'left' | WatchEnd }

/** Warum jemand nicht oder nicht mehr zuschauen darf */
export type WatchEnd = 'code_invalid' | 'code_renewed' | 'rate_limited' | 'watch_full'

export interface NewGame {
  title: string
  maxSeats: number
  variants: Variants
  turnMinutes: number | null
}

export type JoinRequest = { code: string } & ({ name: string; color: Color } | { seat: number })

const DAY = 24 * 60 * 60_000
const MAX_SOCKETS_PER_SEAT = 3
const MAX_WATCHERS = 10

/**
 * Verwaltet alle Partien. Jede Änderung läuft synchron durch: laden, Regeln anwenden, in einer
 * Transaktion speichern, erst danach verschicken. Dadurch können sich Aktionen nie überholen.
 */
export class Games {
  #db: DatabaseSync
  #now: () => number
  /** Offene Verbindungen je Partie und Platz */
  #sockets = new Map<number, Map<number, Set<WebSocket>>>()
  /** Zuschauer je Partie. Sie zählen nicht als anwesend, sonst liefe die Uhr einer verlassenen Partie vor dem Fernseher weiter. */
  #watchers = new Map<number, Set<WebSocket>>()
  /** Seit wann die Partie auf denselben Platz im selben Zug wartet. Beginnt nach einem Neustart von vorn. */
  #clocks = new Map<number, { key: string; since: number }>()
  /** Eingerichtete Pläne laufender Partien. Sie folgen aus dem Startwert und werden nicht gespeichert. */
  #plans = new Map<number, Plan>()

  constructor(db: DatabaseSync, now: () => number = Date.now) {
    this.#db = db
    this.#now = now
  }

  // Dashboard

  list(): GameSummary[] {
    const rows = this.#db.prepare('SELECT * FROM games ORDER BY updated_at DESC, id DESC').all() as unknown as GameRow[]
    return rows.map((row) => this.#summary(row))
  }

  detail(id: number): GameDetail {
    const row = this.#game(id)
    const state = parseState(row)
    const entries = this.#db
      .prepare('SELECT at, events FROM journal WHERE game_id = ? ORDER BY version DESC LIMIT 60')
      .all(id) as { at: number; events: string }[]
    return {
      ...this.#summary(row),
      deadline: this.#deadline(row, state),
      game: state && viewFor(state, null),
      kinds: Object.fromEntries(Object.entries(state?.world.nodes ?? {}).map(([node, { kind }]) => [node, kind])),
      log: entries.reverse().flatMap(({ at, events }) => (JSON.parse(events) as GameEvent[]).map((e) => ({ at, event: forLog(e) }))),
    }
  }

  create({ title, maxSeats, variants, turnMinutes }: NewGame): GameSummary {
    const now = this.#now()
    const { lastInsertRowid } = this.#withNewCode((code) => this.#db
      .prepare('INSERT INTO games (title, code, max_seats, variants, turn_minutes, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?)')
      .run(title, code, maxSeats, JSON.stringify(variants), turnMinutes, now, now))
    return this.#summary(this.#game(Number(lastInsertRowid)))
  }

  renewCode(id: number): GameSummary {
    const { status } = this.#game(id)
    if (status !== 'lobby' && status !== 'running') throw new ApiError(409, 'game_over')
    this.#withNewCode((code) => this.#db.prepare('UPDATE games SET code = ? WHERE id = ?').run(code, id))
    this.#dismiss(id, 'code_renewed')
    return this.#summary(this.#game(id))
  }

  start(id: number) {
    const row = this.#game(id)
    if (row.status !== 'lobby') throw new ApiError(409, 'not_in_lobby')
    const seats = this.#seats(id).map((s) => s.seat)
    if (seats.length < 2) throw new ApiError(409, 'too_few_players')
    const seed = newCode()
    const created = createGame(seats, JSON.parse(row.variants), randomInt, { seed, ...generate(seed) })
    this.#eachSocket(id, (socket) => this.#sendPlan(socket, id, created.state))
    this.#commit(row, created, null, { type: 'start' })
  }

  /** Der alte Zugang verfällt sofort, mit dem Code kann jemand den Platz übernehmen. */
  release(id: number, seat: number) {
    const row = this.#game(id)
    if (row.status !== 'running') throw new ApiError(409, 'not_running')
    this.#activeSeat(row, seat)
    this.#db.prepare('UPDATE seats SET token_hash = NULL WHERE game_id = ? AND seat = ?').run(id, seat)
    this.#disconnect(id, seat, 'released')
    this.#broadcast(id)
  }

  removeSeat(id: number, seat: number) {
    const row = this.#game(id)
    if (row.status === 'lobby') return this.#leave(id, seat, 'removed')
    if (row.status !== 'running') throw new ApiError(409, 'not_running')
    this.#activeSeat(row, seat)
    const result = removePlayer(parseState(row)!, seat, randomInt)
    this.#db.prepare('UPDATE seats SET token_hash = NULL WHERE game_id = ? AND seat = ?').run(id, seat)
    this.#disconnect(id, seat, 'removed')
    this.#commit(row, result, null, { type: 'remove', seat })
  }

  abort(id: number) {
    const { status } = this.#game(id)
    if (status !== 'lobby' && status !== 'running') throw new ApiError(409, 'game_over')
    this.#db.prepare("UPDATE games SET status = 'aborted', code = NULL, updated_at = ? WHERE id = ?").run(this.#now(), id)
    this.#disconnectAll(id, 'aborted')
  }

  delete(id: number) {
    this.#game(id)
    this.#db.prepare('DELETE FROM games WHERE id = ?').run(id)
    this.#disconnectAll(id, 'deleted')
  }

  // Beitritt

  /** Freie Farben im Wartebereich oder freigegebene Plätze einer laufenden Partie. */
  checkCode(code: string) {
    const row = this.#byCode(code)
    const seats = this.#seatInfos(row)
    if (row.status === 'running') {
      return { title: row.title, status: row.status, seats: seats.filter((s) => s.released).map(({ seat, name, color }) => ({ seat, name, color })) }
    }
    return { title: row.title, status: row.status, colors: COLORS.filter((c) => !seats.some((s) => s.color === c)) }
  }

  /** `current` ist der Zugang, den der Browser schon hat: Niemand soll eine Partie mit mehreren Plätzen füllen. */
  join(request: JoinRequest, current?: string): { token: string; seat: number } {
    const row = this.#byCode(request.code)
    if (current && this.seatOf(current)?.gameId === row.id) throw new ApiError(409, 'already_joined')
    const token = newToken()
    const seats = this.#seatInfos(row)
    if (row.status === 'running') {
      if (!('seat' in request) || !seats.some((s) => s.seat === request.seat && s.released)) throw new ApiError(409, 'seat_taken')
      this.#db.prepare('UPDATE seats SET token_hash = ? WHERE game_id = ? AND seat = ?').run(hash(token), row.id, request.seat)
      this.#broadcast(row.id)
      return { token, seat: request.seat }
    }
    if (!('name' in request)) throw new ApiError(400, 'invalid')
    const { name, color } = request
    if (seats.some((s) => s.name.toLowerCase() === name.toLowerCase())) throw new ApiError(409, 'name_taken')
    if (seats.some((s) => s.color === color)) throw new ApiError(409, 'color_taken')
    const seat = [0, 1, 2, 3, 4].find((n) => !seats.some((s) => s.seat === n))!
    this.#db
      .prepare('INSERT INTO seats (game_id, seat, name, color, token_hash) VALUES (?, ?, ?, ?, ?)')
      .run(row.id, seat, name, color, hash(token))
    this.#touch(row.id)
    this.#broadcast(row.id)
    return { token, seat }
  }

  /** Ordnet einen Zugang seinem Platz zu. Abgebrochene Partien haben keine gültigen Zugänge mehr. */
  seatOf(token: string): { gameId: number; seat: number } | null {
    const row = this.#db
      .prepare("SELECT s.game_id, s.seat FROM seats s JOIN games g ON g.id = s.game_id WHERE s.token_hash = ? AND g.status <> 'aborted'")
      .get(hash(token)) as { game_id: number; seat: number } | undefined
    return row ? { gameId: row.game_id, seat: row.seat } : null
  }

  // Spielen

  setReady(gameId: number, seat: number, ready: boolean) {
    if (this.#game(gameId).status !== 'lobby') throw new IllegalAction()
    this.#db.prepare('UPDATE seats SET ready = ? WHERE game_id = ? AND seat = ?').run(Number(ready), gameId, seat)
    this.#broadcast(gameId)
  }

  leaveLobby(gameId: number, seat: number) {
    if (this.#game(gameId).status !== 'lobby') throw new IllegalAction()
    this.#leave(gameId, seat, 'left')
  }

  /** Liefert `false`, wenn sich die Aktion auf einen überholten Stand bezieht. Wirft bei unerlaubter Aktion. */
  act(gameId: number, seat: number, version: number, action: Action): boolean {
    const row = this.#game(gameId)
    if (row.status !== 'running') throw new IllegalAction()
    if (row.version !== version) return false
    this.#commit(row, apply(parseState(row)!, seat, action, randomInt), seat, action)
    return true
  }

  attach(gameId: number, seat: number, socket: WebSocket) {
    const game = this.#sockets.get(gameId) ?? new Map<number, Set<WebSocket>>()
    this.#sockets.set(gameId, game)
    // Solange niemand da war, stand die Uhr.
    if (game.size === 0) this.#clocks.delete(gameId)
    const own = game.get(seat) ?? new Set()
    game.set(seat, own)
    if (own.size >= MAX_SOCKETS_PER_SEAT) [...own][0]!.close(4000, 'replaced')
    own.add(socket)
    this.#sendPlan(socket, gameId, parseState(this.#game(gameId)))
    this.#send(socket, gameId, seat, [])
    this.#presence(gameId)
  }

  detach(gameId: number, seat: number, socket: WebSocket) {
    const game = this.#sockets.get(gameId)
    const own = game?.get(seat)
    if (!game || !own?.delete(socket)) return
    if (own.size === 0) game.delete(seat)
    if (game.size === 0) {
      this.#sockets.delete(gameId)
      this.#forgetPlan(gameId)
    }
    this.#presence(gameId)
  }

  /**
   * Lässt jemanden mit dem Einladungscode zuschauen, auch wenn alle Plätze besetzt sind. Zu sehen ist nur,
   * was ohnehin alle am Tisch sehen. Liefert die Partie, der Code gilt nur bis zu ihrem Ende.
   */
  watch(code: string, socket: WebSocket): number {
    const row = this.#db.prepare('SELECT * FROM games WHERE code = ?').get(code) as unknown as GameRow | undefined
    if (!row) throw new ApiError(404, 'code_invalid')
    const watchers = this.#watchers.get(row.id) ?? new Set()
    if (watchers.size >= MAX_WATCHERS) throw new ApiError(409, 'watch_full')
    this.#watchers.set(row.id, watchers.add(socket))
    this.#sendPlan(socket, row.id, parseState(row))
    this.#send(socket, row.id, null, [])
    return row.id
  }

  unwatch(gameId: number, socket: WebSocket) {
    const watchers = this.#watchers.get(gameId)
    if (!watchers?.delete(socket) || watchers.size > 0) return
    this.#watchers.delete(gameId)
    this.#forgetPlan(gameId)
  }

  /**
   * Handelt für alle, deren Zeit abgelaufen ist. Die Uhr läuft nur, solange jemand verbunden ist,
   * sonst würde der Server eine verlassene Partie allein zu Ende spielen.
   */
  playTimeouts() {
    const rows = this.#db
      .prepare("SELECT id FROM games WHERE status = 'running' AND turn_minutes IS NOT NULL")
      .all() as { id: number }[]
    for (const { id } of rows) {
      if (!this.#sockets.has(id)) continue
      let row = this.#game(id)
      let state = parseState(row)!
      if (this.#now() < this.#deadline(row, state)!) continue
      const key = clockKey(state)
      const { seat } = state.phase
      while (row.status === 'running' && clockKey(state) === key) {
        const action = autoAction(state)
        const result = apply(state, state.phase.seat!, action, randomInt)
        result.events.unshift({ type: 'timedOut', seat: seat! })
        this.#commit(row, result, seat, { ...action, auto: true })
        row = this.#game(id)
        state = parseState(row)!
      }
    }
  }

  /** Löschfristen: 30 Tage nach dem Ende, 90 Tage nach der letzten Aktivität. */
  deleteExpired() {
    const now = this.#now()
    const rows = this.#db
      .prepare("SELECT id FROM games WHERE updated_at < CASE WHEN status IN ('finished', 'aborted') THEN ? ELSE ? END")
      .all(now - 30 * DAY, now - 90 * DAY) as { id: number }[]
    for (const { id } of rows) this.delete(id)
    return rows.length
  }

  // Speichern und Verteilen

  #commit(row: GameRow, { state, events }: Result, seat: number | null, action: object) {
    const version = row.version + 1
    const over = state.phase.type === 'over'
    transaction(this.#db, () => {
      this.#db
        .prepare('UPDATE games SET state = ?, version = ?, status = ?, code = ?, updated_at = ? WHERE id = ?')
        .run(JSON.stringify(state), version, over ? 'finished' : 'running', over ? null : row.code, this.#now(), row.id)
      this.#db
        .prepare('INSERT INTO journal (game_id, version, at, seat, action, events) VALUES (?, ?, ?, ?, ?, ?)')
        .run(row.id, version, this.#now(), seat, JSON.stringify(action), JSON.stringify(events))
    })
    this.#broadcast(row.id, events)
  }

  #broadcast(gameId: number, events: GameEvent[] = []) {
    for (const [seat, sockets] of this.#sockets.get(gameId) ?? []) {
      for (const socket of sockets) this.#send(socket, gameId, seat, events)
    }
    for (const socket of this.#watchers.get(gameId) ?? []) this.#send(socket, gameId, null, events)
  }

  /** `seat = null` für Zuschauer */
  #send(socket: WebSocket, gameId: number, seat: number | null, events: GameEvent[]) {
    const row = this.#game(gameId)
    const state = parseState(row)
    send(socket, {
      type: 'view',
      version: row.version,
      status: row.status,
      title: row.title,
      you: seat,
      seats: this.#seatInfos(row, state),
      game: state && viewFor(state, seat),
      options: state && seat !== null ? legalActions(state, seat) : [],
      deadline: this.#deadline(row, state),
      events,
    })
  }

  #sendPlan(socket: WebSocket, gameId: number, state: State | null) {
    if (!state) return
    const plan = this.#plans.get(gameId) ?? dress(state.world, state.world.seed)
    this.#plans.set(gameId, plan)
    send(socket, { type: 'board', plan })
  }

  #forgetPlan(gameId: number) {
    if (!this.#sockets.has(gameId) && !this.#watchers.has(gameId)) this.#plans.delete(gameId)
  }

  #presence(gameId: number) {
    const connected = [...this.#sockets.get(gameId)?.keys() ?? []].sort()
    this.#eachSocket(gameId, (socket) => send(socket, { type: 'presence', connected }))
  }

  #eachSocket(gameId: number, run: (socket: WebSocket) => void) {
    for (const sockets of [...this.#sockets.get(gameId)?.values() ?? [], this.#watchers.get(gameId) ?? []]) for (const socket of sockets) run(socket)
  }

  #disconnect(gameId: number, seat: number, reason: Extract<ServerMessage, { type: 'closed' }>['reason']) {
    for (const socket of this.#sockets.get(gameId)?.get(seat) ?? []) {
      sendOff(socket, reason)
      this.detach(gameId, seat, socket)
    }
  }

  #disconnectAll(gameId: number, reason: 'aborted' | 'deleted') {
    for (const seat of [...(this.#sockets.get(gameId)?.keys() ?? [])]) this.#disconnect(gameId, seat, reason)
    this.#dismiss(gameId, reason)
    this.#clocks.delete(gameId)
  }

  #dismiss(gameId: number, reason: 'aborted' | 'deleted' | 'code_renewed') {
    for (const socket of this.#watchers.get(gameId) ?? []) {
      sendOff(socket, reason)
      this.unwatch(gameId, socket)
    }
  }

  // Hilfen

  #game(id: number): GameRow {
    const row = this.#db.prepare('SELECT * FROM games WHERE id = ?').get(id) as unknown as GameRow | undefined
    if (!row) throw new ApiError(404, 'not_found')
    return row
  }

  /** Falscher Code, volle, beendete und laufende Partien ohne freien Platz sind von außen nicht zu unterscheiden. */
  #byCode(code: string): GameRow {
    const row = this.#db.prepare('SELECT * FROM games WHERE code = ?').get(code) as unknown as GameRow | undefined
    const open = row && (row.status === 'lobby'
      ? this.#seats(row.id).length < row.max_seats
      : row.status === 'running' && this.#seatInfos(row).some((s) => s.released))
    if (!open) throw new ApiError(404, 'code_invalid')
    return row
  }

  #seats(id: number): SeatRow[] {
    return this.#db.prepare('SELECT * FROM seats WHERE game_id = ? ORDER BY seat').all(id) as unknown as SeatRow[]
  }

  #seatInfos(row: GameRow, state = parseState(row)): SeatInfo[] {
    const connected = this.#sockets.get(row.id)
    return this.#seats(row.id).map(({ seat, name, color, ready, token_hash }) => {
      const removed = state?.players.find((p) => p.seat === seat)?.out ?? false
      return {
        seat, name, color, ready: ready === 1, connected: connected?.has(seat) ?? false,
        released: token_hash === null && !removed, removed,
      }
    })
  }

  #activeSeat(row: GameRow, seat: number) {
    if (!this.#seatInfos(row).some((s) => s.seat === seat && !s.removed)) throw new ApiError(404, 'not_found')
  }

  #leave(id: number, seat: number, reason: 'left' | 'removed') {
    const { changes } = this.#db.prepare('DELETE FROM seats WHERE game_id = ? AND seat = ?').run(id, seat)
    if (changes === 0) throw new ApiError(404, 'not_found')
    this.#touch(id)
    this.#disconnect(id, seat, reason)
    this.#broadcast(id)
  }

  #touch(id: number) {
    this.#db.prepare('UPDATE games SET updated_at = ? WHERE id = ?').run(this.#now(), id)
  }

  #summary(row: GameRow): GameSummary {
    const state = parseState(row)
    return {
      id: row.id,
      title: row.title,
      status: row.status,
      code: row.code,
      maxSeats: row.max_seats,
      turnMinutes: row.turn_minutes,
      variants: JSON.parse(row.variants),
      createdAt: row.created_at,
      updatedAt: row.updated_at,
      seats: this.#seatInfos(row, state),
      waitingFor: row.status === 'running' ? (state?.phase.seat ?? null) : null,
      winner: state?.phase.type === 'over' ? state.phase.winner : null,
    }
  }

  #deadline(row: GameRow, state: State | null): number | null {
    if (row.status !== 'running' || row.turn_minutes === null || !state || !this.#sockets.has(row.id)) return null
    const key = clockKey(state)
    let clock = this.#clocks.get(row.id)
    if (clock?.key !== key) this.#clocks.set(row.id, (clock = { key, since: this.#now() }))
    return clock.since + row.turn_minutes * 60_000
  }

  #withNewCode<T>(run: (code: string) => T): T {
    for (;;) {
      const code = newCode()
      if (!this.#db.prepare('SELECT 1 FROM games WHERE code = ?').get(code)) return run(code)
    }
  }
}

/** Partien aus der Zeit vor den erzeugten Plänen haben keinen Plan im Zustand, sie spielen auf dem festen weiter. */
const parseState = (row: GameRow): State | null => {
  if (row.state === null) return null
  const state = JSON.parse(row.state) as State
  state.world ??= fixedWorld
  return state
}

/** Ändert sich, sobald jemand anderes entscheiden muss oder ein neuer Zug beginnt. Bloßes Hin und Her im Hafen verlängert nichts. */
const clockKey = (state: State) => `${state.turnNo}:${state.phase.seat}`

/** Nennt den Grund und trennt. */
export function sendOff(socket: WebSocket, reason: Extract<ServerMessage, { type: 'closed' }>['reason']) {
  send(socket, { type: 'closed', reason })
  socket.close(4001, reason)
}

export function send(socket: WebSocket, message: ServerMessage) {
  // Zwei Nachkommastellen reichen für jede Lage auf dem Plan und halbieren seine Größe.
  if (socket.readyState === socket.OPEN) socket.send(JSON.stringify(message, (_key, value) => (typeof value === 'number' ? Math.round(value * 100) / 100 : value)))
}
