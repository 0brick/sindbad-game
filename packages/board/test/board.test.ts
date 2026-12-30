import assert from 'node:assert/strict'
import { existsSync, readFileSync } from 'node:fs'
import { test } from 'node:test'
import { board, cards, figures } from '../../../backend/src/rules/index.ts'
import { cardLayers, dress, generate, original, position, render, renderCard, voyage, type Manifest, type Point, type World } from '../src/index.ts'
import { crosses, distance, inside } from '../src/geometry.ts'

const images = new URL('../../../assets/images/', import.meta.url)
const manifest: Manifest = JSON.parse(readFileSync(new URL('manifest.json', images), 'utf8'))
const href = (file: string) => `/images/${file}`
const worlds: [string, World][] = [
  ['Original', original],
  ...Array.from({ length: 12 }, (_, i): [string, World] => [`Startwert ${i}`, generate(i)]),
  ...Array.from({ length: 6 }, (_, i): [string, World] => [`quadratisch ${i}`, generate(i, { width: 1000, height: 1000 })]),
]

function reach(world: World, start: string) {
  const seen = new Set([start])
  for (const id of seen) for (const n of world.nodes[id]!.next) seen.add(n)
  return seen
}

test('jeder Plan hält die Bauregeln ein', () => {
  for (const [name, world] of worlds) {
    const ids = Object.keys(world.nodes), of = (kind: string) => ids.filter((id) => world.nodes[id]!.kind === kind).sort()
    assert.deepEqual(of('city'), ['ayr', 'basra', 'bur', 'nhill', 'souan'], name)
    assert.deepEqual(of('cave'), ['pirates-cave', 'thieves-cave'], name)
    assert.deepEqual(Object.values(world.figures).sort(), [...of('monster'), ...of('pirates')].sort(), name)
    assert.equal(of('monster').length, 4, name)
    assert.equal(of('pirates').length, 4, name)
    const open = reach(world, 'basra')
    for (const id of ids) {
      const { next, kind } = world.nodes[id]!
      assert.ok(next.length > 0 && next.every((n) => world.nodes[n] && world.nodes[n]!.kind !== 'cave'), `${name}: ${id}`)
      assert.equal(new Set(next).size, next.length, `${name}: doppelter Weg ab ${id}`)
      assert.ok(reach(world, id).has('basra'), `${name}: ${id} führt nicht nach Basra`)
      assert.equal(open.has(id), kind !== 'cave', `${name}: ${id} von Basra aus`)
    }
  }
})

test('erfundene Wege kreuzen sich nicht, Felder halten Abstand', () => {
  for (const [name, { nodes }] of worlds.slice(1)) {
    const at = (id: string): Point => [nodes[id]!.x, nodes[id]!.y], ids = Object.keys(nodes)
    const lines = ids.flatMap((a) => nodes[a]!.next.map((b) => [a, b] as const))
    for (const [a, b] of lines) for (const [c, d] of lines) {
      if (new Set([a, b, c, d]).size === 4) assert.ok(!crosses(at(a), at(b), at(c), at(d)), `${name}: ${a}–${b} kreuzt ${c}–${d}`)
    }
    for (const a of ids) for (const b of ids) if (a < b) assert.ok(distance(at(a), at(b)) > 55, `${name}: ${a} zu nah an ${b}`)
  }
})

test('gleicher Startwert ergibt den gleichen Plan, ein anderer einen anderen', () => {
  assert.deepEqual(generate('runde 7'), generate('runde 7'))
  assert.notDeepEqual(generate('runde 7'), generate('runde 8'))
  assert.deepEqual(dress(original, 1), dress(original, 1))
})

test('Felder liegen im Wasser, Schmuck auf dem passenden Grund, alle Bilder gibt es', () => {
  for (const [name, world] of [...worlds.slice(0, 7), ['Backend', { width: 1000, height: 700, nodes: board, figures }] as [string, World]]) {
    const plan = dress(world, 3), wet = (p: Point) => !inside(p, plan.desert) && !inside(p, plan.jungle)
    if (!world.land) for (const [id, n] of Object.entries(plan.nodes)) if (n.kind !== 'city') assert.ok(wet([n.x, n.y]), `${name}: ${id} liegt an Land`)
    for (const s of plan.sprites) {
      const p: Point = [s.x, s.y]
      if (/schiff-|wal$|fische$|seefels/.test(s.asset)) assert.ok(wet(p), `${name}: ${s.asset} an Land`)
      if (/kaktus|karawane|zelte|oase|ruine|duene|klippe|palmen/.test(s.asset)) assert.ok(!wet(p), `${name}: ${s.asset} im Wasser`)
    }
    const svg = render(plan, { manifest, href, prices: { basra: { perle: 4000 } } })
    assert.doesNotMatch(svg, /NaN|undefined|Infinity/, name)
    for (const [, file] of svg.matchAll(/href="\/images\/([^"]+)"/g)) assert.ok(existsSync(new URL(file!, images)), `${name}: ${file} fehlt`)
    assert.deepEqual(JSON.parse(JSON.stringify(plan)), plan, `${name}: Plan ist kein reines JSON`)
  }
})

test('Fahrten und Positionen passen zum Bild, besiegte Figuren verschwinden', () => {
  const plan = dress(original, 1)
  assert.deepEqual(position(plan, 'spider-1'), [376, 544])
  assert.match(voyage(plan, ['basra', 'spider-1', 'spider-2']), /^M314 320L.*Q.*L376 544L.*Q.*L462 704$/)
  assert.equal([...render(plan, { manifest, href }).matchAll(/data-figure=/g)].length, 8)
  assert.equal([...render(plan, { manifest, href, figures: { spider: 'spider-4' } }).matchAll(/data-figure=/g)].length, 1)
})

test('Fremde Werte können kein Markup einschleusen', () => {
  const svg = render(dress(original, 1), { manifest, href: (f) => `"><script>${f}`, id: '"><script>' })
  assert.ok(!svg.includes('<script>'))
})

test('alle 90 Karten des Backends lassen sich zusammensetzen', () => {
  for (const card of cards) {
    const files = cardLayers(card, manifest).map((l) => l.file)
    assert.ok(files.every((f) => existsSync(new URL(f, images))), `${card.type}: ${files}`)
    assert.equal(files.some((f) => f.includes('/taube')), card.dove, card.type)
    assert.equal(files.some((f) => f.includes('/wert-')), card.color === 'green', card.type)
    assert.match(renderCard(card, manifest, href), /^<svg .*<\/svg>$/)
  }
  assert.throws(() => cardLayers({ ...cards[0]!, type: '99' }, manifest), /no artwork/)
})
