import { cardById } from './cards.ts'
import type { GameEvent, Goods, Hoard, Phase, State } from './types.ts'

export interface PlayerView extends Hoard {
  seat: number
  node: string
  vault: number
  cards: number
  skip: number
  dead: boolean
  out: boolean
}

/** Was ein Platz sehen darf. Fremde Handkarten, Stapel und Ablagen fehlen, nur ihre Anzahl ist enthalten. */
export interface View {
  turn: number
  turnNo: number
  round: number
  phase: Phase
  players: PlayerView[]
  /** Eigene Handkarten, `null` ohne eigenen Platz */
  hand: number[] | null
  figures: State['figures']
  supply: Goods
  treasures: Record<string, Hoard>
  decks: { green: number; yellow: number }
  variants: State['variants']
}

/**
 * Baut die Ansicht Feld für Feld auf, statt Geheimes zu entfernen: Kommt im Zustand etwas hinzu,
 * bleibt es unsichtbar, bis es hier bewusst aufgenommen wird. `seat = null` liefert nur Öffentliches.
 */
export function viewFor(state: State, seat: number | null): View {
  return {
    turn: state.turn,
    turnNo: state.turnNo,
    round: state.round,
    phase: state.phase,
    players: state.players.map((p) => ({
      seat: p.seat, node: p.node, money: p.money, vault: p.vault, goods: p.goods, trophies: p.trophies,
      cards: p.hand.length, skip: p.skip, dead: p.dead, out: p.out,
    })),
    hand: state.players.find((p) => p.seat === seat)?.hand ?? null,
    figures: state.figures,
    supply: state.supply,
    treasures: state.treasures,
    decks: { green: state.decks.green.length, yellow: state.decks.yellow.length },
    variants: state.variants,
  }
}

/** Ereignis fürs Logbuch: statt der Karte nur ihr Typ, denn gezogene Karten sind später nicht nachschlagbar (R13). */
export type LogEvent = Omit<GameEvent, 'card' | 'cards'> & { type: GameEvent['type']; card?: string; cards?: number }

export function forLog(event: GameEvent): LogEvent {
  return {
    ...event,
    ...('card' in event && { card: cardById(event.card).type }),
    ...('cards' in event && { cards: event.cards.length }),
    ...(event.type === 'moveCard' && { card: undefined }),
  } as LogEvent
}
