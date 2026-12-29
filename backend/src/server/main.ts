import { buildApp } from './app.ts'
import { readConfig } from './config.ts'
import { openDatabase } from './db.ts'
import { Games } from './games.ts'

try {
  const config = readConfig(process.env)
  const db = openDatabase(config.dbPath)
  const games = new Games(db)
  games.deleteExpired()
  const app = await buildApp(config, games, true)
  for (const signal of ['SIGINT', 'SIGTERM'] as const) {
    process.once(signal, async () => {
      await app.close()
      db.close()
      process.exit(0)
    })
  }
  await app.listen({ host: '0.0.0.0', port: config.port })
} catch (error) {
  console.error(error instanceof Error ? error.message : error)
  process.exit(1)
}
