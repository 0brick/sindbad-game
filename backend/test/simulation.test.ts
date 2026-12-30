import assert from 'node:assert/strict'
import { test } from 'node:test'
import { apply, autoAction, createGame, viewFor } from '../src/rules/index.ts'
import { assertConserved, seeded } from './helpers.ts'
import { simulate } from './simulate.ts'

test('500 Zufallspartien auf dem festen Plan enden ohne Regelverstoß, nichts geht verloren', (t) => simulate(t, 1, 500))

test('allein mit Ersatzaktionen läuft eine Partie weiter und bleibt nie hängen', () => {
  const random = seeded(7)
  let { state } = createGame([0, 1, 2], { mutualChallenge: true, strictAdventures: false }, random)
  for (let i = 0; i < 5000 && state.phase.type !== 'over'; i++) state = apply(state, state.phase.seat, autoAction(state), random).state
  assert.ok(state.round > 100)
  assertConserved(state)
})

test('die Ansicht verrät weder fremde Handkarten noch Stapel', () => {
  const random = seeded(3)
  let { state } = createGame([0, 1, 2], { mutualChallenge: false, strictAdventures: false }, random)
  for (let i = 0; i < 300; i++) if (state.phase.type !== 'over') state = apply(state, state.phase.seat, autoAction(state), random).state
  for (const seat of [0, 1, 2, null]) {
    const view = viewFor(state, seat)
    assert.deepEqual(view.hand, seat === null ? null : state.players[seat]!.hand)
    assert.ok(view.players.every((p) => !('hand' in p) && typeof p.cards === 'number'))
    assert.deepEqual(Object.keys(view.decks), ['green', 'yellow'])
    assert.ok(typeof view.decks.green === 'number' && !('discards' in view))
  }
})
