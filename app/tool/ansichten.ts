// Spielt Zufallspartien mit den Regeln des Servers und legt je Lage eine echte Ansicht ab.
// node tool/ansichten.ts > test/ansichten.json
import { GOODS, apply, autoAction, createGame, legalActions, typeOf, viewFor, type Action, type GameEvent, type Good, type Option, type State } from '../../backend/src/rules/index.ts'
import { dress, generate } from '../../packages/board/src/index.ts'

let seed = 7
const random = (n: number) => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return (seed >> 8) % n }
const oneOf = <T>(list: T[]) => list[random(list.length)]!
const goods = (some: Partial<Record<Good, number>>) => ({ ...Object.fromEntries(GOODS.map((g) => [g, 0])), ...some }) as Record<Good, number>

function concrete(o: Option, s: State): Action {
  switch (o.type) {
    case 'playMoveCard': return { type: o.type, cardId: o.cardId }
    case 'playCombination': case 'raise': return { type: o.type, cards: o.cards }
    case 'stake': { const g = oneOf((Object.keys(o.max) as Good[]).filter((x) => o.max[x] > 0)); return { type: 'stake', goods: goods({ [g]: 1 }) } }
    case 'sell': return { type: 'sell', goods: o.max }
    case 'buy': return { type: 'buy', good: o.good, amount: o.max }
    case 'deposit': case 'withdraw': return { type: o.type, amount: o.max }
    case 'tellStories': return { type: 'tellStories', cards: o.cards }
    case 'redeemTrophies': return { type: 'redeemTrophies', trophies: o.trophies }
    case 'offerTrade': {
      const side = (seat: number) => { const p = s.players.find((q) => q.seat === seat)!, g = (Object.keys(p.goods) as Good[]).find((x) => p.goods[x] > 0); return g ? { money: 0, goods: goods({ [g]: 1 }) } : { money: Math.min(1000, p.money), goods: goods({}) } }
      return { type: 'offerTrade', seat: o.seat, give: side(s.turn), want: side(o.seat) }
    }
    case 'answerTrade': return { type: 'answerTrade', accept: random(2) === 0 }
    default: return o
  }
}

const world = generate(7)
const names = ['Yasmin', 'Omar', 'Leila', 'Tarik', 'Scheherazade vom Tig'], colors = ['blau', 'gelb', 'gruen', 'weiss', 'rot']
const views = new Map<string, unknown>(), events = new Map<string, GameEvent>()
for (let game = 0; game < 40; game++) {
  const seats = Array.from({ length: 2 + (game % 4) }, (_, i) => i)
  let { state, events: happened } = createGame(seats, { mutualChallenge: game % 2 === 0, strictAdventures: game % 3 === 0 }, random, world)
  for (let step = 0; step < 20_000; step++) {
    const { phase } = state, seat = phase.type === 'over' ? 0 : phase.seat, options = legalActions(state, seat)
    for (const e of happened) {
      const key = e.type + ('figure' in e ? ':' + e.figure : '') + ('jump' in e && e.jump ? ':jump' : '') + ('won' in e ? ':' + e.won : '')
      if (!events.has(key)) events.set(key, e)
    }
    // Je Phase die Lage mit den meisten Möglichkeiten behalten, bei Karten je Kartenart
    const key = [phase.type, 'card' in phase ? typeOf(phase.card).type : '', 'figure' in phase ? phase.figure : '', 'city' in phase ? phase.city : '', phase.type === 'target' && !state.players.some((p) => phase.options.includes(p.node)) ? 'teppich' : ''].filter(Boolean).join(':')
    const old = views.get(key) as { options: Option[] } | undefined
    if (!old || old.options.length < options.length) {
      views.set(key, { type: 'view', version: step + 1, status: phase.type === 'over' ? 'finished' : 'running', title: 'Probe', you: seat, seats: seats.map((s) => ({ seat: s, name: names[s], color: colors[s], ready: true, connected: s !== 1, removed: false })), game: viewFor(state, seat), options, deadline: null, events: happened })
    }
    if (phase.type === 'over') break
    const trade = options.filter((o) => ['sell', 'buy', 'tellStories', 'redeemTrophies'].includes(o.type))
    const action = random(60) ? concrete(oneOf(trade.length && random(4) ? trade : options), state) : autoAction(state)
    // Wer nichts hat, kann nichts tauschen
    const empty = action.type === 'offerTrade' && [action.give, action.want].some((x) => x.money === 0 && Object.values(x.goods).every((n) => n === 0))
    const next = apply(state, seat, empty ? autoAction(state) : action, random)
    state = next.state; happened = next.events
  }
}
console.log(JSON.stringify({ plan: dress(world, 7), views: Object.fromEntries([...views].sort()), events: Object.fromEntries([...events].sort()) }))
