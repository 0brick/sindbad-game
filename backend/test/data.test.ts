import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'
import { readFileSync } from 'node:fs'
import { test } from 'node:test'
import { board, cards, cardTypes, deck, comboChoices, comboOf, compareCombos, figures, type NodeKind } from '../src/rules/index.ts'
import { hand } from './helpers.ts'

const ofKind = (kind: NodeKind) => Object.keys(board).filter((id) => board[id]!.kind === kind)

test('60 grüne und 42 gelbe Karten im Stapel, 15 Tauben, jeder Wert zehnmal', () => {
  const green = deck.filter((c) => c.color === 'green')
  assert.equal(green.length, 60)
  assert.equal(deck.length - green.length, 42)
  assert.ok(cards.every((c, i) => c.id === i))
  assert.equal(deck.filter((c) => c.dove).length, 15)
  for (let v = 1; v <= 6; v++) assert.equal(green.filter((c) => c.value === v).length, 10)
  assert.ok(new Set(green.filter((c) => c.dove).map((c) => c.value)).size === 6)
  assert.ok(cards.every((c) => !c.dove || !cardTypes.find((t) => t.type === c.type)!.optional))
})

test('Kennungen gespeicherter Partien behalten ihre Bedeutung', () => {
  const digest = (from: number, to: number) => createHash('sha256').update(JSON.stringify(cards.slice(from, to))).digest('hex').slice(0, 16)
  assert.equal(digest(0, 90), '48a52cc18daaa31a')
  assert.equal(digest(90, 119), '37b6ea29f5f148e6')
  assert.equal(cards.length, 119)
  assert.ok(cardTypes.every((t) => deck.some((c) => c.type === t.type)), 'jeder Typ liegt in neuen Stapeln')
})

test('jeder Kartentyp hat ein Bild, und das Fragezeichen stimmt überein', () => {
  const manifest = JSON.parse(readFileSync(new URL('../../assets/images/manifest.json', import.meta.url), 'utf8'))
  const images = Object.entries<{ typ?: string; ablehnbar?: boolean }>(manifest).filter(([id]) => /^karten\/(gruen|gelb)\//.test(id))
  const want = cardTypes.flatMap((t) => [...(t.green || t.added?.green ? [`gruen ${t.type}`] : []), ...(t.yellow || t.added?.yellow ? [`gelb ${t.type}`] : [])])
  assert.deepEqual(images.map(([id, i]) => `${id.split('/')[1]} ${i.typ}`).sort(), want.sort())
  for (const [, image] of images) {
    assert.equal(image.ablehnbar, cardTypes.find((t) => t.type === image.typ)!.optional ?? false, image.typ)
  }
})

test('Spielplan: Orte vollständig, drei Routen, jedes Feld führt nach Basra', () => {
  assert.equal(ofKind('monster').length, 4)
  assert.equal(ofKind('pirates').length, 4)
  assert.deepEqual(ofKind('city').sort(), ['ayr', 'basra', 'bur', 'nhill', 'souan'])
  assert.deepEqual(ofKind('cave').sort(), ['pirates-cave', 'thieves-cave'])
  assert.deepEqual(Object.values(figures).sort(), [...ofKind('monster'), ...ofKind('pirates')].sort())
  assert.equal(board.basra!.next.length, 3)
  for (const [id, { next }] of Object.entries(board)) {
    assert.ok(next.length > 0 && next.every((n) => board[n]), id)
    assert.ok(next.every((n) => board[n]!.kind !== 'cave'), 'Höhlen erreicht man nur durch Karten')
    const seen = new Set([id])
    for (const n of seen) for (const m of board[n]!.next) seen.add(m)
    assert.ok(seen.has('basra'), `${id} führt nicht nach Basra`)
  }
})

test('Kombinationen: Rangfolge und unerlaubte Zusammenstellungen', () => {
  const order = [[3], [6], [1, 1], [6, 6], [1, 1, 2, 2], [5, 5, 6, 6], [1, 1, 1], [1, 2, 3, 4], [3, 4, 5, 6], [1, 1, 1, 1], [6, 6, 6, 6]]
  for (let i = 1; i < order.length; i++) {
    assert.ok(compareCombos(comboOf(order[i]!)!, comboOf(order[i - 1]!)!) > 0, `${order[i]} > ${order[i - 1]}`)
  }
  assert.equal(comboOf([5, 2, 3, 4])!.kind, 'straight')
  for (const bad of [[], [1, 2], [1, 1, 2], [1, 2, 3], [1, 1, 1, 2], [1, 2, 4, 5], [1, 1, 1, 1, 1]]) assert.equal(comboOf(bad), null)
})

test('Kombinationsvorschläge nehmen Karten ohne Taube zuerst', () => {
  const [plain] = hand([3], false)
  const [dove] = hand([3], true)
  const singles = comboChoices([dove!, plain!]).filter((c) => c.combo.kind === 'single')
  assert.deepEqual(singles.map((c) => c.cards), [[plain]])
})
