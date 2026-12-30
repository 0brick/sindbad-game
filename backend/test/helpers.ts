import assert from 'node:assert/strict'
import {
  apply, cards, createGame, deck, figures, GOODS, IllegalAction, SUPPLY, type Action, type GameEvent, type Goods, type Player,
  type Random, type State, type Variants,
} from '../src/rules/index.ts'

export const goods = (some: Partial<Goods> = {}): Goods => ({ pearl: 0, diamond: 0, ivory: 0, ambergris: 0, ...some })

/** Würfelt genau die angegebenen Augen und scheitert, wenn öfter gewürfelt wird. */
export const dice = (...rolls: number[]): Random => () => {
  const roll = rolls.shift()
  assert.ok(roll, 'unerwarteter Wurf')
  return roll - 1
}

/** Reproduzierbare Zufallszahlen (mulberry32) */
export function seeded(seed: number): Random {
  return (n) => {
    seed = (seed + 0x6d2b79f5) | 0
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed)
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t
    return Math.floor((((t ^ (t >>> 14)) >>> 0) / 2 ** 32) * n)
  }
}

/** Stapel, aus dem eine Karte dieses Typs gezogen wird. Gibt es beide Farben, zählt grün. */
export const pileOf = (type: string) => (deck.some((c) => c.type === type && c.color === 'green') ? 'green' : 'yellow')

/** Bequemer Umgang mit einer Partie, in der Platz 0 am Zug ist. Die Startladung liegt im Vorrat, damit jeder Test nur seine eigenen Waren sieht. */
export class Match {
  state: State
  events: GameEvent[] = []

  constructor(seats = 2, variants: Partial<Variants> = {}) {
    const all = Array.from({ length: seats }, (_, i) => i)
    this.state = createGame(all, { mutualChallenge: false, strictAdventures: false, ...variants }, () => 0).state
    for (const p of this.state.players) {
      for (const g of GOODS) this.state.supply[g] += p.goods[g]
      p.goods = goods()
    }
  }

  p(seat: number): Player { return this.state.players[seat]! }

  /** Setzt Eigenschaften eines Spielers. Waren kommen aus dem Vorrat, Karten aus dem Stapel. */
  set(seat: number, props: Partial<Omit<Player, 'goods'>> & { goods?: Partial<Goods> }) {
    const { goods: some, hand, ...rest } = props
    Object.assign(this.p(seat), rest)
    for (const g of GOODS) {
      const n = some?.[g] ?? 0
      this.p(seat).goods[g] += n
      this.state.supply[g] -= n
    }
    if (hand) {
      this.p(seat).hand.push(...hand)
      this.state.decks.green = this.state.decks.green.filter((id) => !hand.includes(id))
    }
    return this
  }

  /** Legt eine Karte dieses Typs oben auf den passenden Stapel. */
  top(type: string, color: 'green' | 'yellow' = pileOf(type)) {
    const pile = this.state.decks[color]
    const id = pile.find((c) => cards[c]!.type === type)
    assert.ok(id !== undefined, `Karte ${type} fehlt`)
    this.state.decks[color] = [...pile.filter((c) => c !== id), id]
    return id
  }

  do(seat: number, action: Action, random: Random = dice()) {
    const result = apply(this.state, seat, action, random)
    this.state = result.state
    this.events = result.events
    return this
  }

  illegal(seat: number, action: Action) {
    const before = structuredClone(this.state)
    assert.throws(() => apply(this.state, seat, action, () => 0), IllegalAction)
    assert.deepEqual(this.state, before)
  }

  has(type: GameEvent['type']) { return this.events.some((e) => e.type === type) }
}

/** Grüne Karten mit genau diesen Werten, jede nur einmal. Auf Wunsch mit oder ohne Taube. */
export function hand(values: number[], dove?: boolean): number[] {
  const used = new Set<number>()
  return values.map((value) => {
    const card = deck.find((c) => c.color === 'green' && c.value === value && !used.has(c.id) && (dove === undefined || c.dove === dove))
    assert.ok(card, `keine Karte mit Wert ${value}`)
    used.add(card.id)
    return card.id
  })
}

/** Waren, Karten und Trophäen dürfen nie verschwinden oder sich verdoppeln. */
export function assertConserved(state: State) {
  const { phase } = state
  const present = state.players.filter((p) => !p.out)
  const piles = [...state.players, ...Object.values(state.treasures)]
  for (const g of GOODS) {
    assert.equal(state.supply[g] + piles.reduce((n, h) => n + h.goods[g], 0), SUPPLY, `${g} nicht erhalten`)
    assert.ok(state.supply[g] >= 0 && piles.every((h) => h.goods[g] >= 0), `${g} negativ`)
  }
  assert.ok(piles.every((h) => Number.isSafeInteger(h.money) && h.money >= 0), 'Geld ungültig')
  const trophies = [...Object.keys(state.figures), ...piles.flatMap((h) => h.trophies)]
  assert.equal(new Set(trophies).size, trophies.length, 'Trophäe doppelt')
  assert.ok(trophies.length <= Object.keys(figures).length)
  const all = [
    ...present.flatMap((p) => p.hand), ...state.decks.green, ...state.decks.yellow, ...state.discards.green, ...state.discards.yellow,
    ...('card' in phase ? [phase.card] : []),
    ...(phase.type === 'duel' ? [...phase.attackerCards, ...phase.defenderCards] : []),
  ]
  assert.deepEqual(all.sort((a, b) => a - b), deck.map((c) => c.id), 'Karten nicht erhalten')
}
