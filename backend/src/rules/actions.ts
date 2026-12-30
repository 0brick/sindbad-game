import { z } from 'zod'
import { figures, SUPPLY, type Figure } from './board.ts'
import { cards } from './cards.ts'
import { GOODS, WISHES } from './types.ts'

const card = z.int().min(0).max(cards.length - 1)
const cardSet = (max: number) => z.array(card).min(1).max(max)
const amount = z.int().min(1).max(100_000_000)
const count = z.int().min(0).max(SUPPLY)
const goods = z.strictObject({ pearl: count.default(0), diamond: count.default(0), ivory: count.default(0), ambergris: count.default(0) })
const offer = z.strictObject({ money: z.int().min(0).max(100_000_000).default(0), goods: goods.prefault({}) })
const figure = z.enum(Object.keys(figures) as [Figure, ...Figure[]])
const node = z.string().max(20)
const seat = z.int().min(0).max(4)

/** Alles, was ein Spieler dem Server schicken darf. Unbekannte Aktionen und Felder werden abgelehnt. */
export const actionSchema = z.discriminatedUnion('type', [
  z.strictObject({ type: z.literal('rollMove') }),
  z.strictObject({ type: z.literal('playMoveCard'), cardId: card }),
  z.strictObject({ type: z.literal('chooseRoute'), node }),
  z.strictObject({ type: z.literal('acceptCard') }),
  z.strictObject({ type: z.literal('declineCard') }),
  z.strictObject({ type: z.literal('rollRisk') }),
  z.strictObject({ type: z.literal('playCombination'), cards: cardSet(4) }),
  z.strictObject({ type: z.literal('takeLoss') }),
  z.strictObject({ type: z.literal('stake'), goods }),
  z.strictObject({ type: z.literal('chooseTarget'), node }),
  z.strictObject({ type: z.literal('chooseWish'), wish: z.enum(WISHES) }),
  z.strictObject({ type: z.literal('challenge'), seat }),
  z.strictObject({ type: z.literal('skipChallenge') }),
  z.strictObject({ type: z.literal('choosePrize'), prize: z.union([z.literal('money'), z.enum(GOODS), figure]) }),
  z.strictObject({ type: z.literal('raise'), cards: cardSet(4) }),
  z.strictObject({ type: z.literal('giveUp') }),
  z.strictObject({ type: z.literal('buy'), good: z.enum(GOODS), amount: z.int().min(1).max(SUPPLY) }),
  z.strictObject({ type: z.literal('sell'), goods }),
  z.strictObject({ type: z.literal('deposit'), amount }),
  z.strictObject({ type: z.literal('withdraw'), amount }),
  z.strictObject({ type: z.literal('tellStories'), cards: cardSet(20) }),
  z.strictObject({ type: z.literal('redeemTrophies'), trophies: z.array(figure).min(1).max(8) }),
  z.strictObject({ type: z.literal('offerTrade'), seat, give: offer, want: offer }),
  z.strictObject({ type: z.literal('answerTrade'), accept: z.boolean() }),
  z.strictObject({ type: z.literal('endTurn') }),
])

export type Action = z.output<typeof actionSchema>
