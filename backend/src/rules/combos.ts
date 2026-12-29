import { cardById } from './cards.ts'

export type ComboKind = 'single' | 'pair' | 'twoPairs' | 'triple' | 'straight' | 'four'

export interface Combo {
  kind: ComboKind
  /** Höchste Karte der Kombination */
  value: number
}

const ORDER: ComboKind[] = ['single', 'pair', 'twoPairs', 'triple', 'straight', 'four']

/** Erkennt die Kombination aus 1 bis 4 Kartenwerten, `null` bei unerlaubter Zusammenstellung. */
export function comboOf(values: number[]): Combo | null {
  const v = [...values].sort((a, b) => a - b)
  const value = v.at(-1)
  if (value === undefined) return null
  const same = v.every((x) => x === value)
  if (v.length === 1) return { kind: 'single', value }
  if (v.length === 2) return same ? { kind: 'pair', value } : null
  if (v.length === 3) return same ? { kind: 'triple', value } : null
  if (v.length !== 4) return null
  if (same) return { kind: 'four', value }
  if (v[0] === v[1] && v[2] === v[3]) return { kind: 'twoPairs', value }
  if (v.every((x, i) => x === v[0]! + i)) return { kind: 'straight', value }
  return null
}

/** Größer 0, wenn `a` höher ist als `b`. */
export function compareCombos(a: Combo, b: Combo): number {
  return ORDER.indexOf(a.kind) - ORDER.indexOf(b.kind) || a.value - b.value
}

export interface ComboChoice {
  cards: number[]
  combo: Combo
}

/**
 * Alle verschiedenen Kombinationen einer Hand, je Wertefolge ein Vorschlag.
 * Bei gleichen Werten werden Karten ohne Taube zuerst genommen, denn Tauben bringen noch Waren.
 * `base` sind schon ausliegende Karten, die ergänzt werden.
 */
export function comboChoices(hand: number[], base: number[] = []): ComboChoice[] {
  const byValue = new Map<number, number[]>()
  for (const id of [...hand].sort((a, b) => Number(cardById(a).dove) - Number(cardById(b).dove) || a - b)) {
    const value = cardById(id).value
    byValue.set(value, [...(byValue.get(value) ?? []), id])
  }
  const baseValues = base.map((id) => cardById(id).value)
  const found: ComboChoice[] = []
  const visit = (value: number, picked: number[]) => {
    if (value > 6) {
      const combo = picked.length > 0 ? comboOf([...baseValues, ...picked.map((id) => cardById(id).value)]) : null
      if (combo) found.push({ cards: picked, combo })
      return
    }
    const available = byValue.get(value) ?? []
    for (let n = 0; n <= available.length && base.length + picked.length + n <= 4; n++) {
      visit(value + 1, [...picked, ...available.slice(0, n)])
    }
  }
  visit(1, [])
  return found.sort((a, b) => compareCombos(a.combo, b.combo))
}
