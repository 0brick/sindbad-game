import type { Good } from './types.ts'

export type NodeKind = 'green' | 'yellow' | 'monster' | 'pirates' | 'city' | 'cave'

export interface BoardNode {
  kind: NodeKind
  /** Mögliche nächste Felder in Pfeilrichtung */
  next: string[]
  /** Lage auf einem Plan von 1000 × 700 */
  x: number
  y: number
}

/** Plan einer Partie: Felder in Planeinheiten und Startfelder der Figuren */
export interface World {
  /** Startwert, aus dem der Plan entstand */
  seed: string
  width: number
  height: number
  nodes: Record<string, BoardNode>
  figures: Record<Figure, string>
}

const node = (kind: NodeKind, x: number, y: number, ...next: string[]): BoardNode => ({ kind, x, y, next })

/**
 * Fester Ersatzplan [ASSUMED] für Tests und für Partien, die vor den erzeugten Plänen begonnen wurden.
 *
 * Belegt sind nur die Zugänge nach Bur und der Ausgang der Piratenhöhle. Die drei Routen
 * nehmen an Länge und Gefahr ab: Souan, Ayr, Nhill.
 */
export const board: Record<string, BoardNode> = {
  'basra': node('city', 500, 90, 'nhill-1', 'ayr-1', 'souan-1'),

  // Kurze Route nach Nhill
  'nhill-1': node('green', 410, 130, 'nhill-2'),
  'nhill-2': node('pirates', 330, 160, 'nhill-3'),
  'nhill-3': node('green', 250, 190, 'nhill-4'),
  'nhill-4': node('monster', 180, 240, 'nhill-5'),
  'nhill-5': node('green', 120, 300, 'nhill'),
  'nhill': node('city', 90, 380, 'west-1'),

  // Mittlere Route nach Ayr
  'ayr-1': node('green', 480, 170, 'ayr-2'),
  'ayr-2': node('green', 440, 240, 'ayr-3', 'nhill-3'),
  'ayr-3': node('monster', 400, 310, 'ayr-4'),
  'ayr-4': node('green', 350, 370, 'ayr-5'),
  'ayr-5': node('pirates', 300, 430, 'ayr-6'),
  'ayr-6': node('green', 270, 500, 'ayr-7'),
  'ayr-7': node('green', 290, 570, 'ayr'),
  'ayr': node('city', 360, 620, 'south-1'),

  // Lange Route nach Souan
  'souan-1': node('green', 590, 130, 'souan-2'),
  'souan-2': node('green', 680, 110, 'souan-3'),
  'souan-3': node('pirates', 770, 120, 'souan-4'),
  'souan-4': node('green', 850, 160, 'souan-5', 'ayr-4'),
  'souan-5': node('monster', 910, 220, 'souan-6'),
  'souan-6': node('green', 930, 300, 'souan-7'),
  'souan-7': node('green', 920, 380, 'souan-8'),
  'souan-8': node('monster', 890, 460, 'souan-9'),
  'souan-9': node('green', 850, 530, 'souan'),
  'souan': node('city', 790, 600, 'east-1', 'skull-1'),

  // Höhle der Piraten: Ausgang über eine Pirateninsel, dort Gabelung nach Bur
  'pirates-cave': node('cave', 880, 640, 'skull-1'),
  'skull-1': node('pirates', 760, 530, 'skull-2', 'east-2'),
  'skull-2': node('green', 700, 490, 'skull-3'),
  'skull-3': node('green', 650, 450, 'skull-4'),
  'skull-4': node('green', 600, 420, 'bur'),

  // Bekannte Welt
  'west-1': node('yellow', 130, 450, 'west-2'),
  'west-2': node('yellow', 190, 400, 'west-3', 'west-5'),
  'west-3': node('yellow', 250, 340, 'west-4'),
  'west-4': node('yellow', 330, 260, 'home-3'),
  'west-5': node('yellow', 420, 420, 'bur'),
  'south-1': node('yellow', 440, 600, 'south-2'),
  'south-2': node('yellow', 480, 530, 'west-5', 'south-3'),
  'south-3': node('yellow', 560, 520, 'skull-4'),
  'east-1': node('yellow', 710, 600, 'east-2'),
  'east-2': node('yellow', 660, 550, 'east-3'),
  'east-3': node('yellow', 610, 480, 'bur'),
  'bur': node('city', 520, 440, 'home-1'),

  // Halbinsel zwischen Bur und Basra
  'home-1': node('yellow', 540, 360, 'home-2'),
  'home-2': node('yellow', 560, 290, 'home-3'),
  'thieves-cave': node('cave', 640, 260, 'home-3'),
  'home-3': node('yellow', 550, 200, 'basra'),
}

export type Figure = 'spider' | 'giant' | 'genie' | 'serpent' | 'pirates-1' | 'pirates-2' | 'pirates-3' | 'pirates-4'

/** Wer zu Beginn auf welcher Insel steht */
export const figures: Record<Figure, string> = {
  'spider': 'nhill-4',
  'giant': 'ayr-3',
  'genie': 'souan-5',
  'serpent': 'souan-8',
  'pirates-1': 'nhill-2',
  'pirates-2': 'ayr-5',
  'pirates-3': 'souan-3',
  'pirates-4': 'skull-1',
}

export const fixedWorld: World = { seed: 'fest', width: 1000, height: 700, nodes: board, figures }

/** Kaufpreise. Bur ist durch ein Foto belegt, die übrigen sind [ASSUMED]. */
export const buyPrices: Record<string, Partial<Record<Good, number>>> = {
  nhill: { ivory: 2_000 },
  ayr: { ambergris: 4_000 },
  souan: { diamond: 5_000 },
  bur: { ivory: 4_000, ambergris: 8_000, diamond: 10_000 },
}

/** Verkaufspreise in Basra [ASSUMED], übernommen von der Händlerkarte 20a */
export const basraPrices: Record<Good, number> = { pearl: 4_000, ivory: 8_000, ambergris: 16_000, diamond: 20_000 }

/** Diese Ware gibt es je vorgezeigter Taubenkarte */
export const storyGoods: Record<string, Good> = { nhill: 'ivory', ayr: 'ambergris', souan: 'diamond' }

/** Je Sorte. Im Original vermutlich 80 (40 große Kisten zu 5, 120 kleine zu 1), damit war das Lager in jedem dritten Zug leer. */
export const SUPPLY = 120
export const START_MONEY = 10_000
/** Startladung, damit von der ersten Runde an etwas auf dem Spiel steht. Wer stirbt, beginnt ohne. */
export const START_GOODS: Record<Good, number> = { pearl: 4, ivory: 2, ambergris: 1, diamond: 1 }
export const GOAL = 1_000_000
export const TROPHY_VALUE = 250_000
