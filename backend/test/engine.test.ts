import assert from 'node:assert/strict'
import { test } from 'node:test'
import { createGame, GOODS, legalActions, removePlayer, START_GOODS, SUPPLY } from '../src/rules/index.ts'
import { assertConserved, dice, goods, hand, Match } from './helpers.ts'

test('Aufbau: 10.000 Miskhals, Startladung, gefüllte Höhlen, Startspieler gelost, R12', () => {
  const { state } = createGame([0, 2, 4], { mutualChallenge: false, strictAdventures: false }, (n) => n - 1)
  assert.equal(state.phase.seat, 4)
  assert.ok(state.players.every((p) => p.money === 10_000 && p.node === 'basra' && p.hand.length === 0))
  assert.ok(state.players.every((p) => GOODS.every((g) => p.goods[g] === START_GOODS[g])))
  assert.equal(state.treasures['thieves-cave']!.goods.pearl, 14)
  assert.equal(state.treasures['pirates-cave']!.goods.ivory, 7)
  assertConserved(state)
})

test('nur wer an der Reihe ist, darf handeln, und nur mit eigenen Karten', () => {
  const m = new Match()
  const [card] = hand([3])
  m.set(1, { hand: [card!] })
  m.illegal(1, { type: 'rollMove' })
  m.illegal(0, { type: 'playMoveCard', cardId: card! })
  m.illegal(0, { type: 'buy', good: 'diamond', amount: 1 })
  m.illegal(0, { type: 'endTurn' })
  m.illegal(7, { type: 'rollMove' })
})

test('Bewegung: Gabelungen auch mitten im Zug, Karte statt Würfel wird abgelegt', () => {
  const m = new Match()
  const [four] = hand([4])
  m.set(0, { hand: [four!] })
  m.top('1a')
  m.do(0, { type: 'playMoveCard', cardId: four! })
  assert.deepEqual(m.state.phase, { type: 'route', seat: 0, steps: 4, options: ['nhill-1', 'ayr-1', 'souan-1'] })
  m.illegal(0, { type: 'chooseRoute', node: 'souan' })
  m.do(0, { type: 'chooseRoute', node: 'ayr-1' })
  assert.deepEqual(m.state.phase, { type: 'route', seat: 0, steps: 2, options: ['ayr-3', 'nhill-3'] })
  assert.ok(m.state.discards.green.includes(four!))
  m.do(0, { type: 'chooseRoute', node: 'nhill-3' })
  assert.equal(m.p(0).node, 'nhill-4')
  assert.equal(m.state.phase.type, 'fight')
})

test('nur in Basra verfällt der Rest', () => {
  const m = new Match()
  m.set(0, { node: 'home-3' }).do(0, { type: 'rollMove' }, dice(6))
  assert.equal(m.p(0).node, 'basra')
  assert.equal(m.state.phase.type, 'port')
})

test('Ungeheuer: Wurf und Kombinationen, R4 und R9', () => {
  const start = (values: number[] = []) => new Match()
    .set(0, { node: 'ayr-2', hand: hand(values) })
    .do(0, { type: 'rollMove' }, dice(1))
    .do(0, { type: 'chooseRoute', node: 'ayr-3' })
  assert.ok(start().do(0, { type: 'rollRisk' }, dice(1)).p(0).dead)
  for (const roll of [2, 5]) {
    const m = start().do(0, { type: 'rollRisk' }, dice(roll))
    assert.ok(m.has('escaped') && m.state.figures.giant)
    assert.equal(m.p(0).node, 'ayr-3')
  }
  const won = start().do(0, { type: 'rollRisk' }, dice(6))
  assert.deepEqual(won.p(0).trophies, ['giant'])
  assert.equal(won.state.figures.giant, undefined)
  for (const [values, result] of [
    [[1, 1], 'escaped'], [[2, 2, 5, 5], 'escaped'], [[5, 5, 5], 'escaped'],
    [[6, 6, 6], 'defeated'], [[1, 2, 3, 4], 'defeated'], [[1, 1, 1, 1], 'defeated'],
  ] as const) {
    const m = start([...values])
    m.do(0, { type: 'playCombination', cards: m.p(0).hand })
    assert.ok(m.has(result), `${values}`)
    assert.equal(m.p(0).hand.length, 0)
  }
  const single = start([6])
  single.illegal(0, { type: 'playCombination', cards: single.p(0).hand })
})

test('Piraten: Verluste nach Wurf und Pärchen gehen in ihre Höhle, R3 und R4', () => {
  const all = { pearl: 1, diamond: 2, ivory: 3, ambergris: 4 }
  const start = (values: number[] = []) => {
    const m = new Match()
    delete m.state.figures.giant
    return m.set(0, { node: 'nhill-1', goods: all, trophies: ['giant'], vault: 5_000, hand: hand(values) }).do(0, { type: 'rollMove' }, dice(1))
  }
  const cave = (m: Match) => m.state.treasures['pirates-cave']!
  const worst = start([2]).do(0, { type: 'rollRisk' }, dice(1))
  assert.deepEqual([worst.p(0).money, worst.p(0).goods, worst.p(0).trophies], [0, goods(), []])
  assert.deepEqual([worst.p(0).vault, worst.p(0).hand.length, worst.p(0).dead], [5_000, 1, false])
  assert.deepEqual(cave(worst), { money: 10_000, goods: goods({ ...all, ivory: 10 }), trophies: ['giant'] })
  const two = start().do(0, { type: 'rollRisk' }, dice(2))
  assert.deepEqual([two.p(0).money, two.p(0).goods, two.p(0).trophies], [10_000, goods(), ['giant']])
  const three = start().do(0, { type: 'rollRisk' }, dice(3))
  assert.deepEqual(three.p(0).goods, goods({ pearl: 1, diamond: 2 }))
  for (const roll of [4, 5]) assert.deepEqual(start().do(0, { type: 'rollRisk' }, dice(roll)).p(0).goods, goods(all))
  assert.deepEqual(start().do(0, { type: 'rollRisk' }, dice(6)).p(0).trophies, ['giant', 'pirates-1'])

  const one = start([1, 1])
  one.illegal(0, { type: 'playCombination', cards: one.p(0).hand })
  const pairThree = start([3, 3])
  pairThree.do(0, { type: 'playCombination', cards: pairThree.p(0).hand })
  assert.deepEqual(pairThree.p(0).goods, goods({ pearl: 1, diamond: 2 }))
  const twoPairs = start([1, 1, 4, 4])
  twoPairs.do(0, { type: 'playCombination', cards: twoPairs.p(0).hand })
  assert.deepEqual(twoPairs.p(0).goods, goods(all), 'zählt wie das höchste Pärchen')
  for (const m of [worst, two, three, pairThree, twoPairs]) assertConserved(m.state)
})

test('bewachter Schatz: erst nach dem Sieg, nach der Flucht bleibt er liegen', () => {
  const start = () => {
    const m = new Match().set(0, { node: 'ayr-2' })
    m.state.treasures['ayr-3'] = { money: 700, goods: goods(), trophies: [] }
    return m.do(0, { type: 'rollMove' }, dice(1)).do(0, { type: 'chooseRoute', node: 'ayr-3' })
  }
  assert.equal(start().do(0, { type: 'rollRisk' }, dice(3)).p(0).money, 10_000)
  assert.equal(start().do(0, { type: 'rollRisk' }, dice(6)).p(0).money, 10_700)
})

test('nach dem Sieg über die Figur gibt es auf der Insel eine grüne Karte', () => {
  const m = new Match().set(0, { node: 'nhill-1' })
  delete m.state.figures['pirates-1']
  m.top('1a')
  m.do(0, { type: 'rollMove' }, dice(1))
  assert.equal(m.p(0).goods.diamond, 2)
})

/** Platz 0 kommt auf souan-2 an, wo Platz 1 steht. */
function meet(mine: number[], theirs: number[], options: { variants?: object; seats?: number } = {}) {
  const m = new Match(options.seats ?? 2, options.variants)
  const used = hand([...mine, ...theirs])
  m.set(0, { node: 'souan-1', hand: used.slice(0, mine.length), goods: { ivory: 2 } })
  m.set(1, { node: 'souan-2', hand: used.slice(mine.length), goods: { diamond: 5 }, money: 3_000 })
  m.top('1a')
  return m.do(0, { type: 'rollMove' }, dice(1))
}

test('Zweikampf: überbieten durch Ergänzen, Sieger erhält seinen Preis, Karten werden abgelegt', () => {
  const m = meet([2, 2, 2], [4, 4, 1])
  assert.deepEqual(legalActions(m.state, 0), [{ type: 'challenge', seat: 1 }, { type: 'skipChallenge' }])
  m.do(0, { type: 'challenge', seat: 1 })
  m.illegal(0, { type: 'choosePrize', prize: 'pearl' })
  m.illegal(1, { type: 'choosePrize', prize: 'ivory' })
  m.do(0, { type: 'choosePrize', prize: 'diamond' }).do(1, { type: 'choosePrize', prize: 'ivory' })
  const [a, b, c] = m.p(0).hand
  m.illegal(0, { type: 'giveUp' })
  m.do(0, { type: 'raise', cards: [a!, b!] })
  const theirs = m.p(1).hand
  m.illegal(1, { type: 'raise', cards: [theirs[2]!] })
  m.illegal(1, { type: 'raise', cards: [theirs[0]!, theirs[2]!] })
  m.do(1, { type: 'raise', cards: theirs.slice(0, 2) })
  assertConserved(m.state)
  m.do(0, { type: 'raise', cards: [c!] })
  assert.ok(m.has('duelWon'), 'Platz 1 kann den Drilling nicht mehr überbieten')
  assert.deepEqual([m.p(0).goods, m.p(1).goods], [goods({ ivory: 2, diamond: 5 }), goods()])
  assert.deepEqual([m.p(0).hand, m.p(1).hand], [[], [theirs[2]]])
  assert.ok(!m.has('drew'))
  assert.equal(m.state.phase.seat, 1)
  assertConserved(m.state)
})

test('Zweikampf: einzelne Karte eröffnet (R5), Aufgeben gibt dem anderen den Preis', () => {
  const m = meet([5], [6, 1])
  m.do(0, { type: 'challenge', seat: 1 }).do(0, { type: 'choosePrize', prize: 'money' }).do(1, { type: 'choosePrize', prize: 'money' })
  m.do(0, { type: 'raise', cards: m.p(0).hand })
  m.do(1, { type: 'giveUp' })
  assert.deepEqual([m.p(0).money, m.p(1).money, m.p(1).hand.length], [13_000, 0, 2])
})

test('Zweikampf: bei Gleichstand gewinnt, wer zuerst gelegt hat', () => {
  const m = meet([6], [6])
  m.do(0, { type: 'challenge', seat: 1 }).do(0, { type: 'choosePrize', prize: 'money' }).do(1, { type: 'choosePrize', prize: 'money' })
  m.do(0, { type: 'raise', cards: m.p(0).hand })
  assert.ok(m.has('duelWon') && m.p(0).money === 13_000)
})

test('keine Herausforderung ohne Karten, in Häfen oder bei besitzlosem Gegner, R11', () => {
  assert.equal(meet([], [3]).has('drew'), true)
  const city = new Match().set(0, { node: 'home-3', hand: hand([3]) }).do(0, { type: 'rollMove' }, dice(1))
  assert.equal(city.state.phase.type, 'port')
  const poor = new Match()
  poor.top('1a')
  poor.set(0, { node: 'souan-1', hand: hand([3]) }).set(1, { node: 'souan-2', money: 0 }).do(0, { type: 'rollMove' }, dice(1))
  assert.ok(poor.has('drew'))
  const broke = new Match()
  broke.set(0, { node: 'souan-1', hand: hand([3]), money: 0 }).set(1, { node: 'souan-2' }).do(0, { type: 'rollMove' }, dice(1))
  broke.do(0, { type: 'challenge', seat: 1 }).do(0, { type: 'choosePrize', prize: 'money' })
  assert.equal(broke.state.phase.type, 'duel', 'nur der Preis des Verteidigers entfällt')
})

test('Schatz und Gegner am selben Ort: erst nehmen, dann fordern, keine Karte, R6', () => {
  const m = new Match()
  m.state.treasures['souan-2'] = { money: 500, goods: goods(), trophies: [] }
  m.set(0, { node: 'souan-1', hand: hand([3]) }).set(1, { node: 'souan-2' }).do(0, { type: 'rollMove' }, dice(1))
  assert.equal(m.p(0).money, 10_500)
  assert.equal(m.state.phase.type, 'challenge')
  m.do(0, { type: 'skipChallenge' })
  assert.ok(!m.has('drew'))
})

test('Variante beidseitige Herausforderung: der Anwesende darf nach dem Verzicht fordern', () => {
  const variants = { mutualChallenge: true }
  const m = meet([1], [5], { variants }).do(0, { type: 'skipChallenge' })
  assert.deepEqual([m.state.phase.type, m.state.phase.seat], ['counter', 1])
  m.do(1, { type: 'challenge', seat: 0 }).do(1, { type: 'choosePrize', prize: 'ivory' }).do(0, { type: 'choosePrize', prize: 'diamond' })
  assert.equal(m.state.phase.seat, 1, 'wer fordert, legt zuerst')
  m.do(1, { type: 'raise', cards: m.p(1).hand })
  assert.equal(m.p(1).goods.ivory, 2)
  assert.ok(meet([1], [5], { variants }).do(0, { type: 'skipChallenge' }).do(1, { type: 'skipChallenge' }).has('drew'))
})

test('Kaufen: nur Waren der Stadt, begrenzt durch Geld und Vorrat', () => {
  const m = new Match().set(0, { node: 'nhill-5', money: 200_000 }).set(1, { goods: { ivory: SUPPLY - 7 - 30 } }).do(0, { type: 'rollMove' }, dice(1))
  assert.deepEqual(legalActions(m.state, 0)[0], { type: 'buy', good: 'ivory', price: 2_000, max: 30 })
  m.illegal(0, { type: 'buy', good: 'ivory', amount: 31 })
  m.illegal(0, { type: 'buy', good: 'diamond', amount: 1 })
  m.illegal(0, { type: 'sell', goods: goods({ ivory: 1 }) })
  m.illegal(0, { type: 'deposit', amount: 1 })
  m.do(0, { type: 'buy', good: 'ivory', amount: 30 })
  assert.deepEqual([m.p(0).money, m.p(0).goods.ivory], [140_000, 30])
  assertConserved(m.state)
})

test('Taubenkarten: je Besuch einmal eine Ware, die Karten bleiben auf der Hand', () => {
  const doves = hand([1, 2], true)
  const [plain] = hand([3], false)
  const m = new Match().set(0, { node: 'nhill-5', hand: [...doves, plain!] }).do(0, { type: 'rollMove' }, dice(1))
  m.illegal(0, { type: 'tellStories', cards: [plain!] })
  m.illegal(0, { type: 'tellStories', cards: [doves[0]!, doves[0]!] })
  m.do(0, { type: 'tellStories', cards: [doves[0]!] })
  m.illegal(0, { type: 'tellStories', cards: doves })
  m.do(0, { type: 'tellStories', cards: [doves[1]!] })
  assert.deepEqual([m.p(0).goods.ivory, m.p(0).hand.length], [2, 3])
})

test('Basra: verkaufen, hinterlegen, Trophäen, Sieg mit hinterlegtem Geld, R2', () => {
  const m = new Match().set(0, { node: 'home-3', vault: 700_000, goods: { diamond: 2, pearl: 1 }, trophies: ['giant'] })
  delete m.state.figures.giant
  m.do(0, { type: 'rollMove' }, dice(1)).do(0, { type: 'sell', goods: goods({ diamond: 2, pearl: 1 }) })
  assert.equal(m.p(0).money, 54_000)
  m.do(0, { type: 'deposit', amount: 54_000 })
  m.illegal(0, { type: 'deposit', amount: 1 })
  m.do(0, { type: 'withdraw', amount: 4_000 })
  m.illegal(0, { type: 'redeemTrophies', trophies: ['giant', 'giant'] })
  m.do(0, { type: 'redeemTrophies', trophies: ['giant'] })
  assert.deepEqual(m.state.phase, { type: 'over', seat: null, winner: 0 })
  m.illegal(0, { type: 'endTurn' })
})

test('Tausch im Hafen: Partner stimmt zu, höchstens drei Angebote je Besuch', () => {
  const m = new Match().set(0, { node: 'home-3', goods: { pearl: 3 } }).set(1, { goods: { ivory: 2 } }).do(0, { type: 'rollMove' }, dice(1))
  const none = { money: 0, goods: goods() }
  const give = { money: 0, goods: goods({ pearl: 3 }) }
  const want = { money: 100, goods: goods({ ivory: 1 }) }
  m.illegal(0, { type: 'offerTrade', seat: 1, give, want: none })
  m.illegal(0, { type: 'offerTrade', seat: 1, give, want: { money: 0, goods: goods({ ivory: 3 }) } })
  m.illegal(0, { type: 'offerTrade', seat: 0, give, want })
  m.do(0, { type: 'offerTrade', seat: 1, give, want })
  m.illegal(0, { type: 'answerTrade', accept: true })
  m.do(1, { type: 'answerTrade', accept: true })
  assert.deepEqual([m.p(0).goods, m.p(1).goods], [goods({ ivory: 1 }), goods({ pearl: 3, ivory: 1 })])
  assert.deepEqual([m.p(0).money, m.p(1).money], [10_100, 9_900])
  const again = { money: 1, goods: goods() }
  for (let i = 0; i < 2; i++) m.do(0, { type: 'offerTrade', seat: 1, give: again, want: again }).do(1, { type: 'answerTrade', accept: false })
  m.illegal(0, { type: 'offerTrade', seat: 1, give: again, want: again })
})

test('Spieler entfernen: Besitz bleibt liegen, die Partie läuft weiter', () => {
  const m = new Match(3).set(0, { node: 'souan-1', goods: { ivory: 2 }, hand: hand([3]) })
  const { state } = removePlayer(m.state, 0, () => 0)
  assert.equal(state.phase.seat, 1)
  assert.deepEqual(state.treasures['souan-1'], { money: 10_000, goods: goods({ ivory: 2 }), trophies: [] })
  assertConserved(state)
  assert.deepEqual(removePlayer(state, 1, () => 0).state.phase, { type: 'over', seat: null, winner: null })
})

test('Spieler mitten im Zweikampf oder Tausch entfernen', () => {
  const m = meet([2, 2], [4, 4], { seats: 3 })
  m.do(0, { type: 'challenge', seat: 1 }).do(0, { type: 'choosePrize', prize: 'money' }).do(1, { type: 'choosePrize', prize: 'money' })
  m.do(0, { type: 'raise', cards: m.p(0).hand })
  const duel = removePlayer(m.state, 1, () => 0).state
  assert.equal(duel.players[0]!.hand.length, 2, 'eigene Karten kommen zurück')
  assert.equal(duel.phase.seat, 2)
  assertConserved(duel)

  const t = new Match(3).set(0, { node: 'home-3' }).do(0, { type: 'rollMove' }, dice(1))
  const one = { money: 1, goods: goods() }
  t.do(0, { type: 'offerTrade', seat: 1, give: one, want: one })
  const trade = removePlayer(t.state, 1, () => 0).state
  assert.deepEqual([trade.phase.type, trade.phase.seat], ['port', 0])
})
