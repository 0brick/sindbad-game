import assert from 'node:assert/strict'
import { test } from 'node:test'
import { cards, cardTypes } from '../src/rules/index.ts'
import { assertConserved, dice, goods, hand, Match } from './helpers.ts'

/** Platz 0 zieht auf einer grünen beziehungsweise gelben Insel die gewünschte Karte. */
function draw(type: string, prepare: (m: Match) => void = () => {}, variants = {}) {
  const m = new Match(2, variants)
  prepare(m)
  const yellow = /^(6|7|1[5-9]|20)/.test(type)
  m.set(0, { node: yellow ? 'home-1' : 'souan-1' })
  const card = m.top(type)
  m.do(0, { type: 'rollMove' }, dice(1))
  assert.deepEqual(m.events.find((e) => e.type === 'moved')?.path, [yellow ? 'home-2' : 'souan-2'])
  return { m, card }
}
const kept = (m: Match, card: number) => m.p(0).hand.includes(card)

const covered = new Set<string>()
const cardTest = (types: string[], name: string, run: () => void) => {
  for (const type of types) covered.add(type)
  test(`Karte ${types.join(', ')}: ${name}`, run)
}

cardTest(['1a', '1b', '1c', '1d', '1e'], 'erhalten und auf die Hand', () => {
  const want = { '1a': { diamond: 1 }, '1b': { ivory: 2 }, '1c': { ambergris: 1 }, '1d': { pearl: 5 }, '1e': {} }
  for (const [type, gain] of Object.entries(want)) {
    const { m, card } = draw(type)
    assert.deepEqual(m.p(0).goods, goods(gain))
    assert.equal(m.p(0).money, type === '1e' ? 40_000 : 10_000)
    assert.ok(kept(m, card))
    assert.equal(m.state.phase.seat, 1)
    assertConserved(m.state)
  }
})

test('Vorrat leer: man bekommt nur, was noch da ist', () => {
  const { m } = draw('1d', (x) => x.set(1, { goods: { pearl: 64 } }))
  assert.equal(m.p(0).goods.pearl, 2)
  assertConserved(m.state)
})

cardTest(['2'], 'alle Karten verlieren, Rettung ab 2 oder mit Pärchen, R14', () => {
  const cardsInHand = hand([1, 1, 5])
  const lost = draw('2', (m) => m.set(0, { hand: cardsInHand }))
  lost.m.do(0, { type: 'rollRisk' }, dice(1))
  assert.deepEqual(lost.m.p(0).hand, [lost.card], 'die gezogene Karte zählt nicht mit')
  const saved = draw('2', (m) => m.set(0, { hand: cardsInHand }))
  saved.m.do(0, { type: 'rollRisk' }, dice(2))
  assert.equal(saved.m.p(0).hand.length, 4)
  const played = draw('2', (m) => m.set(0, { hand: cardsInHand }))
  played.m.illegal(0, { type: 'playCombination', cards: [cardsInHand[2]!] })
  played.m.do(0, { type: 'playCombination', cards: cardsInHand.slice(0, 2) })
  assert.deepEqual(played.m.p(0).hand, [cardsInHand[2], played.card])
  assert.ok(kept(draw('2').m, draw('2').card), 'ohne Handkarten geschieht nichts')
})

cardTest(['3'], 'nur Taubenkarten verlieren', () => {
  const doves = hand([1, 2], true)
  const plain = hand([4], false)
  const { m, card } = draw('3', (x) => x.set(0, { hand: [...doves, ...plain] }))
  assert.deepEqual(m.p(0).hand, [...plain, card])
})

cardTest(['4'], 'eine Runde aussetzen', () => {
  const { m } = draw('4')
  m.do(1, { type: 'rollMove' }, dice(1)).do(1, { type: 'chooseRoute', node: 'nhill-1' })
  while (m.state.phase.seat === 1 && m.state.phase.type !== 'turn') m.do(1, { type: 'declineCard' })
  assert.equal(m.state.phase.seat, 1)
  assert.ok(m.has('skipped'))
  assert.equal(m.p(0).skip, 0)
})

cardTest(['5'], 'sofort noch einmal am Zug', () => {
  const { m, card } = draw('5')
  assert.deepEqual(m.state.phase, { type: 'turn', seat: 0 })
  assert.equal(m.state.turnNo, 2)
  assert.ok(kept(m, card))
})

cardTest(['6', '7'], 'tauschen, soweit vorrätig', () => {
  const a = draw('6', (m) => m.set(0, { goods: { pearl: 5 } }).set(1, { goods: { diamond: 77 } })).m
  assert.deepEqual(a.p(0).goods, goods({ pearl: 2, diamond: 3 }))
  assertConserved(a.state)
  const b = draw('7', (m) => m.set(0, { goods: { diamond: 4 } })).m
  assert.deepEqual(b.p(0).goods, goods({ pearl: 4 }))
})

cardTest(['8', '9'], 'zur nächsten Feluke davor oder dahinter, R7', () => {
  const ahead = draw('8', (m) => m.set(1, { node: 'souan-6' })).m
  assert.equal(ahead.p(0).node, 'souan-6')
  assert.equal(draw('9', (m) => m.set(1, { node: 'souan-1' })).m.p(0).node, 'souan-1')
  assert.equal(draw('8', (m) => m.set(1, { node: 'nhill-1' })).m.p(0).node, 'souan-2', 'nicht durch Basra hindurch')
  assert.equal(draw('8').m.p(0).node, 'basra', 'Basra selbst ist erreichbar')
  assert.equal(draw('9', (m) => m.set(1, { node: 'home-3' })).m.p(0).node, 'souan-2')
  assert.equal(draw('8', (m) => m.set(1, { node: 'pirates-cave' })).m.p(0).node, 'souan-2', 'Höhlen zählen nicht')
})

test('Karte 8 bei Gleichstand: der Spieler wählt, R7', () => {
  const m = new Match(3)
  m.set(0, { node: 'souan-3' }).set(1, { node: 'souan-5' }).set(2, { node: 'ayr-4' })
  m.top('8')
  m.do(0, { type: 'rollMove' }, dice(1))
  assert.deepEqual(m.state.phase, { type: 'target', seat: 0, options: ['souan-5', 'ayr-4'] })
  m.illegal(0, { type: 'chooseTarget', node: 'basra' })
  m.do(0, { type: 'chooseTarget', node: 'ayr-4' })
  assert.equal(m.p(0).node, 'ayr-4')
})

cardTest(['10', '11'], 'in die Höhle ziehen und alles nehmen', () => {
  assert.deepEqual(draw('10').m.p(0).goods, goods({ pearl: 14 }))
  const { m } = draw('11')
  assert.deepEqual(m.p(0).goods, goods({ ivory: 7 }))
  assert.equal(m.p(0).node, 'pirates-cave')
  assert.equal(m.state.phase.seat, 1)
})

cardTest(['12', '13'], 'in die Stadt ziehen und Geld erhalten', () => {
  for (const [type, city, money] of [['12', 'nhill', 30_000], ['13', 'souan', 40_000]] as const) {
    const { m } = draw(type)
    assert.equal(m.p(0).money, money)
    assert.equal(m.state.phase.type, 'port')
    assert.equal(m.p(0).node, city)
  }
})

cardTest(['14a', '14b'], 'Waren an die Höhle der Piraten, Rettung ab 3 oder Pärchen 3, R10', () => {
  const all = { pearl: 1, diamond: 2, ivory: 3, ambergris: 4 }
  const a = draw('14a', (m) => m.set(0, { goods: all })).m.do(0, { type: 'rollRisk' }, dice(2))
  assert.deepEqual(a.p(0).goods, goods({ ivory: 3, ambergris: 4 }))
  assert.deepEqual(a.state.treasures['pirates-cave']!.goods, goods({ pearl: 1, diamond: 2, ivory: 7 }))
  const b = draw('14b', (m) => m.set(0, { goods: all })).m.do(0, { type: 'rollRisk' }, dice(3))
  assert.deepEqual(b.p(0).goods, goods(all))
  const pairs = [...hand([2, 2]), ...hand([3, 3])]
  const c = draw('14b', (m) => m.set(0, { goods: all, hand: pairs })).m
  c.illegal(0, { type: 'playCombination', cards: pairs.slice(0, 2) })
  c.do(0, { type: 'playCombination', cards: pairs.slice(2) })
  assert.deepEqual(c.p(0).goods, goods(all))
  const none = draw('14a', (m) => m.set(0, { goods: { ivory: 3 } }))
  assert.ok(none.m.has('noEffect') && kept(none.m, none.card))
})

cardTest(['15a', '15b', '15c', '15d', '15e', '15f'], 'Waren bleiben am Standort, der Nächste nimmt sie', () => {
  const all = goods({ pearl: 1, diamond: 2, ivory: 3, ambergris: 4 })
  const lost = {
    '15a': { ivory: 3 }, '15b': { pearl: 1, diamond: 2 }, '15c': { ambergris: 4, ivory: 3 },
    '15d': { pearl: 1 }, '15e': { ambergris: 4 }, '15f': { diamond: 2 },
  }
  for (const [type, some] of Object.entries(lost)) {
    const { m, card } = draw(type, (x) => x.set(0, { goods: all }).set(1, { node: 'home-1' }))
    assert.deepEqual(m.state.treasures['home-2']!.goods, goods(some))
    assert.ok(!kept(m, card) && m.state.discards.yellow.includes(card))
    m.do(1, { type: 'rollMove' }, dice(1))
    assert.deepEqual(m.p(1).goods, goods(some))
    assert.ok(!m.has('drew'), 'keine Karte beim Fund eines Schatzes')
    assertConserved(m.state)
  }
})

cardTest(['16a', '16b', '16c', '16d', '16e', '16f'], 'an die Höhle der Diebe, Rettung nur ab Drilling, R3', () => {
  const all = goods({ pearl: 1, diamond: 2, ivory: 3, ambergris: 4 })
  const lost = {
    '16a': { ambergris: 4, ivory: 3 }, '16b': { diamond: 2 }, '16c': {}, '16d': { ivory: 3 }, '16e': { pearl: 1 }, '16f': { ambergris: 4 },
  }
  for (const [type, some] of Object.entries(lost)) {
    const { m } = draw(type, (x) => x.set(0, { goods: all, vault: 500 }))
    const cave = m.state.treasures['thieves-cave']!
    assert.deepEqual(cave.goods, goods({ ...some, pearl: 14 + ('pearl' in some ? 1 : 0) }))
    assert.equal(cave.money, type === '16c' ? 10_000 : 0)
    assert.equal(m.p(0).vault, 500)
  }
  const triple = hand([1, 1, 1])
  const { m } = draw('16b', (x) => x.set(0, { goods: all, hand: triple }))
  m.illegal(0, { type: 'rollRisk' })
  m.illegal(0, { type: 'playCombination', cards: triple.slice(0, 2) })
  m.do(0, { type: 'playCombination', cards: triple })
  assert.equal(m.p(0).goods.diamond, 2)
})

test('Karte 16: wer in der Höhle der Diebe steht, bekommt die Beute sofort, zuerst der Frühere', () => {
  const m = new Match(3)
  m.set(0, { node: 'home-1', goods: { diamond: 2 } }).set(1, { node: 'thieves-cave', arrival: 9 }).set(2, { node: 'thieves-cave', arrival: 5 })
  delete m.state.treasures['thieves-cave']
  m.state.supply.pearl += 14
  m.top('16b')
  m.do(0, { type: 'rollMove' }, dice(1))
  assert.equal(m.p(2).goods.diamond, 2)
  assert.equal(m.p(1).goods.diamond, 0)
})

cardTest(['17', '18'], 'gegen Geld in die Höhle, ohne genug Geld automatisch abgelehnt', () => {
  for (const [type, cost, cave] of [['17', 40_000, 'pirates-cave'], ['18', 50_000, 'thieves-cave']] as const) {
    const { m } = draw(type, (x) => x.set(0, { money: cost + 1 }))
    m.do(0, { type: 'acceptCard' })
    assert.equal(m.p(0).money, 1)
    assert.equal(m.p(0).node, cave)
    assert.ok(draw(type, (x) => x.set(0, { money: cost - 1 })).m.has('declined'))
  }
})

cardTest(['19a', '19b'], 'Glücksspiel um die abgebildeten Waren', () => {
  const start = () => {
    const { m } = draw('19a', (x) => x.set(0, { goods: { pearl: 6, ivory: 2 } }))
    m.do(0, { type: 'acceptCard' })
    m.illegal(0, { type: 'stake', goods: goods() })
    m.illegal(0, { type: 'stake', goods: goods({ ivory: 1 }) })
    m.illegal(0, { type: 'stake', goods: goods({ pearl: 7 }) })
    m.illegal(0, { type: 'declineCard' })
    return m
  }
  assert.equal(start().do(0, { type: 'stake', goods: goods({ pearl: 4 }) }, dice(3)).p(0).goods.pearl, 2)
  assert.equal(start().do(0, { type: 'stake', goods: goods({ pearl: 4 }) }, dice(4)).p(0).goods.pearl, 10)
  const b = draw('19b', (x) => x.set(0, { goods: { ivory: 2 } })).m.do(0, { type: 'acceptCard' })
  assert.equal(b.do(0, { type: 'stake', goods: goods({ ivory: 2 }) }, dice(6)).p(0).goods.ivory, 4)
})

cardTest(['20a', '20b', '20c', '20d', '20e'], 'beim Händler verkaufen', () => {
  const income = { '20a': 48_000, '20b': 8_000, '20c': 40_000, '20d': 16_000, '20e': 32_000 }
  for (const [type, money] of Object.entries(income)) {
    const { m } = draw(type, (x) => x.set(0, { goods: { pearl: 1, diamond: 1, ivory: 1, ambergris: 1 } }))
    m.do(0, { type: 'acceptCard' })
    const good = { '20b': 'pearl', '20c': 'diamond', '20d': 'ivory', '20e': 'ambergris' }[type]
    if (good) m.illegal(0, { type: 'sell', goods: goods({ [good === 'pearl' ? 'ivory' : 'pearl']: 1 }) })
    m.do(0, { type: 'sell', goods: good ? goods({ [good]: 1 }) : goods({ pearl: 1, diamond: 1, ivory: 1, ambergris: 1 }) })
    assert.equal(m.p(0).money, 10_000 + money)
    assert.equal(m.state.phase.seat, 1, 'nichts mehr zu verkaufen, der Zug endet von selbst')
    assertConserved(m.state)
  }
})

const perils = cardTypes.filter((t) => t.effect.do === 'peril')
cardTest(perils.map((t) => t.type), 'Lebensgefahr mit den Werten der Anleitung', () => {
  const pairs = { '21a': 5, '21b': 5, '21c': 4, '21d': 4, '21e': 5, '21f': 2, '21g': 3, '21h': 4 } as Record<string, number>
  const rolls = { ...pairs, '21f': 3 } as Record<string, number>
  for (const { type, effect } of perils) {
    assert.ok(effect.do === 'peril')
    const start = (values: number[] = []) => {
      const x = draw(type, (m) => m.set(0, { hand: hand(values, false) }))
      x.m.do(0, { type: 'acceptCard' })
      return x
    }
    const won = start()
    won.m.do(0, { type: 'rollRisk' }, dice(rolls[type]!))
    assert.deepEqual(won.m.p(0).goods, goods(effect.goods), type)
    const nothing = start()
    nothing.m.do(0, { type: 'rollRisk' }, dice(rolls[type]! - 1))
    assert.deepEqual(nothing.m.p(0).goods, goods())
    assert.ok(kept(nothing.m, nothing.card) && !nothing.m.p(0).dead)
    const pair = start([pairs[type]!, pairs[type]!])
    pair.m.do(0, { type: 'playCombination', cards: pair.m.p(0).hand })
    assert.deepEqual(pair.m.p(0).goods, goods(effect.goods))
    const low = start([pairs[type]! - 1, pairs[type]! - 1])
    low.m.illegal(0, { type: 'playCombination', cards: low.m.p(0).hand })
  }
})

test('Tod: alles weg, Besitz bleibt liegen, Neustart in Basra, R1', () => {
  const { m, card } = draw('21a', (x) => x.set(0, { money: 7_000, vault: 90_000, goods: { diamond: 3 }, trophies: ['giant'], hand: hand([2]) }))
  delete m.state.figures.giant
  m.do(0, { type: 'acceptCard' }).do(0, { type: 'rollRisk' }, dice(1))
  assert.deepEqual(m.state.treasures['souan-2'], { money: 7_000, goods: goods({ diamond: 3 }), trophies: ['giant'] })
  assert.ok(m.p(0).dead && m.p(0).vault === 0 && m.p(0).hand.length === 0)
  assert.ok(m.state.discards.green.includes(card))
  assertConserved(m.state)
  m.set(1, { node: 'nhill-5' }).do(1, { type: 'rollMove' }, dice(1)).do(1, { type: 'endTurn' })
  assert.deepEqual([m.p(0).node, m.p(0).money, m.p(0).dead], ['basra', 10_000, false])
  assert.deepEqual(m.state.phase, { type: 'turn', seat: 0 })
})

test('Variante strenge Abenteuer: Karte nur bei Erfolg', () => {
  const fail = draw('21h', () => {}, { strictAdventures: true })
  fail.m.do(0, { type: 'acceptCard' }).do(0, { type: 'rollRisk' }, dice(3))
  assert.ok(!kept(fail.m, fail.card))
  const win = draw('21h', () => {}, { strictAdventures: true })
  win.m.do(0, { type: 'acceptCard' }).do(0, { type: 'rollRisk' }, dice(4))
  assert.ok(kept(win.m, win.card))
})

test('Ablehnen legt die Karte ab', () => {
  const { m, card } = draw('21a')
  m.do(0, { type: 'declineCard' })
  assert.ok(m.state.discards.green.includes(card) && !kept(m, card))
})

test('Leerer Stapel: Ablage wird gemischt, sonst entfällt die Karte, R8', () => {
  const m = new Match()
  const all = m.state.decks.green
  m.state.decks.green = []
  m.state.discards.green = all
  m.set(0, { node: 'souan-1' }).do(0, { type: 'rollMove' }, (() => { let first = true; return (n: number) => (first ? ((first = false), 0) : n - 1) })())
  assert.ok(m.has('reshuffled') && m.has('drew'))
  const empty = new Match()
  empty.set(1, { hand: empty.state.decks.green }).set(0, { node: 'souan-1' }).do(0, { type: 'rollMove' }, dice(1))
  assert.ok(!empty.has('drew'))
  assert.equal(empty.state.phase.seat, 1)
})

test('alle Kartentypen sind abgedeckt', () => {
  assert.deepEqual([...covered].sort(), cardTypes.map((t) => t.type).sort())
  assert.equal(cards.length, 90)
})
