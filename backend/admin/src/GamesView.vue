<script setup lang="ts">
import { AppButton, Badge, DataTable, EmptyState, Modal, Select, Switch, TextInput } from 'civic-ui'
import { ref } from 'vue'
import type { GameSummary, NewGame } from '../../src/server/games.ts'
import { api, notify } from './api.ts'
import { usePolling } from './poll.ts'
import { dateTime, formatCode, shipOf, statusText, statusVariant } from './texts.ts'

const games = ref<GameSummary[] | null>(null)
let failed = false
usePolling(async () => {
  try {
    games.value = await api('GET', '/games')
    failed = false
  } catch (error) {
    if (!failed) notify.error(error)
    failed = true
  }
}, 5000)

const columns = [
  { key: 'title', label: 'Partie' },
  { key: 'status', label: 'Status' },
  { key: 'seats', label: 'Spieler' },
  { key: 'code', label: 'Code' },
  { key: 'updatedAt', label: 'Letzte Aktivität' },
]

const open = ref(false)
const busy = ref(false)
const title = ref('')
const maxSeats = ref('5')
const turnMinutes = ref('0')
const mutualChallenge = ref(false)
const strictAdventures = ref(false)
const seatOptions = ['2', '3', '4', '5']
const limitOptions = [
  { value: '0', label: 'Kein Limit' },
  ...[2, 5, 10, 30].map((n) => ({ value: String(n), label: `${n} Minuten` })),
  { value: '1440', label: '1 Tag' },
]

async function create() {
  busy.value = true
  try {
    const body: NewGame = {
      title: title.value,
      maxSeats: Number(maxSeats.value),
      turnMinutes: Number(turnMinutes.value) || null,
      variants: { mutualChallenge: mutualChallenge.value, strictAdventures: strictAdventures.value },
    }
    const game = await api<GameSummary>('POST', '/games', body)
    open.value = false
    location.hash = `#/partie/${game.id}`
  } catch (error) {
    notify.error(error)
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <div class="head">
    <h1>Partien</h1>
    <AppButton @click="open = true">Partie erstellen</AppButton>
  </div>

  <EmptyState
    v-if="games?.length === 0"
    title="Noch keine Partie"
    text="Erstelle eine Partie und gib den Einladungscode an die Mitspieler weiter."
    :heading-level="2"
  />
  <DataTable
    v-else
    :columns="columns"
    :rows="games ?? []"
    :loading="games === null"
    :row-link="(row: object) => `#/partie/${(row as GameSummary).id}`"
    caption="Alle Partien, zuletzt aktive zuerst"
  >
    <template #cell-status="{ row }">
      <Badge :variant="statusVariant[(row as GameSummary).status]">{{ statusText[(row as GameSummary).status] }}</Badge>
    </template>
    <template #cell-seats="{ row }">
      <span class="fleet">
        <img v-for="s in (row as GameSummary).seats.filter((x) => !x.removed)" :key="s.seat" :src="shipOf(s.color)" :alt="s.name" :title="s.name" width="28" height="26">
        <span>{{ (row as GameSummary).seats.filter((x) => !x.removed).length }} von {{ (row as GameSummary).maxSeats }}</span>
      </span>
    </template>
    <template #cell-code="{ row }">
      <span v-if="(row as GameSummary).code" class="mono">{{ formatCode((row as GameSummary).code!) }}</span>
      <span v-else class="muted">abgelaufen</span>
    </template>
    <template #cell-updatedAt="{ row }">{{ dateTime((row as GameSummary).updatedAt) }}</template>
  </DataTable>

  <Modal v-model="open" title="Partie erstellen">
    <form id="new-game" class="cui-stack" @submit.prevent="create">
      <TextInput v-model="title" label="Titel" maxlength="60" required hint="Nur zur Unterscheidung, die Spieler sehen ihn beim Beitritt." />
      <div class="pair">
        <Select v-model="maxSeats" label="Plätze" :options="seatOptions" />
        <Select v-model="turnMinutes" label="Zeitlimit je Zug" :options="limitOptions" />
      </div>
      <p class="muted">Läuft das Limit ab, spielt der Server vorsichtig weiter: würfeln, ablehnen, aufgeben.</p>
      <Switch v-model="mutualChallenge" label="Beidseitige Herausforderung" hint="Auch wer schon auf der Insel steht, darf zum Zweikampf fordern." />
      <Switch v-model="strictAdventures" label="Strenge Abenteuer" hint="Wer bei Lebensgefahr würfelt, behält die Karte nur bei Erfolg." />
    </form>
    <template #footer="{ close }">
      <AppButton variant="ghost" @click="close">Abbrechen</AppButton>
      <AppButton type="submit" form="new-game" :loading="busy">Erstellen</AppButton>
    </template>
  </Modal>
</template>
