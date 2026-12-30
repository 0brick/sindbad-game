import { add, area, distance, inside, noise, outlines, smooth, toSegment, unit } from './geometry.ts'
import { random } from './random.ts'
import type { Figure, Plan, Point, Route, Sprite, World } from './types.ts'

interface Cell {
  p: Point
  ground: 'sea' | 'desert' | 'jungle'
  /** Abstand zu allem, was schon steht */
  room: number
  /** Abstände zum Planrand, zur Küste und zum nächsten Seeweg */
  edge: number
  shore: number
  route: number
}

/** Bildpunkte je Planeinheit in der Ausgabe */
export const PIXELS = 2
/** Halbmesser des Hafenbeckens bis zur Außenkante des roten Bogens, in Bildpunkten */
const QUAY = 90

const figureAsset: Record<Figure, string> = {
  'spider': 'spinne', 'giant': 'riese', 'genie': 'geist', 'serpent': 'seeschlange',
  'pirates-1': 'pirat', 'pirates-2': 'pirat', 'pirates-3': 'pirat', 'pirates-4': 'pirat',
}

/** Richtet einen Wegegraphen als Landkarte ein: Küste, Häfen, Inseln, Seewege und Schmuck. Gleicher Startwert, gleiches Bild. */
export function dress(world: World, seed: string | number): Plan {
  const r = random(`dress ${seed}`), { width, height, nodes } = world
  const at = (id: string): Point => [nodes[id]!.x, nodes[id]!.y]
  const ids = Object.keys(nodes), cities = ids.filter((id) => nodes[id]!.kind === 'city')
  const links = ids.flatMap((from) => nodes[from]!.next.map((to) => [from, to] as const))

  // Bildgröße aus dem Abstand der Felder: dicht besetzte Pläne bekommen kleinere Inseln
  const gaps = ids.filter((id) => nodes[id]!.kind !== 'city').map((id) => Math.min(...ids.filter((o) => o !== id && nodes[o]!.kind !== 'city').map((o) => distance(at(id), at(o))))).sort((a, b) => a - b)
  const scale = world.scale ?? Math.max(0.5, Math.min(1, (gaps[Math.floor(gaps.length / 4)] ?? 70) / 70))
  const u = scale / PIXELS

  // Städte: Richtung zum Meer und Mitte des Beckens
  const neighbours = (id: string) => links.flatMap(([a, b]) => (a === id ? [b] : b === id ? [a] : []))
  const sea: Record<string, Point> = {}, basins: Record<string, Point> = {}
  /** Fußpunkt der Häuser: hinter dem Becken, je nach Blickrichtung, aber nicht über den Planrand hinaus */
  const housesAt = (basin: Point, [sx, sy]: Point): Point => {
    const [x, y] = add(basin, [-sx * 142 * u, sy > 0.3 ? -34 * u : (-sy * 212 + (1 - Math.abs(sy)) * 62) * u])
    return [Math.max(118 * u, Math.min(width - 118 * u, x)), Math.max(170 * u, Math.min(height - 62 * u, y))]
  }
  const houses = (id: string) => housesAt(basins[id]!, sea[id]!)
  for (const id of cities) {
    // Ohne Vorgabe: die Seite, auf der die Häuser am wenigsten im Weg stehen
    const cost = (s: Point) => {
      const basin = add(at(id), s, -QUAY * u), h = add(housesAt(basin, s), [0, -60 * u])
      const near = ids.filter((o) => o !== id && Math.abs(nodes[o]!.x - h[0]) < 190 * u && Math.abs(nodes[o]!.y - h[1]) < 130 * u || distance(at(o), basin) < 170 * u * (nodes[o]!.kind === 'cave' ? 1.5 : 0.7)).length
      return near * 3 - neighbours(id).reduce((t, n) => t + dot(at(n), at(id), s) / distance(at(id), at(n)), 0) + (distance(h, add(basin, s, -150 * u)) > 120 * u ? 2 : 0)
    }
    sea[id] = nodes[id]!.sea ?? ([[0, 1], [1, 0], [-1, 0], [0, -1]] as Point[]).reduce((a, b) => (cost(b) < cost(a) ? b : a))
    basins[id] = add(at(id), sea[id]!, -QUAY * u)
  }

  const harbours: Record<string, Point> = {}
  const swing = links.map(() => r.between(-0.13, 0.13))
  const sail = ([from, to]: readonly [string, string], i: number): Route => {
    const a = at(from), b = at(to), d = distance(a, b), middle: Point = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]
    const bend = nodes[from]!.kind === 'city' && nodes[to]!.kind === 'city'
      ? add(add(middle, sea[from]!, d * 0.16), sea[to]!, d * 0.16)
      : add(middle, [-(b[1] - a[1]) / d, (b[0] - a[0]) / d], d * swing[i]!)
    const end = (id: string): Point => {
      const { kind } = nodes[id]!
      if (kind !== 'city') return add(at(id), unit(at(id), bend), (id in harbours ? 14 : kind === 'monster' ? 74 : kind === 'cave' ? 84 : 58) * u)
      // am Bogen: dorthin, wo der Weg herkommt, aber nicht über die Enden hinaus
      const c = basins[id]!, s = sea[id]!, w = unit(c, bend), side = Math.sign(s[0] * w[1] - s[1] * w[0]) || 1
      const angle = Math.min(1.1, Math.acos(Math.max(-1, Math.min(1, s[0] * w[0] + s[1] * w[1])))) * side
      return add(c, [s[0] * Math.cos(angle) - s[1] * Math.sin(angle), s[0] * Math.sin(angle) + s[1] * Math.cos(angle)], (QUAY + 10) * u)
    }
    return { from, to, start: end(from), bend, end: end(to) }
  }
  let routes = links.map(sail)
  const samples = routes.map((l) => Array.from({ length: 9 }, (_, i) => along(l, i / 8)))
  const toRoute = (p: Point) => Math.min(...samples.map((s) => Math.min(...s.slice(1).map((q, i) => toSegment(p, s[i]!, q)))))

  // Gelbe Häfen: Felder nahe am Rand der bekannten Welt, zu denen freies Land führt
  const toEdge = ([x, y]: Point): [number, Point] => ([[x, [-1, 0]], [width - x, [1, 0]], [y, [0, -1]], [height - y, [0, 1]]] as [number, Point][]).reduce((a, b) => (b[0] < a[0] ? b : a))
  for (const id of ids) {
    const n = nodes[id]!
    if (n.kind !== 'yellow') continue
    if (n.harbour || world.land) { if (n.harbour) harbours[id] = n.harbour; continue }
    const [d, inland] = toEdge(at(id)), tip = add(at(id), inland, d)
    const blocked = ids.some((o) => o !== id && toSegment(at(o), add(at(id), inland, 20), tip) < 62 * scale) || routes.some((l, i) => l.from !== id && l.to !== id && samples[i]!.some((p) => toSegment(p, add(at(id), inland, 20), tip) < 48 * scale))
    if (d < height * 0.24 && !blocked) harbours[id] = inland
  }
  routes = links.map(sail)
  const sheds = Object.entries(harbours).map(([id, inland]): [string, Point] => [id, add(at(id), inland, (inland[1] > 0.5 ? 104 : inland[1] < -0.5 ? 34 : 74) * u)])

  // Landhöhe: Rand, Städte, Häfen und Höhlen heben, Felder und Wege senken. Alles über 0 ist Land.
  const rough = noise(r), depth = noise(r)
  const height0 = (p: Point): number => {
    let h = 34 + 30 * depth(p) - toEdge([Math.max(0, Math.min(width, p[0])), Math.max(0, Math.min(height, p[1]))])[0]
    for (const id of cities) {
      const c = basins[id]!, back = add(c, sea[id]!, -60 * scale), [d, out] = toEdge(back)
      h = Math.max(h, 88 * scale - distance(p, back), d < 190 ? 84 * scale - toSegment(p, back, add(back, out, d)) : -99, 40 * scale - distance(p, add(houses(id), [0, -50 * u])))
    }
    for (const [id, inland] of Object.entries(harbours)) h = Math.max(h, 46 * scale - toSegment(p, add(at(id), inland, 56 * scale), add(at(id), inland, toEdge(at(id))[0] + 60)))
    h += 7 * rough(p)
    if (h <= 0) return h
    for (const id of cities) h = Math.min(h, distance(p, basins[id]!) - QUAY * u + (dot(p, basins[id]!, sea[id]!) < 0 ? 99 : 4))
    for (const id of ids) if (nodes[id]!.kind !== 'city') h = Math.min(h, id in harbours ? distance(p, at(id)) - 17 * scale : distance(p, at(id)) - (nodes[id]!.kind === 'cave' ? 66 : 47) * scale)
    return Math.min(h, toRoute(p) - 15 * scale)
  }
  const nhill = basins.nhill
  const wild = (p: Point) => (nhill ? Math.min(...cities.filter((c) => c !== 'nhill').map((c) => distance(p, basins[c]!))) - distance(p, nhill) + 14 * rough(p) : -1)
  const big = (rings: Point[][]) => rings.filter((ring) => Math.abs(area(ring)) > 900 * scale)
  const tidy = (ground: string) => world.land!.filter((l) => l.ground === ground).map((l) => smooth(smooth(smooth(l.outline.map(([x, y]): Point => [x < 0 ? -150 : x > width ? width + 150 : x, y < 0 ? -150 : y > height ? height + 150 : y]).map((p) => add(p, [2.5 * rough(p), 2.5 * rough([p[1], p[0]])]))))))
  const desert = world.land ? tidy('desert') : big(outlines(height0, width, height))
  const jungle = world.land ? tidy('jungle') : big(outlines((p) => Math.min(height0(p), wild(p)), width, height))
  const onLand = (p: Point) => inside(p, desert) || inside(p, jungle)
  const inJungle = (p: Point) => inside(p, jungle)

  // Felder
  const sprites: Sprite[] = []
  const put = (asset: string, p: Point, more: Partial<Sprite> = {}) => sprites.push({ asset: `spielplan/${asset}`, x: p[0], y: p[1], scale, ...more })
  const deck = (name: string, n: number) => { let rest: number[] = []; return () => `${name}-${(rest.length ? rest : (rest = r.shuffle(Array.from({ length: n }, (_, i) => i + 1)))).pop()}` }
  const green = deck('insel-gruen', 12), yellow = deck('insel-gelb', 6), harbour = deck('hafen-klein', 6), pirates = deck('insel-piraten', 4)
  const greens = r.shuffle(ids.filter((id) => nodes[id]!.kind === 'green')), volcanoes = greens.slice(0, Math.min(3, Math.floor(greens.length / 6)))
  const taken: [Point, number][] = []
  for (const id of ids) {
    const p = at(id), kind = nodes[id]!.kind
    taken.push([p, (kind === 'cave' ? 88 : kind === 'monster' ? 62 : 52) * scale])
    if (kind === 'green') {
      const v = volcanoes.indexOf(id)
      put(v < 0 ? green() : `insel-vulkan-${(v % 2) + 1}`, p)
      if (v >= 0) put('rauch', add(p, [0, -46 * u]))
    } else if (kind === 'yellow' && !(id in harbours)) put(yellow(), p)
    else if (kind === 'pirates') put(pirates(), p)
    else if (kind === 'monster') put(`insel-${figureAsset[(Object.keys(world.figures) as Figure[]).find((f) => world.figures[f] === id) ?? 'spider']}`, p)
    else if (kind === 'cave') put(id === 'thieves-cave' ? 'hoehle-diebe' : 'hoehle-piraten', p, { scale: scale * 0.82 })
  }
  for (const [id, p] of sheds) {
    put('steg', add(at(id), harbours[id]!, 22 * u), { turn: Math.round((Math.atan2(-harbours[id]![1], -harbours[id]![0]) * 180) / Math.PI) || 0 })
    put(harbour(), p)
    taken.push([p, 50 * scale])
  }
  for (const id of cities) {
    put(['basra', 'nhill', 'ayr', 'souan', 'bur'].includes(id) ? `stadt-${id}` : 'stadt-basra', houses(id))
    for (const [dx, dy] of [[-48, -10], [0, -10], [48, -10], [-48, -60], [0, -60], [48, -60]]) taken.push([add(houses(id), [dx! * scale, dy! * scale]), 42 * scale])
    taken.push([basins[id]!, 56 * scale])
  }

  // Schmuck an freien Stellen, die wichtigsten zuerst. `room` ist der Abstand zu allem, was schon steht.
  const shore = [...desert, ...jungle].flat().filter((_, i) => i % 3 === 0)
  const cells: Cell[] = []
  for (let y = 18; y < height - 12; y += 13) for (let x = 18; x < width - 12; x += 13) {
    const p: Point = [x + r.between(-5, 5), y + r.between(-5, 5)]
    const room = Math.min(...taken.map(([q, d]) => distance(p, q) - d))
    if (room <= 0) continue
    const toShore = shore.reduce((m, q) => Math.min(m, distance(p, q)), 999), ground = inJungle(p) ? 'jungle' : onLand(p) ? 'desert' : 'sea'
    cells.push({ p, room, ground, edge: toEdge(p)[0] - 6, shore: toShore, route: ground === 'sea' ? toRoute(p) : 999 })
  }
  const occupy = (p: Point, d: number) => { taken.push([p, d]); for (const c of cells) c.room = Math.min(c.room, distance(c.p, p) - d) }
  const settle = (asset: string, spots: Cell[], size: number) => {
    const c = spots.find((s) => s.room > size * scale && s.edge > size * scale)
    if (!c) return
    put(asset, c.p)
    occupy(c.p, size * scale)
  }

  // Preisschilder zuerst, damit neben jeder Stadt Platz bleibt
  const tags: Record<string, Point> = {}
  for (const id of cities) {
    const cost = (c: Cell) => distance(c.p, houses(id)) + (c.ground === 'sea' ? 130 : 0)
    const spots = cells.filter(({ p, room, route }) => p[0] > 66 * scale && p[0] < width - 66 * scale && p[1] > 34 * scale && p[1] < height - 56 * scale && room > 30 * scale && route > 50 * scale)
    const wide = (c: Cell) => taken.every(([q, d]) => distance(q, add(c.p, [-38 * scale, 0])) > d + 16 * scale && distance(q, add(c.p, [38 * scale, 0])) > d + 16 * scale)
    const best = spots.sort((a, b) => cost(a) - cost(b)).find(wide)
    if (best) { tags[id] = best.p; for (const dx of [-34, 0, 34]) occupy(add(best.p, [dx * scale, 0]), 30 * scale) }
  }
  const mixed = r.shuffle(cells), sea1 = mixed.filter((c) => c.ground === 'sea'), dry = mixed.filter((c) => c.ground === 'desert'), wet = mixed.filter((c) => c.ground === 'jungle')
  const free = (c: Cell) => Math.min(c.shore, c.route, c.room, c.edge)
  settle('kompassrose', [...sea1].sort((a, b) => free(b) - free(a)).slice(0, 6), 34)
  const open = sea1.filter((c) => free(c) > 27 * scale)
  for (const ship of r.shuffle(['stern', 'halbmond', 'kreuz', 'rad', 'kralle', 'totenkopf']).slice(0, 5)) settle(`schiff-${ship}`, open, 30)
  for (const animal of ['wal', 'fische', 'fische']) settle(animal, open, 26)
  for (let i = 0; i < 6; i++) settle(`seefels-${(i % 3) + 1}`, sea1.filter((c) => c.route > 14 * scale && c.shore > 14 * scale && c.shore < 40), 14)
  const inland = (list: Cell[], least: number, most = 999) => list.filter((c) => c.shore > least * scale && c.shore < most * scale)
  for (const name of ['karawane', 'zelte', 'oase', 'ruine', 'duene', 'duene']) settle(name, inland(dry, 30), 32)
  for (let i = 0; i < 40; i++) settle(`dschungel-${(i % 4) + 1}`, inland(wet, 20), i < 12 ? 24 : 15)
  for (let i = 0; i < 12; i++) settle(`klippe-${(i % 4) + 1}`, inland(dry, 9, 20), 27)
  for (let i = 0; i < 9; i++) settle(`palmen-${(i % 4) + 1}`, inland(dry, 20), 28)
  for (let i = 0; i < 12; i++) settle(i % 3 ? `busch-${(i % 3) + 1}` : `kaktus-${(i % 2) + 1}`, inland(dry, 14), 14)
  for (let i = 0; i < 14; i++) settle(`busch-${(i % 3) + 1}`, inland(wet, 9), 9)

  // Was weiter vorn steht, verdeckt das Hintere. Stege liegen immer unten, Rauch gehört vor seinen Vulkan.
  const depthOf = (s: Sprite) => (s.asset.endsWith('steg') ? -1e4 : s.asset.endsWith('rauch') ? 60 * u : 0) + s.y
  sprites.sort((a, b) => depthOf(a) - depthOf(b))
  return { ...world, scale, desert, jungle, basins, tags, routes, sprites, nodes: Object.fromEntries(ids.map((id) => [id, sea[id] ? { ...nodes[id]!, sea: sea[id] } : nodes[id]!])) }
}

const dot = (p: Point, c: Point, s: Point) => (p[0] - c[0]) * s[0] + (p[1] - c[1]) * s[1]

/** Punkt auf einem Seeweg, t von 0 bis 1 */
export function along({ start: a, bend: b, end: c }: Pick<Route, 'start' | 'bend' | 'end'>, t: number): Point {
  const s = 1 - t
  return [s * s * a[0] + 2 * s * t * b[0] + t * t * c[0], s * s * a[1] + 2 * s * t * b[1] + t * t * c[1]]
}
