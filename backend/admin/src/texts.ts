import type { Figure, NodeKind } from '../../src/rules/board.ts'
import { cardTypes, type Effect } from '../../src/rules/cards.ts'
import type { ComboKind } from '../../src/rules/combos.ts'
import { GOODS, type Good, type Goods, type Prize } from '../../src/rules/types.ts'
import type { LogEvent } from '../../src/rules/view.ts'
import type { Color, Status } from '../../src/server/games.ts'

export const statusText: Record<Status, string> = { lobby: 'Wartebereich', running: 'Läuft', finished: 'Beendet', aborted: 'Abgebrochen' }
export const statusVariant = { lobby: 'info', running: 'success', finished: 'neutral', aborted: 'neutral' } as const

const ships = import.meta.glob<string>('../../../assets/images/figuren/feluke-*/ruhe/01.svg', { eager: true, query: '?url', import: 'default' })
export const shipOf = (color: Color) => ships[`../../../assets/images/figuren/feluke-${color}/ruhe/01.svg`]!

export const formatCode = (code: string) => `${code.slice(0, 4)}-${code.slice(4)}`
export const money = (n: number) => n.toLocaleString('de-DE')
const dateFormat = new Intl.DateTimeFormat('de-DE', { dateStyle: 'medium', timeStyle: 'short' })
const timeFormat = new Intl.DateTimeFormat('de-DE', { hour: '2-digit', minute: '2-digit' })
export const dateTime = (at: number) => dateFormat.format(at)
export const time = (at: number) => timeFormat.format(at)

const goodText: Record<Good, [string, string]> = {
  pearl: ['Perle', 'Perlen'], diamond: ['Diamant', 'Diamanten'], ivory: ['Elfenbein', 'Elfenbein'], ambergris: ['Ambra', 'Ambra'],
}
const figureText: Record<Figure, string> = {
  'spider': 'die große Spinne', 'giant': 'den einäugigen Riesen', 'genie': 'den bösen Geist der Lampe', 'serpent': 'die riesige Seeschlange',
  'pirates-1': 'die Piraten', 'pirates-2': 'die Piraten', 'pirates-3': 'die Piraten', 'pirates-4': 'die Piraten',
}
const kindText: Record<NodeKind, string> = {
  green: 'grüne Insel', yellow: 'gelbe Insel', monster: 'Ungeheuer-Insel', pirates: 'Pirateninsel', city: 'Hafen', cave: 'Höhle',
}
const effectText: Record<Effect['do'], string> = {
  gain: 'Fund', loseCards: 'Sturm', loseDoves: 'Falke', skip: 'Rast', again: 'Rückenwind', convert: 'Tauschhandel', follow: 'Kurs auf eine Feluke',
  travel: 'Reise', robbed: 'Piratenüberfall', drop: 'Missgeschick', stolen: 'Diebstahl', gamble: 'Glücksspiel', merchant: 'Händler', peril: 'Lebensgefahr',
  wish: 'Drei Wünsche', dive: 'Perlentaucher', carpet: 'Fliegender Teppich', magnet: 'Magnetberg', caliph: 'Urteil des Kalifen', monkeys: 'Affenbande',
  feast: 'Hochzeit des Sultans', sesame: 'Sesam, öffne dich', raid: 'Vierzig Räuber',
}
const comboText: Record<ComboKind, string> = {
  single: 'einzelne Karte', pair: 'Pärchen', twoPairs: 'zwei Pärchen', triple: 'Drilling', straight: 'Straße', four: 'Vierling',
}

export type Kinds = Record<string, NodeKind>

export function placeText(node: string, kinds: Kinds): string {
  if (node === 'thieves-cave') return 'Höhle der Diebe'
  if (node === 'pirates-cave') return 'Höhle der Piraten'
  const kind = kinds[node]
  return kind === 'city' ? node[0]!.toUpperCase() + node.slice(1) : kind ? kindText[kind] : node
}

/** „12.000 Miskhals, 3 Perlen und 1 Trophäe“ oder „nichts“ */
export function hoardText({ money: coins = 0, goods, trophies = [] }: { money?: number; goods?: Goods; trophies?: unknown[] }): string {
  const parts = [
    ...(coins > 0 ? [`${money(coins)} Miskhals`] : []),
    ...GOODS.filter((g) => (goods?.[g] ?? 0) > 0).map((g) => `${goods![g]} ${goodText[g][goods![g] === 1 ? 0 : 1]}`),
    ...(trophies.length > 0 ? [`${trophies.length} ${trophies.length === 1 ? 'Trophäe' : 'Trophäen'}`] : []),
  ]
  return parts.length === 0 ? 'nichts' : new Intl.ListFormat('de-DE').format(parts)
}

const cardText = (type: string) => effectText[cardTypes.find((t) => t.type === type)?.effect.do ?? 'gain']
const prizeText = (prize: Prize) =>
  prize === 'money' ? 'alles Geld' : (GOODS as readonly string[]).includes(prize) ? `alle Ware ${goodText[prize as Good][0]}` : 'eine Trophäe'

/** Eine Zeile fürs Logbuch, `null` für Ereignisse ohne eigenen Informationswert. */
export function eventText(e: LogEvent, name: (seat: number) => string, kinds: Kinds): string | null {
  const who = 'seat' in e ? name(e.seat) : ''
  switch (e.type) {
    case 'started': return `Partie gestartet, ${who} beginnt`
    case 'turn': case 'accepted': return null
    case 'escaped': return `${who} entkommt`
    case 'skipped': return `${who} setzt aus`
    case 'restarted': return `${who} beginnt neu in Basra`
    case 'moveRolled': return `${who} würfelt eine ${e.value}`
    case 'moveCard': return `${who} spielt eine ${e.value} zum Ziehen aus`
    case 'moved': return `${who} erreicht: ${placeText(e.path.at(-1)!, kinds)}`
    case 'drew': return `${who} zieht eine Karte: ${cardText(e.card)}`
    case 'declined': return `${who} lehnt ab: ${cardText(e.card)}`
    case 'noEffect': return `${cardText(e.card)} bleibt für ${who} ohne Wirkung`
    case 'reshuffled': return 'Die Ablage wird neu gemischt'
    case 'riskRolled': return `${who} wagt es und würfelt eine ${e.value}`
    case 'combination': return `${who} spielt ${comboText[e.kind]} (${e.value}) aus`
    case 'gained': return `${who} erhält ${hoardText(e)}`
    case 'paid': return `${who} zahlt ${money(e.money)} Miskhals`
    case 'lost': return `${who} verliert ${hoardText(e)} (${placeText(e.to, kinds)})`
    case 'looted': return `${who} findet ${hoardText(e)}`
    case 'cardsLost': return `${who} verliert ${e.count} ${e.count === 1 ? 'Karte' : 'Karten'}`
    case 'cardsGained': return `${who} zieht ${e.count} ${e.count === 1 ? 'Handkarte' : 'Handkarten'}`
    case 'dived': return e.lost ? `Haie! ${who} verliert den Fang` : `${who} hat ${hoardText({ goods: { pearl: e.found, diamond: 0, ivory: 0, ambergris: 0 } })} im Netz`
    case 'pulled': return `Der Magnetberg zieht ${new Intl.ListFormat('de-DE').format(e.seats.map(name))} zu ${who}`
    case 'tribute': return `Der Kalif urteilt: ${who} gibt ${name(e.to)} ${hoardText(e)}`
    case 'converted': return `${who} tauscht ${e.amount} ${goodText[e.from][1]} gegen ${goodText[e.to][1]}`
    case 'mustSkip': return `${who} muss eine Runde aussetzen`
    case 'again': return `${who} ist noch einmal am Zug`
    case 'gambled': return `${who} ${e.won ? 'gewinnt' : 'verliert'} beim Glücksspiel ${hoardText({ goods: e.stake })}`
    case 'fight': return `${who} trifft auf ${figureText[e.figure]}`
    case 'defeated': return `${who} besiegt ${figureText[e.figure]}`
    case 'died': return `${who} stirbt (${placeText(e.at, kinds)})`
    case 'challenged': return `${who} fordert ${name(e.target)} heraus`
    case 'prizeChosen': return `${who} verlangt ${prizeText(e.prize)}`
    case 'raised': return `${who} legt ${comboText[e.kind]} (${e.value})`
    case 'duelWon': return `${who} gewinnt den Zweikampf gegen ${name(e.loser)}`
    case 'bought': return `${who} kauft ${e.amount} ${goodText[e.good][e.amount === 1 ? 0 : 1]} für ${money(e.money)}`
    case 'sold': return `${who} verkauft ${hoardText({ goods: e.goods })} für ${money(e.money)}`
    case 'deposited': return `${who} hinterlegt ${money(e.money)}`
    case 'withdrew': return `${who} hebt ${money(e.money)} ab`
    case 'toldStories': return `${who} erzählt und erhält ${e.amount} ${goodText[e.good][e.amount === 1 ? 0 : 1]}`
    case 'redeemed': return `${who} löst Trophäen für ${money(e.money)} ein`
    case 'tradeOffered': return `${who} bietet ${name(e.to)} ${hoardText(e.give)} gegen ${hoardText(e.want)}`
    case 'traded': return `${who} nimmt den Tausch an`
    case 'tradeDeclined': return `${who} lehnt den Tausch ab`
    case 'timedOut': return `Zeit abgelaufen: Der Server handelt für ${who}`
    case 'removed': return `${who} wurde entfernt`
    case 'over': return e.winner === null ? 'Partie endet ohne Sieger' : `${name(e.winner)} gewinnt die Partie`
  }
}
