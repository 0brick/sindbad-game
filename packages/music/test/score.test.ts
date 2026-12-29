import assert from 'node:assert/strict'
import { existsSync } from 'node:fs'
import { join } from 'node:path'
import { test } from 'node:test'
import { instruments } from '../render/instruments.ts'
import { isSynth } from '../render/synth.ts'
import { BAR_SECONDS, beats, chords, melody, pad, scales } from '../render/notation.ts'
import { pieces, risers, stingers } from '../score/index.ts'
import * as manifest from '../src/manifest.ts'
import { story } from '../demo/story.ts'

const key = { tonic: 62, scale: scales.hijaz, units: 4 }

test('Melodieschrift: Stufen, Oktaven, Vorzeichen, Dauer, Pause', () => {
  const notes = melody("1 5'*2 _ | b3*3 7,", key)
  assert.deepEqual(notes.map((n) => n.midi), [62, 81, 65, 60])
  assert.deepEqual(notes.map((n) => n.at), [0, 0.25, 1, 1.75])
  assert.equal(notes[1].dur, 0.5)
  assert.equal(notes[1].legato, true)
})

test('Vierteltöne bleiben Vierteltöne', () => {
  assert.equal(melody('2*4', { tonic: 60, scale: scales.bayati, units: 4 })[0].midi, 61.5)
})

test('Fehler in den Noten fallen beim Lesen auf', () => {
  assert.throws(() => melody('1 2 3', key), /Takt 1 hat 3 statt 4/)
  assert.throws(() => melody('1 2 3 9', key), /Unlesbare Note/)
  assert.throws(() => melody('1 2 3 4?', key), /Unlesbarer Zusatz/)
})

test('Gleiche Akkordtöne werden über den Taktstrich gehalten', () => {
  assert.deepEqual(pad(chords('1 5 | 1 4', key)).map((n) => [n.midi, n.dur]), [[62, 2], [69, 1], [67, 1]])
})

test('Schlagmuster verteilen sich gleichmäßig', () => {
  assert.deepEqual(beats('D.t.', 2).map((h) => h.at), [0, 0.5, 1, 1.5])
})

test('Jedes Stück füllt seine Takte und bleibt darin', () => {
  for (const p of pieces) {
    for (const [stem, tracks] of Object.entries(p.stems)) {
      assert.ok(tracks.length > 0, `${p.id}/${stem} ist leer`)
      for (const t of tracks) {
        const end = Math.max(...(t.notes ?? []).map((n) => n.at + n.dur), ...(t.hits ?? []).map((h) => h.at)) // Anläufe zielen auf den Schleifenanfang
        assert.ok(end <= p.bars + 1e-6, `${p.id}/${stem}/${t.inst ?? 'Schlagwerk'} endet bei Takt ${end}`)
        assert.ok(end > 0, `${p.id}/${stem} hat eine stumme Spur`)
        for (const id of t.kit ? (t.hits ?? []).map((h) => t.kit![h.char]) : [t.inst!]) assert.ok(id in instruments || isSynth(id), `${p.id}/${stem}: Instrument ${id}`)
      }
    }
  }
})

test('Jedes Thema hat eine eigene Melodie', () => {
  const contour = pieces.map((p) => {
    const lead = p.stems.melody[0].notes!.slice(0, 9)
    return lead.slice(1).map((n, i) => `${n.midi - lead[i].midi}/${(n.at - lead[i].at).toFixed(3)}`).join(' ')
  })
  assert.equal(new Set(contour).size, pieces.length)
})

test('Manifest passt zu Partitur und Dateien', () => {
  assert.equal(manifest.barSeconds, BAR_SECONDS)
  assert.deepEqual(Object.keys(manifest.themes), pieces.map((p) => p.id))
  assert.deepEqual(Object.keys(manifest.stings), stingers.map((s) => s.id))
  assert.deepEqual([...manifest.rises], risers.map((s) => s.id))
  for (const p of pieces) assert.equal(manifest.themes[p.id as keyof typeof manifest.themes].seconds, p.bars * BAR_SECONDS)
  const files = [...pieces.flatMap((p) => manifest.stems.map((s) => `${p.id}.${s}`)), ...stingers.map((s) => `sting.${s.id}`), ...risers.map((s) => `rise.${s.id}`)]
  for (const f of files) assert.ok(existsSync(join(import.meta.dirname, '..', 'assets', f + '.webm')), f)
})

test('Zu jedem Satz der Geschichte gibt es eine Aufnahme', () => {
  const ids = story.flatMap((s) => s.lines.map((l) => l.id))
  assert.equal(new Set(ids).size, ids.length)
  for (const id of ids) {
    assert.match(id, /^[a-z-]+$/) // sonst liefert demo/serve.ts die Datei nicht aus
    assert.ok(existsSync(join(import.meta.dirname, '..', 'demo', 'voice', id + '.webm')), id)
  }
})
