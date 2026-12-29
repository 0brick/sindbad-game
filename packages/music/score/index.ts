import { cinematic, settings } from './cinema.ts'
import { foes } from './foes.ts'
import { places } from './places.ts'
import { scenes } from './scenes.ts'
import { rises, stings } from './stings.ts'

export const pieces = [...scenes, ...places, ...foes].map((build) => { const p = build(); return cinematic(p, settings[p.id]) })
export const stingers = stings()
export const risers = rises()
