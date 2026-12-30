import type { Action } from './actions.ts'
import {
  basraPrices, buyPrices, fixedWorld, GOAL, START_GOODS, START_MONEY, storyGoods, SUPPLY, TROPHY_VALUE, type Figure, type World,
} from './board.ts'
import { cardById, deck, typeOf } from './cards.ts'
import { comboChoices, comboOf, compareCombos, type Combo, type ComboChoice } from './combos.ts'
import {
  GOODS, noGoods, type GameEvent, type Good, type Goods, type Hoard, type Offer, type Phase, type Player, type Prize,
  type Random, type State, type Variants,
} from './types.ts'

/** Die Aktion ist gerade nicht erlaubt. Der Zustand bleibt unverändert. */
export class IllegalAction extends Error {}

/** So oft darf man je Hafenbesuch einen Tausch vorschlagen, damit niemand die Partie mit Angeboten aufhält */
export const MAX_TRADE_OFFERS = 3

export interface Result {
  state: State
  events: GameEvent[]
}

type PhaseOf<T extends Phase['type']> = Extract<Phase, { type: T }>

export function createGame(seats: number[], variants: Variants, random: Random, world: World = fixedWorld): Result {
  const supply = Object.fromEntries(GOODS.map((g) => [g, SUPPLY - START_GOODS[g] * seats.length])) as Goods
  supply.pearl -= 14
  supply.ivory -= 7
  const start = seats[random(seats.length)]!
  const state: State = {
    variants,
    world,
    players: seats.map((seat, i) => ({
      seat, node: 'basra', money: START_MONEY, vault: 0, goods: { ...START_GOODS }, trophies: [], hand: [],
      skip: 0, dead: false, out: false, arrival: i,
    })),
    turn: start,
    turnNo: 1,
    round: 1,
    arrivals: seats.length,
    figures: { ...world.figures },
    supply,
    treasures: {
      'thieves-cave': { money: 0, goods: { ...noGoods(), pearl: 14 }, trophies: [] },
      'pirates-cave': { money: 0, goods: { ...noGoods(), ivory: 7 }, trophies: [] },
    },
    decks: {
      green: shuffle(deck.filter((c) => c.color === 'green').map((c) => c.id), random),
      yellow: shuffle(deck.filter((c) => c.color === 'yellow').map((c) => c.id), random),
    },
    discards: { green: [], yellow: [] },
    phase: { type: 'turn', seat: start },
  }
  return { state, events: [{ type: 'started', seat: start }] }
}

/** Führt eine Aktion aus und liefert einen neuen Zustand. Wirft `IllegalAction`, wenn sie nicht erlaubt ist. */
export function apply(state: State, seat: number, action: Action, random: Random): Result {
  const table = new Table(structuredClone(state), random)
  table.act(seat, action)
  return { state: table.s, events: table.events }
}

/** Nimmt einen Spieler endgültig aus der Partie. Sein mitgeführter Besitz bleibt als verlorener Schatz liegen. */
export function removePlayer(state: State, seat: number, random: Random): Result {
  const table = new Table(structuredClone(state), random)
  table.remove(seat)
  return { state: table.s, events: table.events }
}

export function shuffle(ids: number[], random: Random): number[] {
  for (let i = ids.length - 1; i > 0; i--) {
    const j = random(i + 1)
    ;[ids[i], ids[j]] = [ids[j]!, ids[i]!]
  }
  return ids
}

export const ownsSomething = (h: Hoard) => h.money > 0 || h.trophies.length > 0 || GOODS.some((g) => h.goods[g] > 0)

/** Ganze Posten, die der Gegner im Zweikampf fordern kann */
export const prizesOf = (h: Hoard): Prize[] => [
  ...(h.money > 0 ? (['money'] as const) : []),
  ...GOODS.filter((g) => h.goods[g] > 0),
  ...h.trophies,
]

const goodsValue = (g: Goods) => GOODS.reduce((n, k) => n + g[k] * basraPrices[k], 0)

/** So viel ist ein Spieler wert, stünde er mit allem in Basra */
const worth = (p: Player) => p.money + p.vault + goodsValue(p.goods) + p.trophies.length * TROPHY_VALUE

/** Die Hälfte der wertvollsten Ware, aufgerundet. `null` bei leerem Laderaum */
export function bestHalf(h: Hoard): Goods | null {
  const best = GOODS.filter((g) => h.goods[g] > 0).sort((a, b) => h.goods[b] * basraPrices[b] - h.goods[a] * basraPrices[a])[0]
  return best ? { ...noGoods(), [best]: Math.ceil(h.goods[best] / 2) } : null
}

/**
 * Was eine Verlustkarte mitnimmt: die abgebildeten Waren. Fehlen sie, die Hälfte der wertvollsten anderen Ware,
 * bei leerem Laderaum ein Viertel des Geldes an Bord. So geht keine Verlustkarte ins Leere, solange jemand etwas besitzt.
 */
export function preyOf(h: Hoard, kinds: Good[], money = false): { money: number; goods: Goods } | null {
  const goods = noGoods()
  for (const g of kinds) goods[g] = h.goods[g]
  if (!isNone(goods) || (money && h.money > 0)) return { money: money ? h.money : 0, goods }
  const half = bestHalf(h)
  if (half) return { money: 0, goods: half }
  const coins = Math.floor(h.money / 4)
  return coins > 0 ? { money: coins, goods } : null
}

/** Kleinste Kombination, die die Gefahr einer Karte abwendet */
export function neededCombo(card: number): Combo {
  const { effect } = typeOf(card)
  if (effect.do === 'stolen') return { kind: 'triple', value: 1 }
  if ('roll' in effect) return { kind: 'pair', value: effect.pair }
  throw new RangeError(`card ${card} has no risk`)
}

export const riskChoices = (hand: number[], card: number): ComboChoice[] =>
  comboChoices(hand).filter((c) => compareCombos(c.combo, neededCombo(card)) >= 0)

export type FightResult = 'defeated' | 'escaped' | 'loseGoods' | 'loseSome'

/** Folge einer Kombination im Kampf, `null` wenn sie nicht erlaubt ist (S. 9–10, Auslegung R4) */
export function fightResult(figure: Figure, combo: Combo): FightResult | null {
  if (combo.kind === 'single') return null
  if (combo.kind === 'straight' || combo.kind === 'four' || (combo.kind === 'triple' && combo.value === 6)) return 'defeated'
  if (!figure.startsWith('pirates')) return 'escaped'
  if (combo.value === 1) return null
  return combo.value === 2 ? 'loseGoods' : combo.value === 3 ? 'loseSome' : 'escaped'
}

export const fightChoices = (hand: number[], figure: Figure): (ComboChoice & { result: FightResult })[] =>
  comboChoices(hand).flatMap((c) => {
    const result = fightResult(figure, c.combo)
    return result ? [{ ...c, result }] : []
  })

/** Karten, mit denen sich die eigene Auslage so ergänzen lässt, dass sie die gegnerische überbietet */
export function raiseChoices(hand: number[], own: number[], other: number[]): ComboChoice[] {
  const against = comboOf(other.map((id) => cardById(id).value))
  return comboChoices(hand, own).filter((c) => !against || compareCombos(c.combo, against) > 0)
}

/** Kann sich der Spieler die Karte leisten? Sonst wird sie ohne Rückfrage abgelehnt. */
function canAccept(p: Player, card: number): boolean {
  const { effect } = typeOf(card)
  if (effect.do === 'travel') return p.money >= (effect.cost ?? 0)
  if (effect.do === 'gamble') return effect.goods.some((g) => p.goods[g] > 0)
  if (effect.do === 'merchant') return GOODS.some((g) => effect.prices[g] && p.goods[g] > 0)
  return true
}

/** Schritte von `from` nach `to` in Pfeilrichtung, ohne Basra zu durchqueren */
function distance(board: World['nodes'], from: string, to: string): number {
  const seen = new Set([from])
  let front = [from]
  for (let steps = 1; front.length > 0; steps++) {
    const following: string[] = []
    for (const id of front) {
      if (id === 'basra' && id !== from) continue
      for (const next of board[id]!.next) {
        if (next === to) return steps
        if (!seen.has(next)) following.push(next)
        seen.add(next)
      }
    }
    front = following
  }
  return Infinity
}

function check(condition: unknown): asserts condition {
  if (!condition) throw new IllegalAction()
}

/** Arbeitskopie einer Partie, auf der genau eine Aktion ausgeführt wird. */
class Table {
  s: State
  events: GameEvent[] = []
  #random: Random

  constructor(state: State, random: Random) {
    this.s = state
    this.#random = random
  }

  act(seat: number, action: Action) {
    const { phase } = this.s
    check(phase.seat === seat)
    const p = this.#player(seat)
    switch (phase.type) {
      case 'turn': return this.#turn(p, action)
      case 'route':
        check(action.type === 'chooseRoute' && phase.options.includes(action.node))
        return this.#sail(p, phase.steps, action.node)
      case 'offer': return this.#answerCard(p, phase.card, action)
      case 'risk': return this.#risk(p, phase.card, action)
      case 'wish': return this.#wish(p, phase.card, action)
      case 'dive': return this.#dive(p, phase, action)
      case 'stake': return this.#gamble(p, phase.card, action)
      case 'merchant': return this.#merchant(p, phase.card, action)
      case 'target':
        check(action.type === 'chooseTarget' && phase.options.includes(action.node))
        return this.#jump(p, action.node)
      case 'fight': return this.#fight(p, phase.figure, action)
      case 'challenge': return this.#challenge(p, phase, action)
      case 'counter': return this.#counter(p, phase, action)
      case 'prize': return this.#choosePrize(p, phase, action)
      case 'duel': return this.#duel(p, phase, action)
      case 'port': return this.#port(p, phase, action)
      case 'trade': return this.#answerTrade(p, phase, action)
    }
  }

  remove(seat: number) {
    const { s } = this
    const { phase } = s
    const p = this.#player(seat)
    check(phase.type !== 'over' && !p.out)
    p.out = true
    p.vault = 0
    this.events.push({ type: 'removed', seat })
    this.#lose(p, p.node, { money: p.money, goods: p.goods, trophies: p.trophies })
    this.#discard(p.hand.splice(0))

    const left = s.players.filter((q) => !q.out)
    const inDuel = (phase.type === 'prize' || phase.type === 'duel') && (phase.attacker === seat || phase.defender === seat)
    if (phase.type === 'duel' && inDuel) {
      // Der Verbliebene bekommt seine Karten zurück, der Kampf gilt als nicht geführt.
      const other = this.#player(phase.attacker === seat ? phase.defender : phase.attacker)
      const [mine, theirs] = phase.attacker === seat
        ? [phase.attackerCards, phase.defenderCards]
        : [phase.defenderCards, phase.attackerCards]
      this.#discard(mine)
      other.hand.push(...theirs)
    }
    if ('card' in phase && (s.turn === seat || left.length === 1)) this.#discard([phase.card])
    if (left.length === 1) return this.#finish(null)
    if (s.turn === seat || inDuel) return this.#endTurn()
    if (phase.type === 'trade' && phase.seat === seat) {
      const { city, told, offers, from } = phase
      s.phase = { type: 'port', seat: from, city, told, offers }
    } else if (phase.type === 'challenge' && phase.targets.includes(seat)) {
      phase.targets = phase.targets.filter((t) => t !== seat)
      if (phase.targets.length === 0) this.#afterChallenge(this.#player(s.turn), phase.looted)
    } else if (phase.type === 'counter' && phase.queue.includes(seat)) {
      this.#nextCounter(phase.queue.filter((q) => q !== seat), phase.looted)
    }
  }

  // Bewegung

  #turn(p: Player, action: Action) {
    if (action.type === 'rollMove') {
      const value = this.#roll()
      this.events.push({ type: 'moveRolled', seat: p.seat, value })
      return this.#sail(p, value)
    }
    check(action.type === 'playMoveCard' && p.hand.includes(action.cardId))
    const { value } = cardById(action.cardId)
    p.hand = p.hand.filter((id) => id !== action.cardId)
    this.#discard([action.cardId])
    this.events.push({ type: 'moveCard', seat: p.seat, card: action.cardId, value })
    this.#sail(p, value)
  }

  #node(id: string) { return this.s.world.nodes[id]! }

  /** Zieht bis zur nächsten Gabelung oder bis die Schritte aufgebraucht sind. In Basra verfällt der Rest. */
  #sail(p: Player, steps: number, first?: string) {
    const path: string[] = []
    let next = first
    let options: string[] = []
    while (steps > 0 && (path.length === 0 || p.node !== 'basra')) {
      options = this.#node(p.node).next
      if (!next && options.length > 1) break
      p.node = next ?? options[0]!
      next = undefined
      path.push(p.node)
      steps--
      options = []
    }
    if (path.length > 0) this.events.push({ type: 'moved', seat: p.seat, path, jump: false })
    if (options.length > 1) this.s.phase = { type: 'route', seat: p.seat, steps, options }
    else this.#arrive(p)
  }

  #jump(p: Player, node: string) {
    p.node = node
    this.events.push({ type: 'moved', seat: p.seat, path: [node], jump: true })
    this.#arrive(p)
  }

  #arrive(p: Player) {
    const { s } = this
    p.arrival = s.arrivals++
    const { kind } = this.#node(p.node)
    const figure = this.#figureAt(p.node)
    if (figure) {
      this.events.push({ type: 'fight', seat: p.seat, figure })
      s.phase = { type: 'fight', seat: p.seat, figure }
      return
    }
    const looted = this.#loot(p)
    if (kind === 'city') {
      s.phase = { type: 'port', seat: p.seat, city: p.node, told: [], offers: 0 }
      this.#checkWin()
      return
    }
    const targets = p.hand.length > 0 ? this.#others(p).filter(ownsSomething).map((q) => q.seat) : []
    if (targets.length > 0) s.phase = { type: 'challenge', seat: p.seat, targets, looted }
    else this.#afterChallenge(p, looted)
  }

  // Abenteuerkarten

  /** Nimmt die oberste Karte und mischt dafür notfalls die Ablage. Gibt es keine mehr, entfällt sie (R8). */
  #top(color: 'green' | 'yellow'): number | undefined {
    const { s } = this
    if (s.decks[color].length === 0 && s.discards[color].length > 0) {
      s.decks[color] = shuffle(s.discards[color], this.#random)
      s.discards[color] = []
      this.events.push({ type: 'reshuffled', color })
    }
    return s.decks[color].pop()
  }

  #draw(p: Player) {
    const { s } = this
    const { kind } = this.#node(p.node)
    if (kind === 'cave') return this.#endTurn()
    const card = this.#top(kind === 'yellow' ? 'yellow' : 'green')
    if (card === undefined) return this.#endTurn()
    this.events.push({ type: 'drew', seat: p.seat, card })
    if (!typeOf(card).optional) return this.#resolve(p, card)
    if (canAccept(p, card)) s.phase = { type: 'offer', seat: p.seat, card }
    else this.#decline(p, card)
  }

  #answerCard(p: Player, card: number, action: Action) {
    if (action.type === 'declineCard') return this.#decline(p, card)
    check(action.type === 'acceptCard')
    this.events.push({ type: 'accepted', seat: p.seat, card })
    this.#resolve(p, card)
  }

  #decline(p: Player, card: number) {
    this.events.push({ type: 'declined', seat: p.seat, card })
    this.#discard([card])
    this.#endTurn()
  }

  #resolve(p: Player, card: number) {
    const { s } = this
    const { effect } = typeOf(card)
    const { seat } = p
    switch (effect.do) {
      case 'gain':
        this.#gain(p, effect.money ?? 0, effect.goods ?? {})
        return this.#finishCard(p, card)
      case 'loseCards':
        if (p.hand.length === 0) return this.#noEffect(p, card)
        s.phase = { type: 'risk', seat, card }
        return
      case 'loseDoves': {
        const doves = p.hand.filter((id) => cardById(id).dove)
        if (doves.length === 0) return this.#noEffect(p, card)
        p.hand = p.hand.filter((id) => !doves.includes(id))
        this.#discard(doves)
        this.events.push({ type: 'cardsLost', seat, count: doves.length })
        return this.#finishCard(p, card)
      }
      case 'skip':
        p.skip++
        this.events.push({ type: 'mustSkip', seat })
        return this.#finishCard(p, card)
      case 'again':
        return this.#again(p, card)
      case 'convert': {
        const amount = Math.min(p.goods[effect.from], s.supply[effect.to])
        if (amount === 0) return this.#noEffect(p, card)
        p.goods[effect.from] -= amount
        s.supply[effect.from] += amount
        s.supply[effect.to] -= amount
        p.goods[effect.to] += amount
        this.events.push({ type: 'converted', seat, from: effect.from, to: effect.to, amount })
        return this.#finishCard(p, card)
      }
      case 'follow': {
        const reach = s.players
          .filter((q) => q !== p && !q.out && !q.dead && q.node !== p.node && this.#node(q.node).kind !== 'cave')
          .map((q) => ({ node: q.node, far: effect.direction === 'ahead' ? distance(s.world.nodes, p.node, q.node) : distance(s.world.nodes, q.node, p.node) }))
        const nearest = Math.min(...reach.map((r) => r.far))
        if (nearest === Infinity) return this.#noEffect(p, card)
        const options = [...new Set(reach.filter((r) => r.far === nearest).map((r) => r.node))]
        this.#keep(p, card)
        if (options.length > 1) s.phase = { type: 'target', seat, options }
        else this.#jump(p, options[0]!)
        return
      }
      case 'travel':
        if (effect.cost) {
          p.money -= effect.cost
          this.events.push({ type: 'paid', seat, money: effect.cost })
        }
        this.#keep(p, card)
        if (effect.money) this.#gain(p, effect.money, {})
        return this.#jump(p, effect.to)
      case 'robbed':
        if (!preyOf(p, effect.goods)) return this.#noEffect(p, card)
        s.phase = { type: 'risk', seat, card }
        return
      case 'drop': {
        const prey = preyOf(p, effect.goods)
        if (!prey) return this.#noEffect(p, card)
        this.#lose(p, p.node, prey)
        return this.#finishCard(p, card)
      }
      case 'stolen':
        if (!preyOf(p, effect.goods, effect.money)) return this.#noEffect(p, card)
        s.phase = { type: 'risk', seat, card }
        if (riskChoices(p.hand, card).length === 0) this.#suffer(p, card)
        return
      case 'gamble':
        s.phase = { type: 'stake', seat, card }
        return
      case 'merchant':
        s.phase = { type: 'merchant', seat, card }
        return
      case 'peril':
      case 'sesame':
        s.phase = { type: 'risk', seat, card }
        return
      case 'monkeys':
        if (!preyOf(p, [])) return this.#noEffect(p, card)
        s.phase = { type: 'risk', seat, card }
        return
      case 'wish':
        s.phase = { type: 'wish', seat, card }
        return
      case 'dive':
        s.phase = { type: 'dive', seat, card, found: 0 }
        return
      case 'carpet':
        this.#keep(p, card)
        s.phase = { type: 'target', seat, options: Object.keys(buyPrices).filter((city) => city !== p.node) }
        return
      case 'magnet': {
        const pulled = this.#atSea().filter((q) => q.node !== p.node)
        if (pulled.length === 0) return this.#noEffect(p, card)
        this.#keep(p, card)
        this.events.push({ type: 'pulled', seat, seats: pulled.map((q) => q.seat) })
        for (const q of pulled) {
          q.node = p.node
          q.arrival = s.arrivals++
          this.events.push({ type: 'moved', seat: q.seat, path: [p.node], jump: true })
        }
        // Wer nun nebeneinander liegt, darf kämpfen. Eine zweite Karte gibt es nicht.
        const targets = p.hand.length > 0 ? this.#others(p).filter(ownsSomething).map((q) => q.seat) : []
        if (targets.length > 0) s.phase = { type: 'challenge', seat, targets, looted: true }
        else this.#afterChallenge(p, true)
        return
      }
      case 'caliph': {
        const all = s.players.filter((q) => !q.out && !q.dead).sort((a, b) => worth(b) - worth(a))
        const rich = all[0]!, poor = all.at(-1)!, goods = bestHalf(rich) ?? noGoods()
        const money = isNone(goods) ? Math.floor(rich.money / 2) : 0
        if (worth(rich) === worth(poor) || (isNone(goods) && money === 0)) return this.#noEffect(p, card)
        rich.money -= money
        poor.money += money
        for (const g of GOODS) {
          rich.goods[g] -= goods[g]
          poor.goods[g] += goods[g]
        }
        this.events.push({ type: 'tribute', seat: rich.seat, to: poor.seat, money, goods })
        return this.#finishCard(p, card)
      }
      case 'feast':
        for (const q of [p, ...s.players.filter((x) => x !== p && !x.out && !x.dead)]) {
          this.#gain(q, 0, q === p ? Object.fromEntries(GOODS.map((g) => [g, (effect.goods[g] ?? 0) * 2])) : effect.goods)
        }
        return this.#finishCard(p, card)
      case 'raid': {
        const victims = this.#atSea().filter((q) => bestHalf(q))
        if (victims.length === 0) return this.#noEffect(p, card)
        for (const q of victims) this.#lose(q, 'thieves-cave', { goods: bestHalf(q)! })
        return this.#finishCard(p, card)
      }
    }
  }

  /** Alle, die weder in einem großen Hafen noch in einer Höhle liegen */
  #atSea(): Player[] {
    return this.s.players.filter((q) => !q.out && !q.dead && !['city', 'cave'].includes(this.#node(q.node).kind))
  }

  #again(p: Player, card: number) {
    this.#keep(p, card)
    this.s.turnNo++
    this.events.push({ type: 'again', seat: p.seat })
    this.s.phase = { type: 'turn', seat: p.seat }
  }

  #wish(p: Player, card: number, action: Action) {
    const { effect } = typeOf(card)
    check(action.type === 'chooseWish' && effect.do === 'wish')
    if (action.wish === 'wind') return this.#again(p, card)
    if (action.wish === 'goods') this.#gain(p, 0, effect.goods)
    else {
      const drawn = Array.from({ length: effect.cards }, () => this.#top('green')).filter((id) => id !== undefined)
      p.hand.push(...drawn)
      this.events.push({ type: 'cardsGained', seat: p.seat, count: drawn.length })
    }
    this.#finishCard(p, card)
  }

  /** Jeder Wurf bringt so viele Perlen wie Augen. Eine 1 lockt die Haie an, dann ist der Fang verloren. */
  #dive(p: Player, phase: PhaseOf<'dive'>, action: Action) {
    const { effect } = typeOf(phase.card)
    check(effect.do === 'dive')
    if (action.type === 'endTurn') {
      check(phase.found > 0)
      this.#gain(p, 0, { [effect.good]: phase.found })
      return this.#finishCard(p, phase.card)
    }
    check(action.type === 'rollRisk')
    const value = this.#roll(), lost = value === 1
    phase.found = lost ? 0 : Math.min(phase.found + value, this.s.supply[effect.good])
    this.events.push({ type: 'riskRolled', seat: p.seat, value }, { type: 'dived', seat: p.seat, found: phase.found, lost })
    // Auch bei leerem Vorrat ist Schluss, sonst ließe sich ewig weitertauchen
    if (lost || phase.found === 0) this.#finishCard(p, phase.card)
  }

  #risk(p: Player, card: number, action: Action) {
    const { effect } = typeOf(card)
    if (action.type === 'playCombination') {
      this.#play(p, action.cards, (combo) => compareCombos(combo, neededCombo(card)) >= 0)
      if (effect.do === 'peril') this.#gain(p, 0, effect.goods)
      if (effect.do === 'sesame') return this.#openSesame(p, card)
      return this.#finishCard(p, card)
    }
    if (action.type === 'takeLoss') {
      check(effect.do === 'stolen')
      return this.#suffer(p, card)
    }
    check(action.type === 'rollRisk' && 'roll' in effect)
    const value = this.#roll()
    this.events.push({ type: 'riskRolled', seat: p.seat, value })
    const success = value >= effect.roll
    if (effect.do === 'sesame') return success ? this.#openSesame(p, card) : value === 1 ? this.#suffer(p, card) : this.#finishCard(p, card)
    if (effect.do !== 'peril') return success ? this.#finishCard(p, card) : this.#suffer(p, card)
    if (value === 1) {
      this.#discard([card])
      return this.#die(p)
    }
    if (success) this.#gain(p, 0, effect.goods)
    if (success || !this.s.variants.strictAdventures) return this.#finishCard(p, card)
    this.#discard([card])
    this.#endTurn()
  }

  #openSesame(p: Player, card: number) {
    this.#keep(p, card)
    this.#jump(p, 'thieves-cave')
  }

  /** Der Verlust der Karten 2, 14, 16, 27 und 30 tritt ein. */
  #suffer(p: Player, card: number) {
    const { effect } = typeOf(card)
    if (effect.do === 'loseCards') {
      this.events.push({ type: 'cardsLost', seat: p.seat, count: p.hand.length })
      this.#discard(p.hand.splice(0))
    } else if (effect.do === 'robbed') {
      this.#lose(p, 'pirates-cave', preyOf(p, effect.goods) ?? {})
    } else if (effect.do === 'stolen') {
      this.#lose(p, 'thieves-cave', preyOf(p, effect.goods, effect.money) ?? {})
    } else if (effect.do === 'monkeys') {
      this.#lose(p, p.node, preyOf(p, []) ?? {})
    } else if (effect.do === 'sesame') {
      this.#lose(p, 'thieves-cave', { goods: p.goods })
    }
    this.#finishCard(p, card)
  }

  #gamble(p: Player, card: number, action: Action) {
    const { effect } = typeOf(card)
    check(action.type === 'stake' && effect.do === 'gamble')
    const stake = action.goods
    this.#checkGoods(p, stake)
    check(GOODS.every((g) => stake[g] === 0 || effect.goods.includes(g)))
    const value = this.#roll()
    const won = value >= 4
    this.events.push({ type: 'riskRolled', seat: p.seat, value }, { type: 'gambled', seat: p.seat, stake, won })
    if (won) this.#gain(p, 0, stake)
    else this.#toBank(p, stake)
    this.#finishCard(p, card)
  }

  #merchant(p: Player, card: number, action: Action) {
    const { effect } = typeOf(card)
    if (action.type === 'endTurn') return this.#finishCard(p, card)
    check(action.type === 'sell' && effect.do === 'merchant')
    this.#sell(p, action.goods, effect.prices)
    if (!canAccept(p, card)) this.#finishCard(p, card)
  }

  #noEffect(p: Player, card: number) {
    this.events.push({ type: 'noEffect', seat: p.seat, card })
    this.#finishCard(p, card)
  }

  #finishCard(p: Player, card: number) {
    this.#keep(p, card)
    this.#endTurn()
  }

  /** Grüne Karten kommen auf die Hand, gelbe immer auf die Ablage. */
  #keep(p: Player, card: number) {
    if (cardById(card).color === 'green') p.hand.push(card)
    else this.#discard([card])
  }

  // Kämpfe

  #fight(p: Player, figure: Figure, action: Action) {
    let result: FightResult | 'death' | 'loseAll'
    if (action.type === 'playCombination') {
      const combo = this.#play(p, action.cards, (c) => fightResult(figure, c) !== null)
      result = fightResult(figure, combo)!
    } else {
      check(action.type === 'rollRisk')
      const value = this.#roll()
      this.events.push({ type: 'riskRolled', seat: p.seat, value })
      const pirates = (['loseAll', 'loseGoods', 'loseSome', 'escaped', 'escaped', 'defeated'] as const)[value - 1]!
      const monster = value === 1 ? 'death' : value === 6 ? 'defeated' : 'escaped'
      result = figure.startsWith('pirates') ? pirates : monster
    }
    if (result === 'death') return this.#die(p)
    if (result === 'defeated') {
      delete this.s.figures[figure]
      p.trophies.push(figure)
      this.events.push({ type: 'defeated', seat: p.seat, figure })
      this.#loot(p)
    } else {
      if (result === 'loseAll') this.#lose(p, 'pirates-cave', { money: p.money, goods: p.goods, trophies: p.trophies })
      if (result === 'loseGoods') this.#lose(p, 'pirates-cave', { goods: p.goods })
      if (result === 'loseSome') this.#lose(p, 'pirates-cave', { goods: this.#only(p, ['ivory', 'ambergris']) })
      this.events.push({ type: 'escaped', seat: p.seat, figure })
    }
    this.#endTurn()
  }

  #die(p: Player) {
    this.events.push({ type: 'died', seat: p.seat, at: p.node })
    this.#lose(p, p.node, { money: p.money, goods: p.goods, trophies: p.trophies })
    this.#discard(p.hand.splice(0))
    p.vault = 0
    p.skip = 0
    p.dead = true
    this.#endTurn()
  }

  #challenge(p: Player, phase: PhaseOf<'challenge'>, action: Action) {
    if (action.type === 'skipChallenge') return this.#afterChallenge(p, phase.looted)
    check(action.type === 'challenge' && phase.targets.includes(action.seat))
    this.#startDuel(p, this.#player(action.seat))
  }

  /** Der Ankommende kämpft nicht. In der Variante dürfen jetzt die Anwesenden herausfordern. */
  #afterChallenge(p: Player, looted: boolean) {
    const queue = this.s.variants.mutualChallenge && ownsSomething(p)
      ? this.#others(p).filter((q) => q.hand.length > 0).map((q) => q.seat)
      : []
    this.#nextCounter(queue, looted)
  }

  #nextCounter(queue: number[], looted: boolean) {
    const { s } = this
    if (queue.length > 0) s.phase = { type: 'counter', seat: queue[0]!, queue, looted }
    else if (looted) this.#endTurn()
    else this.#draw(this.#player(s.turn))
  }

  #counter(p: Player, phase: PhaseOf<'counter'>, action: Action) {
    if (action.type === 'skipChallenge') return this.#nextCounter(phase.queue.slice(1), phase.looted)
    check(action.type === 'challenge' && action.seat === this.s.turn)
    this.#startDuel(p, this.#player(action.seat))
  }

  #startDuel(attacker: Player, defender: Player) {
    this.events.push({ type: 'challenged', seat: attacker.seat, target: defender.seat })
    this.s.phase = {
      type: 'prize', seat: attacker.seat, attacker: attacker.seat, defender: defender.seat, attackerPrize: null,
    }
  }

  #choosePrize(p: Player, phase: PhaseOf<'prize'>, action: Action) {
    const { attacker, defender } = phase
    const other = this.#player(p.seat === attacker ? defender : attacker)
    check(action.type === 'choosePrize' && prizesOf(other).includes(action.prize))
    this.events.push({ type: 'prizeChosen', seat: p.seat, prize: action.prize })
    if (p.seat === attacker && ownsSomething(p)) {
      this.s.phase = { ...phase, seat: defender, attackerPrize: action.prize }
      return
    }
    this.s.phase = {
      type: 'duel', seat: attacker, attacker, defender,
      attackerPrize: phase.attackerPrize ?? action.prize,
      defenderPrize: p.seat === defender ? action.prize : null,
      attackerCards: [],
      defenderCards: [],
    }
  }

  #duel(p: Player, phase: PhaseOf<'duel'>, action: Action) {
    const attacking = p.seat === phase.attacker
    const [own, theirs] = attacking ? [phase.attackerCards, phase.defenderCards] : [phase.defenderCards, phase.attackerCards]
    const other = this.#player(attacking ? phase.defender : phase.attacker)
    if (action.type === 'giveUp') {
      check(theirs.length > 0)
      return this.#endDuel(phase, other, p)
    }
    check(action.type === 'raise')
    this.#checkCards(p, action.cards)
    const table = [...own, ...action.cards]
    const combo = comboOf(table.map((id) => cardById(id).value))
    const against = comboOf(theirs.map((id) => cardById(id).value))
    check(combo && (!against || compareCombos(combo, against) > 0))
    p.hand = p.hand.filter((id) => !action.cards.includes(id))
    own.push(...action.cards)
    this.events.push({ type: 'raised', seat: p.seat, cards: action.cards, ...combo })
    phase.seat = other.seat
    if (raiseChoices(other.hand, theirs, own).length === 0) this.#endDuel(phase, p, other)
  }

  #endDuel(phase: PhaseOf<'duel'>, winner: Player, loser: Player) {
    const prize = winner.seat === phase.attacker ? phase.attackerPrize : phase.defenderPrize
    let amount = 0
    if (prize === 'money') {
      amount = loser.money
      loser.money = 0
      winner.money += amount
    } else if (prize && isGood(prize)) {
      amount = loser.goods[prize]
      loser.goods[prize] = 0
      winner.goods[prize] += amount
    } else if (prize) {
      amount = 1
      loser.trophies = loser.trophies.filter((t) => t !== prize)
      winner.trophies.push(prize)
    }
    this.#discard([...phase.attackerCards, ...phase.defenderCards])
    this.events.push({ type: 'duelWon', seat: winner.seat, loser: loser.seat, prize, amount })
    this.#endTurn()
  }

  // Häfen

  #port(p: Player, phase: PhaseOf<'port'>, action: Action) {
    const { s } = this
    const { seat } = p
    switch (action.type) {
      case 'endTurn':
        return this.#endTurn()
      case 'buy': {
        const price = buyPrices[phase.city]?.[action.good]
        check(price && action.amount <= s.supply[action.good] && action.amount * price <= p.money)
        const money = action.amount * price
        p.money -= money
        s.supply[action.good] -= action.amount
        p.goods[action.good] += action.amount
        this.events.push({ type: 'bought', seat, good: action.good, amount: action.amount, money })
        return
      }
      case 'tellStories': {
        const good = storyGoods[phase.city]
        check(good)
        this.#checkCards(p, action.cards)
        check(action.cards.every((id) => cardById(id).dove && !phase.told.includes(id)))
        const amount = Math.min(action.cards.length, s.supply[good])
        check(amount > 0)
        phase.told.push(...action.cards)
        s.supply[good] -= amount
        p.goods[good] += amount
        this.events.push({ type: 'toldStories', seat, cards: action.cards, good, amount })
        return
      }
      case 'offerTrade': {
        const { give, want } = action
        const partner = this.#others(p).find((q) => q.seat === action.seat)
        check(partner && phase.offers < MAX_TRADE_OFFERS)
        check(!isEmpty(give) && !isEmpty(want))
        check(canPay(p, give) && canPay(partner, want))
        const { city, told, offers } = phase
        s.phase = { type: 'trade', seat: partner.seat, from: seat, give, want, city, told, offers: offers + 1 }
        this.events.push({ type: 'tradeOffered', seat, to: partner.seat, give, want })
        return
      }
    }
    check(phase.city === 'basra')
    switch (action.type) {
      case 'sell':
        this.#sell(p, action.goods, basraPrices)
        break
      case 'deposit':
        check(action.amount <= p.money)
        p.money -= action.amount
        p.vault += action.amount
        this.events.push({ type: 'deposited', seat, money: action.amount })
        break
      case 'withdraw':
        check(action.amount <= p.vault)
        p.vault -= action.amount
        p.money += action.amount
        this.events.push({ type: 'withdrew', seat, money: action.amount })
        break
      case 'redeemTrophies': {
        const { trophies } = action
        check(new Set(trophies).size === trophies.length && trophies.every((t) => p.trophies.includes(t)))
        const money = trophies.length * TROPHY_VALUE
        p.trophies = p.trophies.filter((t) => !trophies.includes(t))
        p.money += money
        this.events.push({ type: 'redeemed', seat, trophies, money })
        break
      }
      default:
        check(false)
    }
    this.#checkWin()
  }

  #answerTrade(p: Player, phase: PhaseOf<'trade'>, action: Action) {
    check(action.type === 'answerTrade')
    const { city, told, offers, from, give, want } = phase
    this.s.phase = { type: 'port', seat: from, city, told, offers }
    if (!action.accept) {
      this.events.push({ type: 'tradeDeclined', seat: p.seat, from })
      return
    }
    const other = this.#player(from)
    for (const [giver, taker, offer] of [[other, p, give], [p, other, want]] as const) {
      giver.money -= offer.money
      taker.money += offer.money
      for (const g of GOODS) {
        giver.goods[g] -= offer.goods[g]
        taker.goods[g] += offer.goods[g]
      }
    }
    this.events.push({ type: 'traded', seat: p.seat, from, give, want })
    this.#checkWin()
  }

  #sell(p: Player, goods: Goods, prices: Partial<Goods>) {
    this.#checkGoods(p, goods)
    let money = 0
    for (const g of GOODS) {
      const price = prices[g] ?? 0
      check(goods[g] === 0 || price > 0)
      money += goods[g] * price
    }
    this.#toBank(p, goods)
    p.money += money
    this.events.push({ type: 'sold', seat: p.seat, goods, money })
  }

  // Zugende und Sieg

  #endTurn() {
    const { s } = this
    let index = s.players.findIndex((p) => p.seat === s.turn)
    for (;;) {
      index++
      if (index === s.players.length) {
        index = 0
        s.round++
      }
      const p = s.players[index]!
      if (p.out) continue
      if (p.skip > 0) {
        p.skip--
        this.events.push({ type: 'skipped', seat: p.seat })
        continue
      }
      if (p.dead) {
        p.dead = false
        p.node = 'basra'
        p.money = START_MONEY
        p.arrival = s.arrivals++
        this.events.push({ type: 'restarted', seat: p.seat })
      }
      s.turn = p.seat
      s.turnNo++
      s.phase = { type: 'turn', seat: p.seat }
      this.events.push({ type: 'turn', seat: p.seat, round: s.round })
      return
    }
  }

  #checkWin() {
    const { s } = this
    const rich = s.players.filter((p) => !p.out && !p.dead && p.node === 'basra' && p.money + p.vault >= GOAL)
    if (rich.length > 0) this.#finish((rich.find((p) => p.seat === s.turn) ?? rich[0]!).seat)
  }

  #finish(winner: number | null) {
    this.s.phase = { type: 'over', seat: null, winner }
    this.events.push({ type: 'over', winner })
  }

  // Besitz

  #gain(p: Player, money: number, wanted: Partial<Goods>) {
    const goods = noGoods()
    for (const g of GOODS) {
      goods[g] = Math.min(wanted[g] ?? 0, this.s.supply[g])
      this.s.supply[g] -= goods[g]
      p.goods[g] += goods[g]
    }
    p.money += money
    this.events.push({ type: 'gained', seat: p.seat, money, goods })
  }

  #toBank(p: Player, goods: Goods) {
    for (const g of GOODS) {
      p.goods[g] -= goods[g]
      this.s.supply[g] += goods[g]
    }
  }

  /** Verschiebt Besitz an ein Feld. Wer in einer Höhle steht, bekommt sofort alles, was dort eintrifft. */
  #lose(p: Player, to: string, what: Partial<Hoard>) {
    const lost: Hoard = { money: what.money ?? 0, goods: { ...(what.goods ?? noGoods()) }, trophies: [...(what.trophies ?? [])] }
    if (!ownsSomething(lost)) return
    p.money -= lost.money
    for (const g of GOODS) p.goods[g] -= lost.goods[g]
    p.trophies = p.trophies.filter((t) => !lost.trophies.includes(t))
    const pile = (this.s.treasures[to] ??= { money: 0, goods: noGoods(), trophies: [] })
    addHoard(pile, lost)
    this.events.push({ type: 'lost', seat: p.seat, to, ...lost })
    if (this.#node(to).kind !== 'cave') return
    const [first] = this.s.players
      .filter((q) => q.node === to && !q.out && !q.dead)
      .sort((a, b) => a.arrival - b.arrival)
    if (first) this.#loot(first)
  }

  #loot(p: Player): boolean {
    const pile = this.s.treasures[p.node]
    if (!pile) return false
    delete this.s.treasures[p.node]
    addHoard(p, pile)
    this.events.push({ type: 'looted', seat: p.seat, at: p.node, ...pile })
    return true
  }

  // Hilfen

  #player(seat: number): Player {
    const p = this.s.players.find((q) => q.seat === seat)
    check(p)
    return p
  }

  /** Andere Spieler auf demselben Feld */
  #others(p: Player): Player[] {
    return this.s.players.filter((q) => q !== p && !q.out && !q.dead && q.node === p.node)
  }

  #figureAt(node: string): Figure | undefined {
    return (Object.keys(this.s.figures) as Figure[]).find((f) => this.s.figures[f] === node)
  }

  #only(p: Player, kinds: Good[]): Goods {
    const goods = noGoods()
    for (const g of kinds) goods[g] = p.goods[g]
    return goods
  }

  #play(p: Player, ids: number[], allowed: (combo: Combo) => boolean): Combo {
    this.#checkCards(p, ids)
    const combo = comboOf(ids.map((id) => cardById(id).value))
    check(combo && allowed(combo))
    p.hand = p.hand.filter((id) => !ids.includes(id))
    this.#discard(ids)
    this.events.push({ type: 'combination', seat: p.seat, cards: ids, ...combo })
    return combo
  }

  #checkCards(p: Player, ids: number[]) {
    check(ids.length > 0 && new Set(ids).size === ids.length && ids.every((id) => p.hand.includes(id)))
  }

  #checkGoods(p: Player, goods: Goods) {
    check(GOODS.some((g) => goods[g] > 0) && GOODS.every((g) => goods[g] >= 0 && goods[g] <= p.goods[g]))
  }

  #discard(ids: number[]) {
    for (const id of ids) this.s.discards[cardById(id).color].push(id)
  }

  #roll(): number {
    return this.#random(6) + 1
  }
}

const isGood = (x: Prize): x is Good => (GOODS as readonly string[]).includes(x)
const isNone = (goods: Goods) => GOODS.every((g) => goods[g] === 0)
const isEmpty = (o: Offer) => o.money === 0 && isNone(o.goods)
const canPay = (p: Player, o: Offer) => o.money <= p.money && GOODS.every((g) => o.goods[g] <= p.goods[g])

function addHoard(to: Hoard, from: Hoard) {
  to.money += from.money
  for (const g of GOODS) to.goods[g] += from.goods[g]
  to.trophies.push(...from.trophies)
}
