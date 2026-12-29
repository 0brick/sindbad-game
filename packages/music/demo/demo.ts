import { Music, stings, themes, type Mood, type StingId, type ThemeId } from '../src/index.ts'

const groups: [string, ThemeId[]][] = [
  ['Häfen', ['basra', 'nhill', 'ayr', 'souan', 'bur']],
  ['Auf See', ['known-sea', 'unknown-sea']],
  ['Höhlen', ['thieves-cave', 'pirates-cave']],
  ['Ungeheuer und Gegner', ['spider', 'giant', 'genie', 'serpent', 'pirates', 'duel']],
  ['Szenen', ['title', 'peril', 'gamble', 'victory']],
]
const moodNames: Record<Mood, string> = { calm: 'Ruhig', normal: 'Normal', danger: 'Gefahr' }
const $ = <T extends HTMLElement>(id: string) => document.getElementById(id) as T

const music = new Music({ baseUrl: '/assets/' })
let mood: Mood = 'normal'
let voyage: ReturnType<typeof setTimeout>[] = []

function button(parent: HTMLElement, text: string, click: () => void): HTMLButtonElement {
  const b = document.createElement('button')
  b.textContent = text
  b.addEventListener('click', click)
  parent.append(b)
  return b
}

const themeButtons = new Map<ThemeId, HTMLButtonElement>()
for (const [name, ids] of groups) {
  const section = document.createElement('section')
  const title = document.createElement('h2')
  const row = document.createElement('div')
  title.textContent = name
  row.className = 'row'
  section.append(title, row)
  $('groups').append(section)
  for (const id of ids) themeButtons.set(id, button(row, themes[id].title, () => { endVoyage(); void music.play(id, mood); show() }))
}
const moodButtons = (Object.keys(moodNames) as Mood[]).map((m) => {
  const b = button($('moods'), moodNames[m], () => { endVoyage(); setMood(m) })
  if (m === 'danger') b.className = 'danger'
  return [m, b] as const
})
for (const id of Object.keys(stings) as StingId[]) button($('stings'), stings[id].title, () => void music.sting(id))

function setMood(m: Mood) { mood = m; music.setMood(m); show() }

/** Eine kurze Reise, wie sie im Spiel vorkommt: Sekunde, dann was geschieht. */
const story: [number, () => void][] = [
  [0, () => go('basra', 'normal')],
  [20, () => go('unknown-sea', 'calm')],
  [32, () => { void music.sting('turn'); go('unknown-sea', 'normal') }],
  [44, () => { void music.sting('danger'); go('serpent', 'danger') }],
  [62, () => { void music.sting('escaped'); go('unknown-sea', 'normal') }],
  [74, () => go('nhill', 'normal')],
  [90, () => { void music.sting('danger'); go('pirates', 'danger') }],
  [106, () => { void music.sting('trophy'); go('victory', 'normal') }],
  [124, () => { endVoyage(); music.stop(4) }],
]
function go(id: ThemeId, m: Mood) { mood = m; void music.play(id, m); show() }
function endVoyage() { voyage.forEach(clearTimeout); voyage = []; $('voyage').setAttribute('aria-pressed', 'false') }

$('voyage').addEventListener('click', () => {
  endVoyage()
  voyage = story.map(([s, step]) => setTimeout(step, s * 1000))
  $('voyage').setAttribute('aria-pressed', 'true')
})
$('stop').addEventListener('click', () => { endVoyage(); music.stop() })
$<HTMLInputElement>('volume').addEventListener('input', (e) => { music.volume = Number((e.target as HTMLInputElement).value) })

let shown = ''
function show() {
  const p = music.position
  for (const [id, b] of themeButtons) b.setAttribute('aria-pressed', String(id === music.theme))
  for (const [m, b] of moodButtons) b.setAttribute('aria-pressed', String(m === mood))
  $('deck').classList.toggle('danger', mood === 'danger')
  const text = p ? themes[p.theme].title : music.theme ? 'Lädt …' : 'Noch keine Musik'
  if (text !== shown) $('now').textContent = shown = text
  const bars = $('bars')
  const count = p ? themes[p.theme].seconds / 2.5 : 24
  if (bars.childElementCount !== count) {
    bars.style.setProperty('--n', String(count))
    bars.replaceChildren(...Array.from({ length: count }, () => document.createElement('i')))
  }
  ;[...bars.children].forEach((el, i) => el.classList.toggle('on', !!p && i < p.bar))
}
setInterval(show, 150)
show()
