import { createHash, randomBytes, randomInt, timingSafeEqual } from 'node:crypto'

/** Ohne die verwechselbaren Zeichen 0, O, 1, I und L */
const ALPHABET = '23456789ABCDEFGHJKMNPQRSTUVWXYZ'

export const newCode = () => Array.from({ length: 8 }, () => ALPHABET[randomInt(ALPHABET.length)]).join('')
export const newToken = () => randomBytes(32).toString('base64url')
export const hash = (text: string) => createHash('sha256').update(text).digest('hex')

/** Vergleicht in gleichbleibender Zeit, unabhängig von Länge und Inhalt. */
export const sameText = (a: string, b: string) =>
  timingSafeEqual(createHash('sha256').update(a).digest(), createHash('sha256').update(b).digest())

/** Zählt Fehlversuche je Schlüssel und sperrt ihn nach `max` Versuchen bis zum Ende des Zeitfensters. */
export class FailLimiter {
  #fails = new Map<string, { count: number; until: number }>()
  #max: number
  #windowMs: number

  constructor(max: number, windowMs = 15 * 60_000) {
    this.#max = max
    this.#windowMs = windowMs
  }

  blocked(key: string): boolean {
    const entry = this.#fails.get(key)
    return entry !== undefined && entry.until > Date.now() && entry.count >= this.#max
  }

  fail(key: string) {
    const entry = this.#fails.get(key)
    if (entry && entry.until > Date.now()) entry.count++
    else this.#fails.set(key, { count: 1, until: Date.now() + this.#windowMs })
  }

  /** Vergisst abgelaufene Einträge, damit keine IP-Adresse länger als nötig im Speicher bleibt. */
  cleanup() {
    for (const [key, entry] of this.#fails) if (entry.until <= Date.now()) this.#fails.delete(key)
  }
}
