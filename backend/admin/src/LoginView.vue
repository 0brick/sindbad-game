<script setup lang="ts">
import { Alert, AppButton, TextInput } from 'civic-ui'
import { ref } from 'vue'
import scene from '../../../assets/images/szenen/titel.svg'
import logo from '../../../assets/images/ui/logo.svg'
import { api, loggedIn, message } from './api.ts'

const user = ref('')
const password = ref('')
const error = ref('')
const busy = ref(false)

async function submit() {
  busy.value = true
  error.value = ''
  try {
    await api('POST', '/login', { user: user.value, password: password.value })
    loggedIn.value = true
  } catch (e) {
    error.value = message(e)
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <main class="login" :style="{ backgroundImage: `url(${scene})` }">
    <form class="login__panel" @submit.prevent="submit">
      <img :src="logo" alt="Sindbad" width="210" height="60">
      <h1>Anmeldung Spielleitung</h1>
      <Alert v-if="error" variant="danger">{{ error }}</Alert>
      <TextInput v-model="user" label="Name" name="username" autocomplete="username" required />
      <TextInput v-model="password" label="Passwort" name="password" type="password" autocomplete="current-password" required />
      <AppButton type="submit" block :loading="busy">Anmelden</AppButton>
    </form>
  </main>
</template>
