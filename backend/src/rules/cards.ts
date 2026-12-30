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
  | { do: 'wish'; goods: Bundle; cards: number }
  | { do: 'dive'; good: Good }
  | { do: 'carpet' }
  | { do: 'magnet' }
  | { do: 'caliph' }
  | { do: 'monkeys'; roll: number; pair: number }
  | { do: 'feast'; goods: Bundle }
  | { do: 'sesame'; roll: number; pair: number }
  | { do: 'raid' }

export interface CardType {
  type: string
  effect: Effect
  /** Fragezeichen: Karte darf abgelehnt werden */
  optional?: true
  green?: number
  yellow?: number
  /** So viele dieser Karten kommen nicht mehr in neue Stapel. Laufende Partien behalten sie. */
  retired?: { green?: number; yellow?: number }
  /** Später ergänzt, mit eigenen Kennungen ab 90. Bei grünen Karten steht hier der Wert jeder einzelnen. */
  added?: { green?: number[]; yellow?: number }
}

const PEARLS_DIAMONDS: Good[] = ['pearl', 'diamond']
const AMBER_IVORY: Good[] = ['ambergris', 'ivory']

/**
 * Typ 1 bis 21 stammen aus der Anleitung, ihre Stückzahlen sind [ASSUMED]. Die Funde (Typ 1) sind größer als im Original
 * und ab Typ 22 beginnen eigene Karten, siehe „Eigene Karten und Balance“ in docs/02-spielregeln.md.
 */
export const cardTypes: CardType[] = [
  { type: '1a', green: 4, effect: { do: 'gain', goods: { diamond: 2 } } },
  { type: '1b', green: 4, effect: { do: 'gain', goods: { ivory: 5 } } },
  { type: '1c', green: 3, effect: { do: 'gain', goods: { ambergris: 3 } } },
  { type: '1d', green: 4, effect: { do: 'gain', goods: { pearl: 10 } } },
  { type: '1e', green: 3, effect: { do: 'gain', money: 50_000 } },
  { type: '2', green: 2, effect: { do: 'loseCards', roll: 2, pair: 1 } },
  { type: '3', green: 2, retired: { green: 1 }, effect: { do: 'loseDoves' } },
  { type: '4', green: 2, yellow: 2, retired: { green: 1, yellow: 1 }, effect: { do: 'skip' } },
  { type: '5', green: 4, yellow: 1, retired: { green: 1 }, effect: { do: 'again' } },
  { type: '6', yellow: 2, effect: { do: 'convert', from: 'pearl', to: 'diamond' } },
  { type: '7', yellow: 2, retired: { yellow: 1 }, effect: { do: 'convert', from: 'diamond', to: 'pearl' } },
  { type: '8', green: 2, retired: { green: 1 }, effect: { do: 'follow', direction: 'ahead' } },
  { type: '9', green: 2, retired: { green: 1 }, effect: { do: 'follow', direction: 'behind' } },
  { type: '10', green: 2, effect: { do: 'travel', to: 'thieves-cave' } },
  { type: '11', green: 2, effect: { do: 'travel', to: 'pirates-cave' } },
  { type: '12', green: 2, retired: { green: 1 }, effect: { do: 'travel', to: 'nhill', money: 20_000 } },
  { type: '13', green: 2, retired: { green: 1 }, effect: { do: 'travel', to: 'souan', money: 30_000 } },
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
  { type: '21a', green: 2, retired: { green: 1 }, optional: true, effect: { do: 'peril', goods: { ivory: 18 }, roll: 5, pair: 5 } },
  { type: '21b', green: 2, retired: { green: 1 }, optional: true, effect: { do: 'peril', goods: { ambergris: 9 }, roll: 5, pair: 5 } },
  { type: '21c', green: 2, retired: { green: 1 }, optional: true, effect: { do: 'peril', goods: { ambergris: 6 }, roll: 4, pair: 4 } },
  { type: '21d', green: 2, retired: { green: 1 }, optional: true, effect: { do: 'peril', goods: { diamond: 5 }, roll: 4, pair: 4 } },
  { type: '21e', green: 2, retired: { green: 1 }, optional: true, effect: { do: 'peril', goods: { diamond: 7 }, roll: 5, pair: 5 } },
  { type: '21f', green: 2, retired: { green: 1 }, optional: true, effect: { do: 'peril', goods: { pearl: 12 }, roll: 3, pair: 2 } },
  { type: '21g', green: 2, retired: { green: 1 }, optional: true, effect: { do: 'peril', goods: { pearl: 7, diamond: 1 }, roll: 3, pair: 3 } },
  { type: '21h', green: 2, retired: { green: 1 }, optional: true, effect: { do: 'peril', goods: { ivory: 12 }, roll: 4, pair: 4 } },
  { type: '22', added: { green: [1, 3, 5] }, effect: { do: 'wish', goods: { diamond: 3 }, cards: 3 } },
  { type: '23', added: { green: [1, 2, 4] }, effect: { do: 'dive', good: 'pearl' } },
  { type: '24', added: { green: [2, 6] }, effect: { do: 'carpet' } },
  { type: '25', added: { green: [4, 5] }, effect: { do: 'magnet' } },
  { type: '26', added: { green: [1, 3] }, effect: { do: 'caliph' } },
  { type: '27', added: { green: [1, 2, 4] }, effect: { do: 'monkeys', roll: 4, pair: 3 } },
  { type: '28', added: { yellow: 5 }, effect: { do: 'gain', goods: { pearl: 3, diamond: 1, ivory: 2, ambergris: 1 } } },
  { type: '29', added: { yellow: 3 }, effect: { do: 'feast', goods: { pearl: 3, ivory: 1 } } },
  { type: '30', added: { yellow: 3 }, optional: true, effect: { do: 'sesame', roll: 4, pair: 3 } },
  { type: '31', added: { yellow: 3 }, effect: { do: 'raid' } },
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
 * Alle Karten mit festen Kennungen: grün 0 bis 59, gelb 60 bis 89, danach die ergänzten grünen und gelben.
 * Gespeicherte Partien kennen nur die Kennung, deshalb darf sich ihre Bedeutung nie ändern.
 *
 * Werte und Tauben sind [ASSUMED]: im Stapel jeder Wert zehnmal und 15 Tauben, nie auf Karten mit Fragezeichen.
 * Der Versatz verteilt die Tauben auf alle Werte, die ergänzten Karten ersetzen Werte und Tauben der ausgemusterten.
 */
export const cards: Card[] = []
const out = new Set<number>()
for (const { type, green = 0, optional, retired } of cardTypes) {
  for (let n = 0; n < green; n++) {
    const id = cards.length
    if (n >= green - (retired?.green ?? 0)) out.add(id)
    cards.push({ id, color: 'green', type, value: ((id + Math.floor(id / 6)) % 6) + 1, dove: !optional && id % 3 === 0 })
  }
}
for (const { type, yellow = 0, retired } of cardTypes) {
  for (let n = 0; n < yellow; n++) {
    if (n >= yellow - (retired?.yellow ?? 0)) out.add(cards.length)
    cards.push({ id: cards.length, color: 'yellow', type, value: 0, dove: false })
  }
}
for (const { type, added } of cardTypes) {
  for (const value of added?.green ?? []) cards.push({ id: cards.length, color: 'green', type, value, dove: cards.length % 5 === 0 })
}
for (const { type, added } of cardTypes) {
  for (let n = 0; n < (added?.yellow ?? 0); n++) cards.push({ id: cards.length, color: 'yellow', type, value: 0, dove: false })
}

/** Karten, aus denen neue Partien ihre Stapel bilden */
export const deck: Card[] = cards.filter((c) => !out.has(c.id))

const byType = new Map(cardTypes.map((t) => [t.type, t]))

export function cardById(id: number): Card {
  const card = cards[id]
  if (!card) throw new RangeError(`unknown card ${id}`)
  return card
}

export function typeOf(id: number): CardType {
  return byType.get(cardById(id).type)!
}
