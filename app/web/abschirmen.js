// Nur eine abgeschirmte Seite darf Ton und Bild in eigenen Threads berechnen. Sonst mischt der Haupt-Thread die Musik
// zwischen zwei Bildern, und sie stottert. Das Backend schickt die nötigen Kopfzeilen selbst, GitHub Pages kann das nicht:
// Dort trägt sie dieser Service Worker nach. Die Datei ist beides, Skript der Seite und Service Worker.
if (typeof document === 'undefined') {
  self.addEventListener('install', () => self.skipWaiting())
  self.addEventListener('activate', (e) => e.waitUntil(self.clients.claim()))
  self.addEventListener('fetch', (e) => {
    // Fremde Server antworten der App mit CORS, das genügt
    if (new URL(e.request.url).origin !== location.origin) return
    e.respondWith(fetch(e.request).then((r) => {
      if (r.status === 0) return r
      const headers = new Headers(r.headers)
      headers.set('Cross-Origin-Opener-Policy', 'same-origin')
      headers.set('Cross-Origin-Embedder-Policy', 'require-corp')
      return new Response([204, 304].includes(r.status) ? null : r.body, { status: r.status, statusText: r.statusText, headers })
    }))
  })
} else if (!window.crossOriginIsolated && window.isSecureContext && navigator.serviceWorker) {
  // Einmal neu laden, damit die Seite selbst schon durch den Service Worker kommt. Klappt es nicht, läuft sie ohne ihn weiter.
  const again = () => {
    try {
      if (sessionStorage.getItem('abgeschirmt')) return
      sessionStorage.setItem('abgeschirmt', '1')
    } catch {
      return
    }
    // Wer schon spielt, wird nicht herausgerissen. Beim nächsten Besuch gilt es dann von Anfang an
    if (performance.now() < 8000) location.reload()
  }
  if (navigator.serviceWorker.controller) again()
  else navigator.serviceWorker.addEventListener('controllerchange', again, { once: true })
  navigator.serviceWorker.register('abschirmen.js').catch(() => {})
}
