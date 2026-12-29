import { Music, stings, themes, type Mood, type StingId, type ThemeId } from '../src/index.ts'
import { story } from './story.ts'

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
const tour: [number, () => void][] = [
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
function endVoyage() {
  voyage.forEach(clearTimeout)
  voyage = []
  tale?.abort()
  tale = undefined
  $('caption').textContent = ''
  for (const id of ['voyage', 'tale']) $(id).setAttribute('aria-pressed', 'false')
}

let tale: AbortController | undefined
const clips = new Map<string, Promise<AudioBuffer>>()
function clip(id: string): Promise<AudioBuffer> {
  let job = clips.get(id)
  if (!job) {
    job = fetch(`/demo/voice/${id}.webm`).then(async (res) => {
      if (!res.ok) throw new Error(`HTTP ${res.status}`)
      return music.context.decodeAudioData(await res.arrayBuffer())
    })
    job.catch(() => clips.delete(id))
    clips.set(id, job)
  }
  return job
}
/** Wartet in der Zeit des Tons, damit Pausen auch dann stimmen, wenn der Browser den Ton anhält. */
async function rest(seconds: number, signal: AbortSignal) {
  const until = music.context.currentTime + seconds
  while (!signal.aborted && music.context.currentTime < until) await new Promise((r) => setTimeout(r, 30))
}

/** Die Geschichte: Musik und Erzähler. Jede Szene beginnt erst, wenn der letzte Satz verklungen ist. */
async function tell() {
  endVoyage()
  const run = (tale = new AbortController())
  const { signal } = run
  $('tale').setAttribute('aria-pressed', 'true')
  for (const s of story) for (const l of s.lines) clip(l.id).catch(() => {})
  for (const [i, scene] of story.entries()) {
    if (story[i + 1]) void music.preload(story[i + 1].theme)
    if (scene.sting) void music.sting(scene.sting)
    mood = scene.mood
    await music.play(scene.theme, scene.mood)
    await rest(scene.lead, signal)
    for (const line of scene.lines) {
      const audio = await clip(line.id).catch((error) => { console.warn(`Satz „${line.id}“ nicht geladen`, error) })
      if (signal.aborted) return
      $('caption').textContent = line.text
      if (audio) await music.say(audio, signal)
      await rest(line.pause, signal)
      if (signal.aborted) return
    }
    $('caption').textContent = ''
  }
  endVoyage()
  music.stop(6)
}

$('voyage').addEventListener('click', () => {
  endVoyage()
  voyage = tour.map(([s, step]) => setTimeout(step, s * 1000))
  $('voyage').setAttribute('aria-pressed', 'true')
})
$('tale').addEventListener('click', () => void tell())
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
