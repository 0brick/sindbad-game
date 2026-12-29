import { foes } from './foes.ts'
import { places } from './places.ts'
import { scenes, stings } from './scenes.ts'

export const pieces = [...scenes, ...places, ...foes].map((build) => build())
export const stingers = stings()
