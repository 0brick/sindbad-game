import { onBeforeUnmount, onMounted } from 'vue'

/** Ruft `load` sofort und dann regelmäßig auf, solange die Seite sichtbar ist. */
export function usePolling(load: () => Promise<void>, ms: number) {
  let timer: ReturnType<typeof setInterval>
  const tick = () => { if (!document.hidden) void load() }
  onMounted(() => {
    tick()
    timer = setInterval(tick, ms)
    document.addEventListener('visibilitychange', tick)
  })
  onBeforeUnmount(() => {
    clearInterval(timer)
    document.removeEventListener('visibilitychange', tick)
  })
}
