import type { Manifest } from './types.ts'

/** Passt zu `Card` in backend/src/rules/cards.ts */
export interface CardFace {
  id: number
  color: 'green' | 'yellow'
  type: string
  value: number
  dove: boolean
}

export interface Layer {
  file: string
  x: number
  y: number
  width: number
  height: number
}

export const CARD = { width: 240, height: 376 }

/** Ebenen einer Karte von unten nach oben: Motiv, Symbolfeld, Rahmen, Ecken */
export function cardLayers(card: CardFace, manifest: Manifest): Layer[] {
  const recipe = manifest[`karten/${card.color === 'green' ? 'gruen' : 'gelb'}/${card.type}`]
  if (!recipe?.motive?.length || !recipe.feld) throw new Error(`no artwork for ${card.color} card ${card.type}`)
  const corner = recipe.ablehnbar ? 'frage' : card.dove ? 'taube' : undefined
  const names = [recipe.motive[card.id % recipe.motive.length]!, recipe.feld, 'karten/rahmen', ...(card.value ? [`karten/ecken/wert-${card.value}`] : []), ...(corner ? [`karten/ecken/${corner}`] : [])]
  return names.map((name) => {
    const a = manifest[name]!, [x, y] = a.lage ?? [0, 0]
    return { file: a.datei!, x, y, width: a.breite, height: a.hoehe }
  })
}

/** Die ganze Karte als SVG */
export function renderCard(card: CardFace, manifest: Manifest, href: (file: string) => string): string {
  const layers = cardLayers(card, manifest).map((l) => `<image href="${href(l.file)}" x="${l.x}" y="${l.y}" width="${l.width}" height="${l.height}"/>`)
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${CARD.width} ${CARD.height}" width="${CARD.width}" height="${CARD.height}">${layers.join('')}</svg>`
}
