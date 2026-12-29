// Erzeugt von render/render.ts, nicht von Hand ändern.

/** Ändert sich mit dem Inhalt der Audiodateien und verhindert veraltete Browser-Caches. */
export const version = '95e36dcbd2'

/** Jeder Takt jedes Themas dauert gleich lang. */
export const barSeconds = 2.5

/** So viel Schleifenmaterial liegt in jeder Datei vor dem eigentlichen Beginn. */
export const padSeconds = 0.25

export const stems = ['base', 'melody', 'drums', 'danger'] as const

/** Lautstärke der vier Spuren je Stimmung */
export const moods = {
  calm: { base: 1, melody: 0.5, drums: 0, danger: 0 },
  normal: { base: 1, melody: 1, drums: 1, danger: 0 },
  danger: { base: 0.8, melody: 0.35, drums: 1, danger: 1 },
} as const

/** Anläufe für Themenwechsel, ihr Höhepunkt liegt nach genau einem Takt */
export const rises = ['calm', 'danger'] as const

export const themes = {
  'title': { title: 'Sindbad', seconds: 60 },
  'peril': { title: 'Wagnis', seconds: 40 },
  'gamble': { title: 'Glücksspiel', seconds: 40 },
  'victory': { title: 'Sieg in Basra', seconds: 40 },
  'basra': { title: 'Basra', seconds: 60 },
  'nhill': { title: 'Nhill', seconds: 60 },
  'ayr': { title: 'Ayr', seconds: 60 },
  'souan': { title: 'Souan', seconds: 60 },
  'bur': { title: 'Bur', seconds: 60 },
  'thieves-cave': { title: 'Höhle der Diebe', seconds: 40 },
  'pirates-cave': { title: 'Höhle der Piraten', seconds: 40 },
  'known-sea': { title: 'Bekannte Welt', seconds: 60 },
  'unknown-sea': { title: 'Unerforschte Welt', seconds: 60 },
  'spider': { title: 'Große Spinne', seconds: 40 },
  'giant': { title: 'Einäugiger Riese', seconds: 40 },
  'genie': { title: 'Böser Geist der Lampe', seconds: 40 },
  'serpent': { title: 'Riesige Seeschlange', seconds: 40 },
  'pirates': { title: 'Piraten', seconds: 40 },
  'duel': { title: 'Zweikampf', seconds: 40 },
} as const

export const stings = {
  'danger': { title: 'Gefahr' },
  'escaped': { title: 'Entkommen' },
  'trophy': { title: 'Ungeheuer besiegt' },
  'treasure': { title: 'Schatz' },
  'loss': { title: 'Verlust' },
  'death': { title: 'Tod' },
  'turn': { title: 'Du bist am Zug' },
  'story': { title: 'Erzählung' },
} as const
