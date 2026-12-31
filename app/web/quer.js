// Android dreht im Vollbild von selbst, auch mit Ausrichtungssperre. Auf dem iPhone gibt es das nicht, dort bleibt nur die Bitte.
const button = document.querySelector('#quer button')
if (document.fullscreenEnabled && screen.orientation?.lock) {
  button.hidden = false
  button.addEventListener('click', async () => {
    try {
      await document.documentElement.requestFullscreen({ navigationUI: 'hide' })
      await screen.orientation.lock('landscape')
    } catch {
      button.hidden = true
    }
  })
}
