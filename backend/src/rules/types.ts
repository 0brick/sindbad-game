import type { Figure, World } from './board.ts'
import type { ComboKind } from './combos.ts'

export const GOODS = ['pearl', 'diamond', 'ivory', 'ambergris'] as const
export type Good = (typeof GOODS)[number]
export type Goods = Record<Good, number>
export const noGoods = (): Goods => ({ pearl: 0, diamond: 0, ivory: 0, ambergris: 0 })

/** Liefert eine ganze Zahl von 0 bis `n - 1`. Im Betrieb `crypto.randomInt`, im Test eine feste Folge. */
export type Random = (n: number) => number

export interface Hoard {
  money: number
  goods: Goods
  trophies: Figure[]
}

export interface Player extends Hoard {
  seat: number
  node: string
  /** In Basra hinterlegtes Geld */
  vault: number
  hand: number[]
  /** So viele Runden muss der Spieler noch aussetzen */
  skip: number
  /** Gestorben, beginnt beim nächsten Zug neu */
  dead: boolean
  /** Von der Spielleitung entfernt */
  out: boolean
  /** Fortlaufende Nummer der Ankunft, entscheidet in Höhlen, wer zuerst da war */
  arrival: number
}

export interface Variants {
  /** Auch der bereits Anwesende darf herausfordern (S. 16) */
  mutualChallenge: boolean
  /** Wer bei Typ 21 würfelt, behält die Karte nur bei Erfolg (S. 16) */
  strictAdventures: boolean
}

/** Was der Geist aus der Truhe erfüllt: Waren, Handkarten oder noch ein Zug */
export const WISHES = ['goods', 'cards', 'wind'] as const
export type Wish = (typeof WISHES)[number]

export type Prize = 'money' | Good | Figure

/** Handelsangebot: nur Waren und Geld, Karten und Trophäen sind nicht handelbar */
export interface Offer {
  money: number
  goods: Goods
}

interface PortVisit {
  city: string
  /** Taubenkarten, die bei diesem Besuch schon belohnt wurden */
  told: number[]
  /** Anzahl der Tauschangebote bei diesem Besuch */
  offers: number
}

/** Wer gerade was entscheiden muss. `seat` ist nicht immer der Spieler am Zug. */
export type Phase =
  | { type: 'turn'; seat: number }
  | { type: 'route'; seat: number; steps: number; options: string[] }
  | { type: 'offer'; seat: number; card: number }
  | { type: 'risk'; seat: number; card: number }
  | { type: 'stake'; seat: number; card: number }
  | { type: 'merchant'; seat: number; card: number }
  | { type: 'target'; seat: number; options: string[] }
  | { type: 'wish'; seat: number; card: number }
  /** Perlentaucher: `found` geht verloren, sobald eine 1 fällt */
  | { type: 'dive'; seat: number; card: number; found: number }
  | { type: 'fight'; seat: number; figure: Figure }
  | { type: 'challenge'; seat: number; targets: number[]; looted: boolean }
  | { type: 'counter'; seat: number; queue: number[]; looted: boolean }
  | { type: 'prize'; seat: number; attacker: number; defender: number; attackerPrize: Prize | null }
  | {
      type: 'duel'
      seat: number
      attacker: number
      defender: number
      attackerPrize: Prize
      defenderPrize: Prize | null
      attackerCards: number[]
      defenderCards: number[]
    }
  | ({ type: 'port'; seat: number } & PortVisit)
  | ({ type: 'trade'; seat: number; from: number; give: Offer; want: Offer } & PortVisit)
  | { type: 'over'; seat: null; winner: number | null }

export interface State {
  variants: Variants
  /** Entsteht beim Start der Partie und ändert sich danach nicht mehr */
  world: World
  players: Player[]
  /** Platz, der am Zug ist */
  turn: number
  /** Steigt mit jedem Zug, auch bei „noch einmal am Zug“ */
  turnNo: number
  round: number
  arrivals: number
  /** Noch nicht besiegte Ungeheuer und Piraten */
  figures: Partial<Record<Figure, string>>
  supply: Goods
  /** Verlorene Schätze und Höhleninhalte je Feld */
  treasures: Record<string, Hoard>
  decks: { green: number[]; yellow: number[] }
  discards: { green: number[]; yellow: number[] }
  phase: Phase
}

/** Was geschah. Alle Ereignisse sind öffentlich und enthalten nie verdeckte Karten. */
export type GameEvent =
  | { type: 'started'; seat: number }
  | { type: 'turn'; seat: number; round: number }
  | { type: 'skipped'; seat: number }
  | { type: 'restarted'; seat: number }
  | { type: 'moveRolled'; seat: number; value: number }
  | { type: 'moveCard'; seat: number; card: number; value: number }
  | { type: 'moved'; seat: number; path: string[]; jump: boolean }
  | { type: 'drew'; seat: number; card: number }
  | { type: 'declined'; seat: number; card: number }
  | { type: 'accepted'; seat: number; card: number }
  | { type: 'noEffect'; seat: number; card: number }
  | { type: 'reshuffled'; color: 'green' | 'yellow' }
  | { type: 'riskRolled'; seat: number; value: number }
  | { type: 'combination'; seat: number; cards: number[]; kind: ComboKind; value: number }
  | { type: 'gained'; seat: number; money: number; goods: Goods }
  | { type: 'paid'; seat: number; money: number }
  | { type: 'cardsGained'; seat: number; count: number }
  | { type: 'dived'; seat: number; found: number; lost: boolean }
  | { type: 'pulled'; seat: number; seats: number[] }
  | { type: 'tribute'; seat: number; to: number; money: number; goods: Goods }
  | { type: 'lost'; seat: number; to: string; money: number; goods: Goods; trophies: Figure[] }
  | { type: 'looted'; seat: number; at: string; money: number; goods: Goods; trophies: Figure[] }
  | { type: 'cardsLost'; seat: number; count: number }
  | { type: 'converted'; seat: number; from: Good; to: Good; amount: number }
  | { type: 'mustSkip'; seat: number }
  | { type: 'again'; seat: number }
  | { type: 'gambled'; seat: number; stake: Goods; won: boolean }
  | { type: 'fight'; seat: number; figure: Figure }
  | { type: 'escaped'; seat: number; figure: Figure }
  | { type: 'defeated'; seat: number; figure: Figure }
  | { type: 'died'; seat: number; at: string }
  | { type: 'challenged'; seat: number; target: number }
  | { type: 'prizeChosen'; seat: number; prize: Prize }
  | { type: 'raised'; seat: number; cards: number[]; kind: ComboKind; value: number }
  | { type: 'duelWon'; seat: number; loser: number; prize: Prize | null; amount: number }
  | { type: 'bought'; seat: number; good: Good; amount: number; money: number }
  | { type: 'sold'; seat: number; goods: Goods; money: number }
  | { type: 'deposited'; seat: number; money: number }
  | { type: 'withdrew'; seat: number; money: number }
  | { type: 'toldStories'; seat: number; cards: number[]; good: Good; amount: number }
  | { type: 'redeemed'; seat: number; trophies: Figure[]; money: number }
  | { type: 'tradeOffered'; seat: number; to: number; give: Offer; want: Offer }
  | { type: 'traded'; seat: number; from: number; give: Offer; want: Offer }
  | { type: 'tradeDeclined'; seat: number; from: number }
  | { type: 'timedOut'; seat: number }
  | { type: 'removed'; seat: number }
  | { type: 'over'; winner: number | null }
