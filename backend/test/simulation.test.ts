import assert from 'node:assert/strict'
import { test } from 'node:test'
import {
  apply, autoAction, createGame, legalActions, removePlayer, viewFor, type Action, type Good, type Option, type Random, type State,
} from '../src/rules/index.ts'
import { assertConserved, goods, seeded } from './helpers.ts'

/** Macht aus einem Angebot der Engine eine zufällige konkrete Aktion innerhalb der genannten Grenzen. */
function pick(option: Option, state: State, random: Random): Action {
  const some = (max: number) => 1 + random(max)
  const oneOf = <T>(list: T[]) => list[random(list.length)]!
  switch (option.type) {
    case 'playMoveCard': return { type: option.type, cardId: option.cardId }
    case 'playCombination': case 'raise': return { type: option.type, cards: option.cards }
    case 'stake': {
      const good = oneOf((Object.keys(option.max) as Good[]).filter((g) => option.max[g] > 0))
      return { type: 'stake', goods: goods({ [good]: some(option.max[good]) }) }
    }
    case 'sell': return { type: 'sell', goods: option.max }
    case 'buy': return { type: 'buy', good: option.good, amount: random(3) ? option.max : some(option.max) }
    case 'deposit': case 'withdraw': return { type: option.type, amount: some(option.max) }
    case 'tellStories': return { type: 'tellStories', cards: option.cards }
    case 'redeemTrophies': return { type: 'redeemTrophies', trophies: option.trophies }
    case 'offerTrade': {
      const side = (seat: number) => {
        const p = state.players.find((q) => q.seat === seat)!
        const good = (Object.keys(p.goods) as Good[]).find((g) => p.goods[g] > 0)
        return good ? { money: 0, goods: goods({ [good]: 1 }) } : { money: some(p.money), goods: goods() }
      }
      return { type: 'offerTrade', seat: option.seat, give: side(state.turn), want: side(option.seat) }
    }
    case 'answerTrade': return { type: 'answerTrade', accept: random(2) === 0 }
    default: return option
  }
}

function play(seed: number, random: Random) {
  const seats = Array.from({ length: 2 + (seed % 4) }, (_, i) => i)
  let { state } = createGame(seats, { mutualChallenge: seed % 2 === 0, strictAdventures: seed % 3 === 0 }, random)
  const seen = new Set<string>()
  for (let step = 0; step < 60_000; step++) {
    const { phase } = state
    if (phase.type === 'over') return { state, seen, step }
    seen.add(phase.type)
    const options = legalActions(state, phase.seat)
    assert.ok(options.length > 0, `keine Aktion in ${phase.type}`)
    // Handeln vor Weiterfahren, sonst wird kaum jemand reich
    const busy = options.filter((o) => ['sell', 'buy', 'tellStories', 'redeemTrophies'].includes(o.type))
    const from = busy.length > 0 && random(4) ? busy : options
    const action = random(40) === 0 ? autoAction(state) : pick(from[random(from.length)]!, state, random)
    if (random(5000) === 0) state = removePlayer(state, state.players.filter((p) => !p.out)[0]!.seat, random).state
    else state = apply(state, phase.seat, action, random).state
    if (step % 20 === 0) assertConserved(state)
  }
  assert.fail(`Partie ${seed} endet nicht`)
}

test('1000 Zufallspartien enden ohne Regelverstoß, nichts geht verloren', (t) => {
  const rounds: number[] = []
  const seen = new Set<string>()
  let wins = 0
  for (let seed = 1; seed <= 1000; seed++) {
    const result = play(seed, seeded(seed))
    assertConserved(result.state)
    for (const type of result.seen) seen.add(type)
    if (result.state.phase.type === 'over' && result.state.phase.winner !== null) {
      wins++
      rounds.push(result.state.round)
    }
  }
  rounds.sort((a, b) => a - b)
  const at = (q: number) => rounds[Math.floor(rounds.length * q)]
  t.diagnostic(`Siege: ${wins}, Runden bis zum Sieg: 10 % ${at(0.1)}, Median ${at(0.5)}, 90 % ${at(0.9)}`)
  assert.equal(seen.size, 14, `nicht erreicht: ${[...seen]}`)
  assert.ok(wins > 800)
})

test('allein mit Ersatzaktionen läuft eine Partie weiter und bleibt nie hängen', () => {
  const random = seeded(7)
  let { state } = createGame([0, 1, 2], { mutualChallenge: true, strictAdventures: false }, random)
  for (let i = 0; i < 5000 && state.phase.type !== 'over'; i++) state = apply(state, state.phase.seat, autoAction(state), random).state
  assert.ok(state.round > 100)
  assertConserved(state)
})

test('die Ansicht verrät weder fremde Handkarten noch Stapel', () => {
  const random = seeded(3)
  let { state } = createGame([0, 1, 2], { mutualChallenge: false, strictAdventures: false }, random)
  for (let i = 0; i < 300; i++) if (state.phase.type !== 'over') state = apply(state, state.phase.seat, autoAction(state), random).state
  for (const seat of [0, 1, 2, null]) {
    const view = viewFor(state, seat)
    assert.deepEqual(view.hand, seat === null ? null : state.players[seat]!.hand)
    assert.ok(view.players.every((p) => !('hand' in p) && typeof p.cards === 'number'))
    assert.deepEqual(Object.keys(view.decks), ['green', 'yellow'])
    assert.ok(typeof view.decks.green === 'number' && !('discards' in view))
  }
})
