import { useToast } from 'civic-ui'
import { ref } from 'vue'

/** `null` solange unbekannt, danach ob eine Anmeldung besteht */
export const loggedIn = ref<boolean | null>(null)

const MESSAGES: Record<string, string> = {
  login_failed: 'Name oder Passwort stimmt nicht.',
  rate_limited: 'Zu viele Versuche. Bitte in 15 Minuten erneut probieren.',
  too_few_players: 'Zum Start braucht es mindestens zwei Spieler.',
  not_in_lobby: 'Die Partie läuft bereits oder ist beendet.',
  not_running: 'Die Partie läuft nicht.',
  game_over: 'Die Partie ist bereits beendet.',
  not_found: 'Die Partie oder der Platz existiert nicht mehr.',
  invalid: 'Die Eingabe ist ungültig.',
  origin: 'Diese Adresse passt nicht zur eingestellten PUBLIC_URL des Servers.',
}

export async function api<T>(method: 'GET' | 'POST' | 'DELETE', path: string, body?: unknown): Promise<T> {
  let response: Response
  try {
    response = await fetch(`/api/admin${path}`, {
      method,
      ...(body !== undefined && { headers: { 'content-type': 'application/json' }, body: JSON.stringify(body) }),
    })
  } catch {
    throw new Error('Der Server ist nicht erreichbar.')
  }
  const data = await response.json().catch(() => ({}))
  if (response.ok) return data as T
  if (data.error === 'login_required') {
    loggedIn.value = false
    throw new Error('Die Anmeldung ist abgelaufen.')
  }
  throw new Error(MESSAGES[data.error] ?? 'Das hat nicht geklappt. Näheres steht im Server-Log.')
}

export const message = (error: unknown) => (error instanceof Error ? error.message : String(error))

const { success, warning, danger } = useToast()
/** Die Typen von civic-ui 1.3.1 verlangen das laut Doku freiwillige zweite Argument. */
export const notify = {
  success: (text: string) => success(text, {}),
  warning: (text: string) => warning(text, {}),
  error: (error: unknown) => danger(message(error), {}),
}
