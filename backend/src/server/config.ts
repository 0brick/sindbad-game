import { z } from 'zod'

const schema = z.object({
  ADMIN_USER: z.string().trim().min(1).max(50),
  ADMIN_PASSWORD: z.string().min(12, 'mindestens 12 Zeichen').refine((p) => !p.startsWith('<'), 'Beispielwert ersetzen'),
  PUBLIC_URL: z.url({ protocol: /^https?$/ }).default('http://localhost:8080'),
  PORT: z.coerce.number().int().min(1).max(65535).default(8080),
  DB_PATH: z.string().min(1).default('data/sindbad.sqlite'),
})

export interface Config {
  adminUser: string
  adminPassword: string
  /** Einzige Herkunft, von der Browser Aktionen auslösen dürfen */
  origin: string
  /** HTTPS heißt immer: Davor steht ein Reverse-Proxy, denn der Server selbst spricht nur HTTP. */
  secure: boolean
  port: number
  dbPath: string
}

/** Liest die Umgebungsvariablen. Der Fehlertext nennt nur Namen und Regel, nie den Wert. */
export function readConfig(env: NodeJS.ProcessEnv): Config {
  const result = schema.safeParse(env)
  if (!result.success) {
    const lines = result.error.issues.map((i) => `  ${i.path.join('.')}: ${i.code === 'invalid_type' ? 'fehlt' : i.message}`)
    throw new Error(`Konfiguration ungültig, siehe .env.example\n${lines.join('\n')}`)
  }
  const { ADMIN_USER, ADMIN_PASSWORD, PUBLIC_URL, PORT, DB_PATH } = result.data
  const url = new URL(PUBLIC_URL)
  return {
    adminUser: ADMIN_USER,
    adminPassword: ADMIN_PASSWORD,
    origin: url.origin,
    secure: url.protocol === 'https:',
    port: PORT,
    dbPath: DB_PATH,
  }
}
