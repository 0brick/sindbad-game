export type NodeKind = 'green' | 'yellow' | 'monster' | 'pirates' | 'city' | 'cave'
export type Point = [x: number, y: number]
export type Figure = 'spider' | 'giant' | 'genie' | 'serpent' | 'pirates-1' | 'pirates-2' | 'pirates-3' | 'pirates-4'

/** Ein Feld. Gleiches Format wie `BoardNode` in backend/src/rules/board.ts, `sea` und `harbour` sind freiwillige Hinweise. */
export interface BoardNode {
  kind: NodeKind
  /** Mögliche nächste Felder in Pfeilrichtung */
  next: string[]
  x: number
  y: number
  /** Nur Städte: Richtung vom Hafenbecken aufs Meer */
  sea?: Point
  /** Nur gelbe Felder: liegt am Festland, Richtung landeinwärts */
  harbour?: Point
}

export type Board = Record<string, BoardNode>

export interface World {
  width: number
  height: number
  nodes: Board
  figures: Record<Figure, string>
  /** Größe der Bilder; fehlt sie, ergibt sie sich aus dem Abstand der Felder */
  scale?: number
  /** Feste Landflächen. Fehlen sie, legt `dress` die Küste selbst. */
  land?: { ground: Ground; outline: Point[] }[]
}

export type Ground = 'desert' | 'jungle'

/** Ein Bild aus dem Manifest, mit dem Ankerpunkt auf (x, y) in Planeinheiten */
export interface Sprite {
  asset: string
  x: number
  y: number
  scale: number
  /** Drehung in Grad um den Anker */
  turn?: number
}

export interface Route {
  from: string
  to: string
  start: Point
  /** Stützpunkt der gebogenen Linie */
  bend: Point
  end: Point
}

/** Fertig eingerichteter Plan: reine Daten, als JSON speicherbar */
export interface Plan extends World {
  /** Bildgröße der Teile im Verhältnis zum Original, abhängig vom Abstand der Felder */
  scale: number
  desert: Point[][]
  jungle: Point[][]
  /** Mitte des Hafenbeckens je Stadt */
  basins: Record<string, Point>
  /** Platz für die Preisschilder je Stadt */
  tags: Record<string, Point>
  routes: Route[]
  sprites: Sprite[]
}

/** Eintrag in assets/images/manifest.json */
export interface Asset {
  breite: number
  hoehe: number
  datei?: string
  bilder?: string[]
  fps?: number
  schleife?: boolean
  anker?: Point
  lage?: Point
  typ?: string
  ablehnbar?: boolean
  motive?: string[]
  feld?: string
}

export type Manifest = Record<string, Asset>
