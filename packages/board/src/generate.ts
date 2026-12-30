import { crosses, distance, toSegment } from './geometry.ts'
import { random, type Random } from './random.ts'
import type { Board, Figure, NodeKind, Point, World } from './types.ts'

export interface Options {
  /** Planmaße, der Abstand der Felder richtet sich danach */
  width?: number
  height?: number
}

interface Spot {
  at: Point
  /** Kennung des Felds, sobald ein Weg darüber führt */
  id?: string | undefined
  known: boolean
}

/**
 * Erfindet einen Spielplan nach den Bauregeln des Originals:
 * Basra → gemeinsamer Anfang → Gabelung nach Nhill, Ayr und Souan → Pirateninseln → Bur → Basra.
 * Wege kreuzen sich nie, jedes Feld führt nach Basra, Höhlen haben nur Ausgänge.
 */
export function generate(seed: string | number, { width = 1000, height = 700 }: Options = {}): World {
  for (let attempt = 0; attempt < 400; attempt++) {
    const world = tryGenerate(random(`${seed}/${attempt}`), width, height)
    if (world) return world
  }
  throw new Error(`no board found for seed ${seed} at ${width} × ${height}`)
}

function tryGenerate(r: Random, width: number, height: number): World | null {
  const flipX = r() < 0.5, flipY = r() < 0.5
  const place = (x: number, y: number): Point => [(flipX ? 1 - x : x) * width, (flipY ? 1 - y : y) * height]
  const sea = (x: number, y: number): Point => [flipX ? -x : x, flipY ? -y : y]
  const gap = Math.sqrt(width * height) / 12.7

  // Städte und Höhlen: Lage wie im Original, aber gespiegelt und verschoben
  const edge = 165 / height, wide = 135 / width
  const towns: Record<string, Town> = {
    'basra': { at: place(wide, r.between(0.3, 0.4)), sea: sea(1, 0) },
    'bur': { at: place(r.between(0.48, 0.58), edge), sea: sea(0, 1) },
    'nhill': { at: place(r.between(0.3, 0.42), 1 - edge), sea: sea(0, -1) },
    'ayr': { at: place(r.between(0.7, 0.78), 1 - edge), sea: sea(0, -1) },
    'souan': { at: place(1 - wide, r.between(0.42, 0.54)), sea: sea(-1, 0) },
    'thieves-cave': { at: place(r.between(0.29, 0.34), r.between(0.13, 0.18)) },
    'pirates-cave': { at: place(r.between(0.85, 0.88), r.between(0.15, 0.2)) },
  }
  const spots: Spot[] = Object.entries(towns).map(([id, t]) => ({ id, at: t.at, known: false }))

  // Mögliche Felder: zufällig, aber mit Mindestabstand
  const border = r.between(0.5, 0.58)
  for (let i = 0; i < 4000; i++) {
    const at: Point = [r.between(62, width - 62), r.between(62, height - 62)]
    const x = flipX ? 1 - at[0] / width : at[0] / width, y = flipY ? 1 - at[1] / height : at[1] / height
    const free = spots.every((s) => distance(s.at, at) > gap * (s.id === undefined ? 1 : s.id.endsWith('cave') ? 1.35 : 0.95))
    const town = Object.values(towns).some((t) => t.sea && behind(at, t.at, t.sea, gap))
    if (free && !town) spots.push({ at, known: y < border - 0.16 * x && x < 0.8 })
  }

  // Netz ohne Kreuzungen: kürzeste Verbindungen zuerst
  const near: number[][] = spots.map(() => [])
  const edges: [number, number][] = []
  const pairs: [number, number, number][] = []
  for (let a = 0; a < spots.length; a++) for (let b = a + 1; b < spots.length; b++) {
    const d = distance(spots[a]!.at, spots[b]!.at)
    if (d < gap * 2.1) pairs.push([d, a, b])
  }
  for (const [, a, b] of pairs.sort((p, q) => p[0] - q[0])) {
    const p = spots[a]!.at, q = spots[b]!.at
    if (spots.some((s, i) => i !== a && i !== b && toSegment(s.at, p, q) < gap * 0.5)) continue
    if (edges.some(([c, d]) => crosses(p, q, spots[c]!.at, spots[d]!.at))) continue
    edges.push([a, b])
    near[a]!.push(b)
    near[b]!.push(a)
  }

  // Das Netz ist der teure Teil, deshalb mehrere Versuche mit neuen Wegen darauf
  for (let i = 0; i < 8; i++) {
    for (const s of spots) if (!(s.id! in towns)) s.id = undefined
    const board = lay(r, spots, near, towns)
    if (board) return { width, height, ...board }
  }
  return null
}

type Town = { at: Point; sea?: Point }

/** Legt alle Wege und verteilt die Figuren */
function lay(r: Random, spots: Spot[], near: number[][], towns: Record<string, Town>): Pick<World, 'nodes' | 'figures'> | null {
  const nodes: Board = {}
  for (const [id, t] of Object.entries(towns)) nodes[id] = { kind: t.sea ? 'city' : 'cave', next: [], x: Math.round(t.at[0]), y: Math.round(t.at[1]), ...(t.sea && { sea: [t.sea[0] || 0, t.sea[1] || 0] }) }
  const index = (id: string) => spots.findIndex((s) => s.id === id)

  /** Legt einen Weg über freie Felder; die Zufallsgewichte machen ihn kurvig. */
  function path(from: string, to: string, name: string, least: number, most: number, world: 'known' | 'unknown' | 'any'): string[] | null {
    const start = index(from), goal = index(to)
    for (let i = 0; i < 24; i++) {
      const cost = spots.map(() => r.between(0.3, 2.4))
      const best = spots.map(() => Infinity), before = spots.map(() => -1), open = new Set([start])
      best[start] = 0
      while (open.size) {
        const a = [...open].reduce((m, n) => (best[n]! < best[m]! ? n : m))
        open.delete(a)
        if (a === goal) break
        for (const b of near[a]!) {
          const s = spots[b]!
          if (b !== goal && (s.id !== undefined || (world === 'known' && !s.known) || (world === 'unknown' && s.known))) continue
          const c = best[a]! + cost[b]!
          if (c < best[b]!) { best[b] = c; before[b] = a; open.add(b) }
        }
      }
      const way: number[] = []
      for (let n = before[goal]!; n !== start && n >= 0; n = before[n]!) way.unshift(n)
      if (best[goal] === Infinity || way.length < least || way.length > most) continue
      const ids = way.map((n, k) => {
        const s = spots[n]!, id = `${name}-${k + 1}`
        s.id = id
        nodes[id] = { kind: s.known ? 'yellow' : 'green', next: [], x: Math.round(s.at[0]), y: Math.round(s.at[1]) }
        return id
      })
      ;[from, ...ids].forEach((id, k) => nodes[id]!.next.push(ids[k] ?? to))
      return ids
    }
    return null
  }

  // Die Reihenfolge zählt: erst die langen Wege, dann die Abkürzungen
  const home = path('bur', 'basra', 'home', 3, 7, 'known')
  const west = home && path('basra', 'nhill', 'nhill', 5, 9, 'unknown')
  if (!west) return null
  const fork = west[r.int(2) + 1]!
  const long = path(fork, 'souan', 'souan', 5, 10, 'unknown')
  const skull = long && path('souan', 'bur', 'skull', 3, 8, 'any')
  const coast = skull && path('nhill', 'ayr', 'coast', 2, 6, 'unknown')
  const last = coast && path('ayr', 'souan', 'east', 1, 4, 'unknown')
  if (!last) return null
  const middle = path(long[Math.floor(long.length / 2)]!, 'ayr', 'ayr', 2, 6, 'unknown')
  if (!middle) return null
  // Zweiter Weg durch die bekannte Welt, wenn Platz ist
  if (home.length > 3) path(home[0]!, home.at(-1)!, 'side', 1, 4, 'known')
  if (skull.length > 3) path(skull[1]!, 'bur', 'yellow', 2, 6, 'any')

  // Ausgänge der Höhlen
  const outlet = (cave: string, ids: string[]) => {
    const c = towns[cave]!.at, free = ids.filter((id) => near[index(cave)]!.includes(index(id)))
    const best = free.sort((a, b) => distance(c, [nodes[a]!.x, nodes[a]!.y]) - distance(c, [nodes[b]!.x, nodes[b]!.y]))[0]
    if (best) nodes[cave]!.next.push(best)
    return best
  }
  const exit = outlet('pirates-cave', skull)
  if (!exit || !outlet('thieves-cave', Object.keys(nodes).filter((id) => nodes[id]!.kind === 'yellow'))) return null

  // Ungeheuer auf die grünen Wege, Piraten vor die Höhle, an die Küste und in die Mitte
  const mark = (id: string | undefined, kind: NodeKind) => {
    if (id === undefined || !['green', 'yellow'].includes(nodes[id]!.kind)) return undefined
    nodes[id]!.kind = kind
    return id
  }
  const calm = (ids: string[]) => ids.filter((id) => nodes[id]!.kind === 'green' && !nodes[id]!.next.some((n) => ['monster', 'pirates'].includes(nodes[n]!.kind)) && !Object.values(nodes).some((n) => ['monster', 'pirates'].includes(n.kind) && n.next.includes(id)))
  const take = (ids: string[], kind: NodeKind) => {
    const list = calm(ids)
    return mark(list[r.int(list.length)], kind)
  }
  const skulls = [mark(exit, 'pirates'), mark(skull.find((id) => nodes[id]!.kind === 'green'), 'pirates'), take(coast, 'pirates'), take(middle, 'pirates')]
  const beasts = [take(west.slice(0, 3), 'monster'), take(west.slice(3), 'monster'), take(long.slice(0, -1), 'monster'), take([...long, ...last], 'monster')]
  if ([...skulls, ...beasts].some((id) => id === undefined)) return null

  const [spider, serpent, giant, genie] = beasts as string[]
  const figures = { spider, giant, genie, serpent, ...Object.fromEntries(skulls.map((id, i) => [`pirates-${i + 1}`, id])) } as Record<Figure, string>
  return { nodes, figures }
}

/** Liegt der Punkt dort, wo die Häuser der Stadt stehen? */
function behind(p: Point, dock: Point, [sx, sy]: Point, gap: number): boolean {
  const dx = p[0] - dock[0], dy = p[1] - dock[1], along = dx * sx + dy * sy, across = Math.abs(dx * sy - dy * sx)
  return along < gap * 0.45 && across < gap * (along > 0 ? 0.9 : 1.75)
}
