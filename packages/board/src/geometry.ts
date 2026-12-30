import type { Point } from './types.ts'

export const add = (a: Point, b: Point, k = 1): Point => [a[0] + b[0] * k, a[1] + b[1] * k]
export const distance = (a: Point, b: Point) => Math.hypot(a[0] - b[0], a[1] - b[1])
export const unit = (from: Point, to: Point): Point => {
  const d = distance(from, to) || 1
  return [(to[0] - from[0]) / d, (to[1] - from[1]) / d]
}

/** Abstand eines Punkts zur Strecke a–b */
export function toSegment(p: Point, a: Point, b: Point): number {
  const dx = b[0] - a[0], dy = b[1] - a[1]
  const t = Math.max(0, Math.min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy || 1)))
  return Math.hypot(p[0] - a[0] - dx * t, p[1] - a[1] - dy * t)
}

const side = (a: Point, b: Point, c: Point) => (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
export const crosses = (a: Point, b: Point, c: Point, d: Point) =>
  side(a, b, c) * side(a, b, d) < 0 && side(c, d, a) * side(c, d, b) < 0

/** Glattes Zufallsfeld um 0, Ausschlag etwa ±1 */
export function noise(random: () => number) {
  const waves = Array.from({ length: 9 }, (_, i) => {
    const f = 0.006 * 1.45 ** i, a = random() * Math.PI * 2
    return { x: Math.cos(a) * f, y: Math.sin(a) * f, p: random() * 6.283, k: 0.8 ** i }
  })
  return ([x, y]: Point) => waves.reduce((s, w) => s + Math.sin(x * w.x * 6.283 + y * w.y * 6.283 + w.p) * w.k, 0) / 2.2
}

/**
 * Umrisse aller Gebiete, in denen `value` positiv ist (Marching Squares), geglättet.
 * Gerechnet wird über den Rand hinaus, damit sich Land am Planrand sauber schließt.
 */
export function outlines(value: (p: Point) => number, width: number, height: number, step = 10): Point[][] {
  const margin = 3 * step
  const nx = Math.ceil((width + 2 * margin) / step), ny = Math.ceil((height + 2 * margin) / step)
  const at = (i: number, j: number): Point => [i * step - margin, j * step - margin]
  const v: number[][] = []
  for (let j = 0; j <= ny; j++) {
    v.push([])
    for (let i = 0; i <= nx; i++) v[j]!.push(i === 0 || j === 0 || i === nx || j === ny ? -1 : value(at(i, j)) || -1e-6)
  }
  // Jede Kante des Rasters bekommt eine Nummer, jedes Quadrat verbindet Kanten zu gerichteten Stücken
  const links = new Map<string, string>(), points = new Map<string, Point>()
  const cut = (i: number, j: number, k: number, l: number) => {
    const id = i < k || j < l ? `${i},${j},${k},${l}` : `${k},${l},${i},${j}`
    if (!points.has(id)) {
      const a = v[j]![i]!, b = v[l]![k]!, t = a / (a - b), p = at(i, j), q = at(k, l)
      points.set(id, [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t])
    }
    return id
  }
  for (let j = 0; j < ny; j++) {
    for (let i = 0; i < nx; i++) {
      const corners: [number, number][] = [[i, j], [i + 1, j], [i + 1, j + 1], [i, j + 1]]
      const inside = corners.map(([x, y]) => v[y]![x]! > 0)
      const enter: string[] = [], leave: string[] = []
      for (let e = 0; e < 4; e++) {
        const a = corners[e]!, b = corners[(e + 1) % 4]!
        if (inside[e] === inside[(e + 1) % 4]) continue
        ;(inside[e] ? leave : enter).push(cut(...a, ...b))
      }
      // Bei zwei Paaren (Sattel) gehört zu jedem Austritt der im Umlauf nächste Eintritt: diagonales Land bleibt getrennt
      if (leave.length === 1) links.set(leave[0]!, enter[0]!)
      else if (leave.length === 2) {
        const first = inside[0]
        links.set(leave[0]!, first ? enter[1]! : enter[0]!)
        links.set(leave[1]!, first ? enter[0]! : enter[1]!)
      }
    }
  }
  const result: Point[][] = []
  while (links.size) {
    const start = links.keys().next().value!
    const ring: Point[] = []
    for (let id: string | undefined = start; id !== undefined && links.has(id); ) {
      ring.push(points.get(id)!)
      const next: string = links.get(id)!
      links.delete(id)
      id = next
    }
    if (ring.length > 5) result.push(smooth(ring))
  }
  return result
}

/** Eckenschneiden nach Chaikin */
export function smooth(ring: Point[]): Point[] {
  return ring.flatMap((p, i) => {
    const q = ring[(i + 1) % ring.length]!
    return [[p[0] * 0.75 + q[0] * 0.25, p[1] * 0.75 + q[1] * 0.25], [p[0] * 0.25 + q[0] * 0.75, p[1] * 0.25 + q[1] * 0.75]] as Point[]
  })
}

export function area(ring: Point[]): number {
  return ring.reduce((s, p, i) => s + p[0] * ring[(i + 1) % ring.length]![1] - ring[(i + 1) % ring.length]![0] * p[1], 0) / 2
}

/** Liegt der Punkt im Gebiet? Innere Ringe sind Löcher, z. B. das Meer in einem umlaufenden Festland. */
export function inside(p: Point, rings: Point[][]): boolean {
  let hit = false
  for (const ring of rings) for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const [x1, y1] = ring[i]!, [x2, y2] = ring[j]!
    if (y1 > p[1] !== y2 > p[1] && p[0] < ((x2 - x1) * (p[1] - y1)) / (y2 - y1) + x1) hit = !hit
  }
  return hit
}
