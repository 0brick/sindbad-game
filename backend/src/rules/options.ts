import type { Action } from './actions.ts'
import { basraPrices, buyPrices, storyGoods, type Figure } from './board.ts'
import { cardById, typeOf } from './cards.ts'
import type { ComboChoice } from './combos.ts'
import { fightChoices, MAX_TRADE_OFFERS, ownsSomething, prizesOf, raiseChoices, riskChoices, type FightResult } from './engine.ts'
import { GOODS, noGoods, WISHES, type Good, type Goods, type Player, type Prize, type State, type Wish } from './types.ts'

/**
 * Was ein Platz gerade tun darf, mit allen Grenzen, die das Frontend für seine Eingabefelder braucht.
 * Der Feldname `type` entspricht der Aktion, die der Server dafür erwartet.
 */
export type Option =
  | { type: 'rollMove' }
  | { type: 'playMoveCard'; cardId: number; value: number }
  | { type: 'chooseRoute' | 'chooseTarget'; node: string }
  | { type: 'acceptCard' | 'declineCard' | 'rollRisk' | 'takeLoss' | 'skipChallenge' | 'giveUp' | 'endTurn' }
  | ({ type: 'playCombination'; result?: FightResult } & ComboChoice)
  | ({ type: 'raise' } & ComboChoice)
  | { type: 'stake'; max: Goods }
  | { type: 'chooseWish'; wish: Wish }
  | { type: 'challenge'; seat: number }
  | { type: 'choosePrize'; prize: Prize }
  | { type: 'buy'; good: Good; price: number; max: number }
  | { type: 'sell'; prices: Partial<Goods>; max: Goods }
  | { type: 'deposit' | 'withdraw'; max: number }
  | { type: 'tellStories'; good: Good; cards: number[] }
  | { type: 'redeemTrophies'; trophies: Figure[] }
  | { type: 'offerTrade'; seat: number; left: number }
  | { type: 'answerTrade' }

export function legalActions(state: State, seat: number): Option[] {
  const { phase } = state
  const p = state.players.find((q) => q.seat === seat)
  if (!p || phase.seat !== seat) return []
  switch (phase.type) {
    case 'turn':
      return [
        { type: 'rollMove' },
        ...p.hand.map((cardId) => ({ type: 'playMoveCard' as const, cardId, value: cardById(cardId).value })),
      ]
    case 'route':
      return phase.options.map((node) => ({ type: 'chooseRoute', node }))
    case 'target':
      return phase.options.map((node) => ({ type: 'chooseTarget', node }))
    case 'offer':
      return [{ type: 'acceptCard' }, { type: 'declineCard' }]
    case 'risk':
      return [
        { type: typeOf(phase.card).effect.do === 'stolen' ? 'takeLoss' : 'rollRisk' },
        ...riskChoices(p.hand, phase.card).map((c) => ({ type: 'playCombination' as const, ...c })),
      ]
    case 'fight':
      return [
        { type: 'rollRisk' },
        ...fightChoices(p.hand, phase.figure).map((c) => ({ type: 'playCombination' as const, ...c })),
      ]
    case 'wish': return WISHES.map((wish) => ({ type: 'chooseWish', wish }))
    case 'dive': return [{ type: 'rollRisk' }, ...(phase.found > 0 ? [{ type: 'endTurn' as const }] : [])]
    case 'stake': {
      const { effect } = typeOf(phase.card)
      return effect.do === 'gamble' ? [{ type: 'stake', max: pick(p, effect.goods) }] : []
    }
    case 'merchant': {
      const { effect } = typeOf(phase.card)
      return [...(effect.do === 'merchant' ? sell(p, effect.prices) : []), { type: 'endTurn' }]
    }
    case 'challenge':
      return [...phase.targets.map((target) => ({ type: 'challenge' as const, seat: target })), { type: 'skipChallenge' }]
    case 'counter':
      return [{ type: 'challenge', seat: state.turn }, { type: 'skipChallenge' }]
    case 'prize': {
      const other = state.players.find((q) => q.seat === (seat === phase.attacker ? phase.defender : phase.attacker))
      return other ? prizesOf(other).map((prize) => ({ type: 'choosePrize', prize })) : []
    }
    case 'duel': {
      const [own, theirs] = seat === phase.attacker
        ? [phase.attackerCards, phase.defenderCards]
        : [phase.defenderCards, phase.attackerCards]
      return [
        ...raiseChoices(p.hand, own, theirs).map((c) => ({ type: 'raise' as const, ...c })),
        ...(theirs.length > 0 ? [{ type: 'giveUp' as const }] : []),
      ]
    }
    case 'port': return port(state, p, phase)
    case 'trade': return [{ type: 'answerTrade' }]
  }
}

function port(state: State, p: Player, visit: { city: string; told: number[]; offers: number }): Option[] {
  const options: Option[] = []
  for (const [good, price] of Object.entries(buyPrices[visit.city] ?? {}) as [Good, number][]) {
    const max = Math.min(state.supply[good], Math.floor(p.money / price))
    if (max > 0) options.push({ type: 'buy', good, price, max })
  }
  const good = storyGoods[visit.city]
  const doves = p.hand.filter((id) => cardById(id).dove && !visit.told.includes(id))
  if (good && doves.length > 0 && state.supply[good] > 0) options.push({ type: 'tellStories', good, cards: doves })
  if (visit.city === 'basra') {
    options.push(...sell(p, basraPrices))
    if (p.money > 0) options.push({ type: 'deposit', max: p.money })
    if (p.vault > 0) options.push({ type: 'withdraw', max: p.vault })
    if (p.trophies.length > 0) options.push({ type: 'redeemTrophies', trophies: p.trophies })
  }
  const left = MAX_TRADE_OFFERS - visit.offers
  if (left > 0 && ownsOffer(p)) {
    for (const q of state.players) {
      if (q !== p && !q.out && !q.dead && q.node === p.node && ownsOffer(q)) options.push({ type: 'offerTrade', seat: q.seat, left })
    }
  }
  options.push({ type: 'endTurn' })
  return options
}

const ownsOffer = (p: Player) => ownsSomething({ ...p, trophies: [] })

function sell(p: Player, prices: Partial<Goods>): Option[] {
  const max = pick(p, GOODS.filter((g) => prices[g]))
  return GOODS.some((g) => max[g] > 0) ? [{ type: 'sell', prices, max }] : []
}

function pick(p: Player, kinds: readonly Good[]): Goods {
  const goods = noGoods()
  for (const g of kinds) goods[g] = p.goods[g]
  return goods
}

/**
 * Vorsichtige Ersatzaktion, wenn das Zeitlimit abläuft: würfeln, ablehnen, aufgeben, weiterfahren.
 * Sie gibt nichts freiwillig her und führt immer Richtung Zugende.
 */
export function autoAction(state: State): Action {
  const { phase } = state
  switch (phase.type) {
    case 'turn': return { type: 'rollMove' }
    case 'route': return { type: 'chooseRoute', node: phase.options[0]! }
    case 'target': return { type: 'chooseTarget', node: phase.options[0]! }
    case 'offer': return { type: 'declineCard' }
    case 'risk': return { type: typeOf(phase.card).effect.do === 'stolen' ? 'takeLoss' : 'rollRisk' }
    case 'fight': return { type: 'rollRisk' }
    case 'wish': return { type: 'chooseWish', wish: 'goods' }
    case 'dive': return { type: phase.found > 0 ? 'endTurn' : 'rollRisk' }
    case 'stake': {
      const p = state.players.find((q) => q.seat === phase.seat)!
      const { effect } = typeOf(phase.card)
      const good = effect.do === 'gamble' ? effect.goods.find((g) => p.goods[g] > 0) : undefined
      return { type: 'stake', goods: { ...noGoods(), ...(good && { [good]: 1 }) } }
    }
    case 'challenge': case 'counter': return { type: 'skipChallenge' }
    case 'prize': {
      const [first] = legalActions(state, phase.seat)
      return { type: 'choosePrize', prize: first?.type === 'choosePrize' ? first.prize : 'money' }
    }
    case 'duel': {
      const options = legalActions(state, phase.seat)
      const [first] = options
      if (options.some((o) => o.type === 'giveUp') || first?.type !== 'raise') return { type: 'giveUp' }
      return { type: 'raise', cards: first.cards }
    }
    case 'trade': return { type: 'answerTrade', accept: false }
    case 'port': case 'merchant': return { type: 'endTurn' }
    case 'over': throw new Error('game is over')
  }
}
