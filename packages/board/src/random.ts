/** Fester Zufall: gleicher Startwert, gleiche Folge, auf jedem Gerät. Nur für die Gestaltung, nicht für Würfel oder Karten. */
export interface Random {
  (): number
  between(low: number, high: number): number
  int(n: number): number
  pick<T>(list: readonly T[]): T
  shuffle<T>(list: readonly T[]): T[]
}

export function random(seed: string | number): Random {
  let h = 2166136261
  for (const c of String(seed)) h = Math.imul(h ^ c.charCodeAt(0), 16777619)
  const next = (() => {
    h = (h + 0x6d2b79f5) | 0
    let t = Math.imul(h ^ (h >>> 15), 1 | h)
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296
  }) as Random
  next.between = (low, high) => low + (high - low) * next()
  next.int = (n) => Math.floor(next() * n)
  next.pick = (list) => list[next.int(list.length)]!
  next.shuffle = (list) => {
    const a = [...list]
    for (let i = a.length - 1; i > 0; i--) {
      const j = next.int(i + 1)
      ;[a[i], a[j]] = [a[j]!, a[i]!]
    }
    return a
  }
  return next
}
