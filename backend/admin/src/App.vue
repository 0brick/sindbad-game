<script setup lang="ts">
import { AppButton, ToastContainer } from 'civic-ui'
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import logo from '../../../assets/images/ui/logo.svg'
import { api, loggedIn, notify } from './api.ts'
import GamesView from './GamesView.vue'
import GameView from './GameView.vue'
import LoginView from './LoginView.vue'

const main = ref<HTMLElement>()
const hash = ref(location.hash)
const onHash = () => { hash.value = location.hash }
const gameId = computed(() => Number(/^#\/partie\/(\d+)$/.exec(hash.value)?.[1] ?? 0))

onMounted(async () => {
  addEventListener('hashchange', onHash)
  try {
    await api('GET', '/me')
    loggedIn.value = true
  } catch (error) {
    if (loggedIn.value === null) {
      loggedIn.value = false
      notify.error(error)
    }
  }
})
onBeforeUnmount(() => removeEventListener('hashchange', onHash))

// Nach einem Seitenwechsel beginnt auch der Screenreader oben.
watch([gameId, loggedIn], async (_now, before) => {
  if (before[1] === null) return
  await nextTick()
  main.value?.focus()
})

async function logout() {
  try {
    await api('POST', '/logout')
    loggedIn.value = false
  } catch (error) {
    notify.error(error)
  }
}
</script>

<template>
  <LoginView v-if="loggedIn === false" />
  <template v-else-if="loggedIn">
    <header class="bar">
      <div class="cui-container bar__inner">
        <a href="#/" class="bar__logo"><img :src="logo" alt="Sindbad, alle Partien" width="140" height="40"></a>
        <AppButton variant="ghost" size="sm" @click="logout">Abmelden</AppButton>
      </div>
    </header>
    <main ref="main" tabindex="-1" class="cui-container page">
      <GameView v-if="gameId" :id="gameId" :key="gameId" />
      <GamesView v-else />
    </main>
  </template>
  <ToastContainer />
</template>
