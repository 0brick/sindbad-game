import { mkdirSync } from 'node:fs'
import { dirname } from 'node:path'
import { DatabaseSync } from 'node:sqlite'

const SCHEMA = `
  CREATE TABLE games (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    code TEXT UNIQUE,
    status TEXT NOT NULL DEFAULT 'lobby' CHECK (status IN ('lobby', 'running', 'finished', 'aborted')),
    max_seats INTEGER NOT NULL CHECK (max_seats BETWEEN 2 AND 5),
    variants TEXT NOT NULL,
    turn_minutes INTEGER,
    version INTEGER NOT NULL DEFAULT 0,
    state TEXT,
    created_at INTEGER NOT NULL,
    updated_at INTEGER NOT NULL
  ) STRICT;

  CREATE TABLE seats (
    game_id INTEGER NOT NULL REFERENCES games (id) ON DELETE CASCADE,
    seat INTEGER NOT NULL CHECK (seat BETWEEN 0 AND 4),
    name TEXT NOT NULL,
    color TEXT NOT NULL,
    ready INTEGER NOT NULL DEFAULT 0,
    -- SHA-256 des Zugangs, NULL wenn der Platz freigegeben oder der Spieler entfernt ist
    token_hash TEXT UNIQUE,
    PRIMARY KEY (game_id, seat),
    UNIQUE (game_id, color)
  ) STRICT;

  CREATE TABLE journal (
    game_id INTEGER NOT NULL REFERENCES games (id) ON DELETE CASCADE,
    version INTEGER NOT NULL,
    at INTEGER NOT NULL,
    seat INTEGER,
    action TEXT NOT NULL,
    events TEXT NOT NULL,
    PRIMARY KEY (game_id, version)
  ) STRICT;

  PRAGMA user_version = 1;
`

export function openDatabase(path: string): DatabaseSync {
  if (path !== ':memory:') mkdirSync(dirname(path), { recursive: true })
  const db = new DatabaseSync(path)
  db.exec('PRAGMA journal_mode = WAL; PRAGMA foreign_keys = ON; PRAGMA busy_timeout = 5000;')
  const { user_version } = db.prepare('PRAGMA user_version').get() as { user_version: number }
  if (user_version === 0) transaction(db, () => db.exec(SCHEMA))
  else if (user_version !== 1) throw new Error(`Datenbank hat Version ${user_version}, erwartet wird 1`)
  return db
}

/** Führt `run` ganz oder gar nicht aus. */
export function transaction<T>(db: DatabaseSync, run: () => T): T {
  db.exec('BEGIN IMMEDIATE')
  try {
    const result = run()
    db.exec('COMMIT')
    return result
  } catch (error) {
    db.exec('ROLLBACK')
    throw error
  }
}
