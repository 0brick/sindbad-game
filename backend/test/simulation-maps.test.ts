import assert from 'node:assert/strict'
import { test } from 'node:test'
import { generate } from '../../packages/board/src/index.ts'
import { simulate } from './simulate.ts'

test('500 Zufallspartien auf 20 erzeugten Plänen enden ohne Regelverstoß, nichts geht verloren', (t) => {
  const worlds = Array.from({ length: 20 }, (_, i) => ({ seed: `plan-${i}`, ...generate(`plan-${i}`) }))
  // Die Kennungen kommen in Aktionen vor, dort sind höchstens 20 Zeichen erlaubt.
  assert.ok(worlds.every((w) => Object.keys(w.nodes).every((id) => id.length <= 20)))
  simulate(t, 501, 1000, (seed) => worlds[seed % worlds.length])
})
