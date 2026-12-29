import type { Good, Goods } from './types.ts'

type Bundle = Partial<Goods>

/** Was eine Karte bewirkt. Die Nummern entsprechen dem Kartenkatalog in docs/02-spielregeln.md. */
export type Effect =
  | { do: 'gain'; goods?: Bundle; money?: number }
  | { do: 'loseCards'; roll: number; pair: number }
  | { do: 'loseDoves' }
  | { do: 'skip' }
  | { do: 'again' }
  | { do: 'convert'; from: Good; to: Good }
  | { do: 'follow'; direction: 'ahead' | 'behind' }
  | { do: 'travel'; to: string; money?: number; cost?: number }
  | { do: 'robbed'; goods: Good[]; roll: number; pair: number }
  | { do: 'drop'; goods: Good[] }
  | { do: 'stolen'; goods: Good[]; money?: true }
  | { do: 'gamble'; goods: Good[] }
  | { do: 'merchant'; prices: Bundle }
  | { do: 'peril'; goods: Bundle; roll: number; pair: number }

export interface CardType {
  type: string
  effect: Effect
  /** Fragezeichen: Karte darf abgelehnt werden */
  optional?: true
  green?: number
  yellow?: number
}

const PEARLS_DIAMONDS: Good[] = ['pearl', 'diamond']
const AMBER_IVORY: Good[] = ['ambergris', 'ivory']

/** Typen und Werte stammen aus der Anleitung, die Stückzahlen sind [ASSUMED]. */
export const cardTypes: CardType[] = [
  { type: '1a', green: 4, effect: { do: 'gain', goods: { diamond: 1 } } },
  { type: '1b', green: 4, effect: { do: 'gain', goods: { ivory: 2 } } },
  { type: '1c', green: 3, effect: { do: 'gain', goods: { ambergris: 1 } } },
  { type: '1d', green: 4, effect: { do: 'gain', goods: { pearl: 5 } } },
  { type: '1e', green: 3, effect: { do: 'gain', money: 30_000 } },
  { type: '2', green: 2, effect: { do: 'loseCards', roll: 2, pair: 1 } },
  { type: '3', green: 2, effect: { do: 'loseDoves' } },
  { type: '4', green: 2, yellow: 2, effect: { do: 'skip' } },
  { type: '5', green: 4, yellow: 1, effect: { do: 'again' } },
  { type: '6', yellow: 2, effect: { do: 'convert', from: 'pearl', to: 'diamond' } },
  { type: '7', yellow: 2, effect: { do: 'convert', from: 'diamond', to: 'pearl' } },
  { type: '8', green: 2, effect: { do: 'follow', direction: 'ahead' } },
  { type: '9', green: 2, effect: { do: 'follow', direction: 'behind' } },
  { type: '10', green: 2, effect: { do: 'travel', to: 'thieves-cave' } },
  { type: '11', green: 2, effect: { do: 'travel', to: 'pirates-cave' } },
  { type: '12', green: 2, effect: { do: 'travel', to: 'nhill', money: 20_000 } },
  { type: '13', green: 2, effect: { do: 'travel', to: 'souan', money: 30_000 } },
  { type: '14a', green: 2, effect: { do: 'robbed', goods: PEARLS_DIAMONDS, roll: 3, pair: 3 } },
  { type: '14b', green: 2, effect: { do: 'robbed', goods: AMBER_IVORY, roll: 3, pair: 3 } },
  { type: '15a', yellow: 1, effect: { do: 'drop', goods: ['ivory'] } },
  { type: '15b', yellow: 1, effect: { do: 'drop', goods: PEARLS_DIAMONDS } },
  { type: '15c', yellow: 1, effect: { do: 'drop', goods: AMBER_IVORY } },
  { type: '15d', yellow: 1, effect: { do: 'drop', goods: ['pearl'] } },
  { type: '15e', yellow: 1, effect: { do: 'drop', goods: ['ambergris'] } },
  { type: '15f', yellow: 1, effect: { do: 'drop', goods: ['diamond'] } },
  { type: '16a', yellow: 1, effect: { do: 'stolen', goods: AMBER_IVORY } },
  { type: '16b', yellow: 1, effect: { do: 'stolen', goods: ['diamond'] } },
  { type: '16c', yellow: 1, effect: { do: 'stolen', goods: [], money: true } },
  { type: '16d', yellow: 1, effect: { do: 'stolen', goods: ['ivory'] } },
  { type: '16e', yellow: 1, effect: { do: 'stolen', goods: ['pearl'] } },
  { type: '16f', yellow: 1, effect: { do: 'stolen', goods: ['ambergris'] } },
  { type: '17', yellow: 1, optional: true, effect: { do: 'travel', to: 'pirates-cave', cost: 40_000 } },
  { type: '18', yellow: 1, optional: true, effect: { do: 'travel', to: 'thieves-cave', cost: 50_000 } },
  { type: '19a', yellow: 2, optional: true, effect: { do: 'gamble', goods: PEARLS_DIAMONDS } },
  { type: '19b', yellow: 2, optional: true, effect: { do: 'gamble', goods: AMBER_IVORY } },
  { type: '20a', yellow: 1, optional: true, effect: { do: 'merchant', prices: { pearl: 4_000, diamond: 20_000, ambergris: 16_000, ivory: 8_000 } } },
  { type: '20b', yellow: 1, optional: true, effect: { do: 'merchant', prices: { pearl: 8_000 } } },
  { type: '20c', yellow: 1, optional: true, effect: { do: 'merchant', prices: { diamond: 40_000 } } },
  { type: '20d', yellow: 1, optional: true, effect: { do: 'merchant', prices: { ivory: 16_000 } } },
  { type: '20e', yellow: 1, optional: true, effect: { do: 'merchant', prices: { ambergris: 32_000 } } },
  { type: '21a', green: 2, optional: true, effect: { do: 'peril', goods: { ivory: 18 }, roll: 5, pair: 5 } },
  { type: '21b', green: 2, optional: true, effect: { do: 'peril', goods: { ambergris: 9 }, roll: 5, pair: 5 } },
  { type: '21c', green: 2, optional: true, effect: { do: 'peril', goods: { ambergris: 6 }, roll: 4, pair: 4 } },
  { type: '21d', green: 2, optional: true, effect: { do: 'peril', goods: { diamond: 5 }, roll: 4, pair: 4 } },
  { type: '21e', green: 2, optional: true, effect: { do: 'peril', goods: { diamond: 7 }, roll: 5, pair: 5 } },
  { type: '21f', green: 2, optional: true, effect: { do: 'peril', goods: { pearl: 12 }, roll: 3, pair: 2 } },
  { type: '21g', green: 2, optional: true, effect: { do: 'peril', goods: { pearl: 7, diamond: 1 }, roll: 3, pair: 3 } },
  { type: '21h', green: 2, optional: true, effect: { do: 'peril', goods: { ivory: 12 }, roll: 4, pair: 4 } },
]

export interface Card {
  id: number
  color: 'green' | 'yellow'
  type: string
  /** 1 bis 6 bei grünen Karten, 0 bei gelben */
  value: number
  dove: boolean
}

/**
 * Baut beide Stapel mit festen Kennungen auf: grün 0 bis 59, gelb ab 60.
 *
 * Werte und Tauben sind [ASSUMED]: jeder Wert zehnmal, Tauben auf jeder dritten der
 * 44 grünen Karten ohne Fragezeichen. Der Versatz sorgt dafür, dass Tauben auf allen Werten liegen.
 */
export const cards: Card[] = []
for (const { type, green = 0, optional } of cardTypes) {
  for (let n = 0; n < green; n++) {
    const id = cards.length
    cards.push({ id, color: 'green', type, value: ((id + Math.floor(id / 6)) % 6) + 1, dove: !optional && id % 3 === 0 })
  }
}
for (const { type, yellow = 0 } of cardTypes) {
  for (let n = 0; n < yellow; n++) cards.push({ id: cards.length, color: 'yellow', type, value: 0, dove: false })
}

const byType = new Map(cardTypes.map((t) => [t.type, t]))

export function cardById(id: number): Card {
  const card = cards[id]
  if (!card) throw new RangeError(`unknown card ${id}`)
  return card
}

export function typeOf(id: number): CardType {
  return byType.get(cardById(id).type)!
}
