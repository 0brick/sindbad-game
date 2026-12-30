<script setup lang="ts">
import { AppButton, Badge, Modal, StatusDot } from 'civic-ui'
import { computed, ref } from 'vue'
import type { GameDetail, SeatInfo } from '../../src/server/games.ts'
import { api, notify } from './api.ts'
import { usePolling } from './poll.ts'
import { eventText, formatCode, hoardText, money, placeText, shipOf, statusText, statusVariant, time } from './texts.ts'

const props = defineProps<{ id: number }>()
const game = ref<GameDetail | null>(null)
const missing = ref(false)
let failed = false

usePolling(async () => {
  if (missing.value) return
  try {
    game.value = await api('GET', `/games/${props.id}`)
    failed = false
  } catch (error) {
    missing.value = game.value === null
    if (!failed) notify.error(error)
    failed = true
  }
}, 3000)

const nameOf = (seat: number) => game.value?.seats.find((s) => s.seat === seat)?.name ?? `Platz ${seat + 1}`
const active = computed(() => game.value?.status === 'lobby' || game.value?.status === 'running')
const log = computed(() => (game.value?.log ?? [])
  .map(({ at, event }) => ({ at, text: eventText(event, nameOf, game.value!.kinds) }))
  .filter((line) => line.text)
  .reverse())
const facts = computed(() => {
  const g = game.value
  if (!g) return ''
  return [
    `${g.maxSeats} Plätze`,
    g.turnMinutes ? `Zeitlimit ${g.turnMinutes === 1440 ? '1 Tag' : `${g.turnMinutes} Minuten`}` : 'ohne Zeitlimit',
    ...(g.variants.mutualChallenge ? ['beidseitige Herausforderung'] : []),
    ...(g.variants.strictAdventures ? ['strenge Abenteuer'] : []),
  ].join(', ')
})

const stateOf = (s: SeatInfo) => {
  if (s.removed) return { status: 'neutral', label: 'Entfernt' } as const
  if (s.released) return { status: 'warning', label: 'Platz frei' } as const
  if (s.connected) return { status: 'online', label: 'Verbunden' } as const
  return { status: 'offline', label: 'Getrennt' } as const
}
const playerOf = (seat: number) => game.value?.game?.players.find((p) => p.seat === seat)

const busy = ref(false)
async function run(method: 'POST' | 'DELETE', path: string, done: string) {
  busy.value = true
  try {
    await api(method, `/games/${props.id}${path}`)
    if (method === 'DELETE' && path === '') location.hash = '#/'
    else game.value = await api('GET', `/games/${props.id}`)
    notify.success(done)
  } catch (error) {
    notify.error(error)
  } finally {
    busy.value = false
  }
}

async function copyCode() {
  try {
    await navigator.clipboard.writeText(formatCode(game.value!.code!))
    notify.success('Code kopiert')
  } catch {
    notify.warning('Der Browser erlaubt das Kopieren hier nicht. Bitte den Code abschreiben.')
  }
}

interface Question { title: string; text: string; label: string; run: () => Promise<void> }
const question = ref<Question | null>(null)
const asking = ref(false)
function ask(q: Question) {
  question.value = q
  asking.value = true
}
async function confirm() {
  await question.value?.run()
  asking.value = false
}
const askRelease = (s: SeatInfo) => ask({
  title: `Platz von ${s.name} freigeben?`,
  text: 'Der bisherige Zugang verfällt sofort. Mit dem Einladungscode kann dieselbe oder eine andere Person den Platz übernehmen.',
  label: 'Platz freigeben',
  run: () => run('POST', `/seats/${s.seat}/release`, 'Platz freigegeben'),
})
const askRemove = (s: SeatInfo) => ask({
  title: `${s.name} entfernen?`,
  text: game.value?.status === 'running'
    ? 'Das lässt sich nicht rückgängig machen. Der mitgeführte Besitz bleibt als verlorener Schatz liegen. Bleibt nur eine Person übrig, endet die Partie.'
    : 'Der Platz wird wieder frei. Kennt die Person den Code, kann sie erneut beitreten.',
  label: 'Entfernen',
  run: () => run('DELETE', `/seats/${s.seat}`, 'Spieler entfernt'),
})
const askCode = () => ask({
  title: 'Neuen Code erzeugen?',
  text: 'Der alte Code gilt dann nicht mehr. Wer schon mitspielt, bleibt in der Partie.',
  label: 'Neuer Code',
  run: () => run('POST', '/code', 'Neuer Code erzeugt'),
})
const askAbort = () => ask({
  title: 'Partie abbrechen?',
  text: 'Alle Spieler werden getrennt, die Partie lässt sich nicht fortsetzen.',
  label: 'Partie abbrechen',
  run: () => run('POST', '/abort', 'Partie abgebrochen'),
})
const askDelete = () => ask({
  title: 'Partie löschen?',
  text: 'Spielstand, Namen und Logbuch werden endgültig gelöscht.',
  label: 'Endgültig löschen',
  run: () => run('DELETE', '', 'Partie gelöscht'),
})
</script>

<template>
  <p class="back"><a href="#/">Alle Partien</a></p>
  <p v-if="missing">Diese Partie gibt es nicht mehr.</p>
  <template v-else-if="game">
    <div class="head">
      <div>
        <h1>{{ game.title }} <Badge :variant="statusVariant[game.status]">{{ statusText[game.status] }}</Badge></h1>
        <p class="muted">{{ facts }}</p>
      </div>
      <div class="cui-cluster">
        <AppButton v-if="game.status === 'lobby'" :disabled="game.seats.length < 2" :loading="busy" @click="run('POST', '/start', 'Partie gestartet')">Partie starten</AppButton>
        <AppButton v-if="active" variant="outline" @click="askAbort">Partie abbrechen</AppButton>
        <AppButton v-else variant="danger" @click="askDelete">Partie löschen</AppButton>
      </div>
    </div>

    <section v-if="game.code" class="ticket" aria-labelledby="code-title">
      <div>
        <h2 id="code-title">Einladungscode</h2>
        <p class="ticket__code mono">{{ formatCode(game.code) }}</p>
      </div>
      <p class="ticket__hint">
        <template v-if="game.status === 'lobby'">Damit treten die Spieler bei. Sind mindestens zwei da, kannst du starten.</template>
        <template v-else>Nach dem Start gilt der Code nur noch für freigegebene Plätze.</template>
      </p>
      <div class="cui-cluster">
        <AppButton variant="outline" size="sm" @click="copyCode">Kopieren</AppButton>
        <AppButton variant="ghost" size="sm" @click="askCode">Neuer Code</AppButton>
      </div>
    </section>

    <p v-if="game.status === 'finished'" class="result">
      {{ game.winner === null ? 'Die Partie endete ohne Sieger.' : `${nameOf(game.winner)} hat gewonnen.` }}
    </p>
    <p v-else-if="game.waitingFor !== null" class="result">
      Runde {{ game.game?.round }}, wartet auf {{ nameOf(game.waitingFor) }}<template v-if="game.deadline"> bis {{ time(game.deadline) }} Uhr</template>
    </p>

    <section aria-labelledby="seats-title">
      <h2 id="seats-title">Spieler</h2>
      <p v-if="game.seats.length === 0" class="muted">Noch niemand beigetreten</p>
      <ul class="seats">
        <li v-for="s in game.seats" :key="s.seat" class="seat" :class="{ 'seat--turn': s.seat === game.waitingFor, 'seat--out': s.removed }">
          <img :src="shipOf(s.color)" alt="" width="56" height="52">
          <div class="seat__who">
            <h3>{{ s.name }}</h3>
            <StatusDot :status="stateOf(s).status" :label="game.status === 'lobby' && s.ready ? `${stateOf(s).label}, bereit` : stateOf(s).label" />
          </div>
          <p v-if="playerOf(s.seat) && !s.removed" class="seat__has">
            {{ placeText(playerOf(s.seat)!.node, game.kinds) }}, {{ playerOf(s.seat)!.cards }} {{ playerOf(s.seat)!.cards === 1 ? 'Karte' : 'Karten' }}<br>
            {{ hoardText(playerOf(s.seat)!) }}<template v-if="playerOf(s.seat)!.vault">, {{ money(playerOf(s.seat)!.vault) }} in Basra</template>
          </p>
          <div v-if="active && !s.removed" class="cui-cluster seat__do">
            <AppButton v-if="game.status === 'running' && !s.released" variant="ghost" size="sm" @click="askRelease(s)">Freigeben<span class="cui-visually-hidden">: {{ s.name }}</span></AppButton>
            <AppButton variant="ghost" size="sm" @click="askRemove(s)">Entfernen<span class="cui-visually-hidden">: {{ s.name }}</span></AppButton>
          </div>
        </li>
      </ul>
    </section>

    <section v-if="log.length > 0" aria-labelledby="log-title">
      <h2 id="log-title">Logbuch</h2>
      <ol class="log" tabindex="0" aria-labelledby="log-title">
        <li v-for="(line, i) in log" :key="log.length - i"><time class="mono muted">{{ time(line.at) }}</time> {{ line.text }}</li>
      </ol>
    </section>
  </template>

  <Modal v-model="asking" size="sm" :title="question?.title ?? 'Bestätigen'">
    <p>{{ question?.text }}</p>
    <template #footer="{ close }">
      <AppButton variant="ghost" @click="close">Zurück</AppButton>
      <AppButton variant="danger" :loading="busy" @click="confirm">{{ question?.label }}</AppButton>
    </template>
  </Modal>
</template>
