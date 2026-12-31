// Die Übersicht unter /viewgame läuft ohne Eingaben, sonst ginge der Bildschirm nach ein paar Minuten aus.
// Browser erlauben das nur über https:// und auf dem eigenen Rechner.
if (/\/viewgame\/?$/.test(location.pathname)) {
  const stay = () => {
    if (document.visibilityState === 'visible') navigator.wakeLock?.request('screen').catch(() => {})
  }
  document.addEventListener('visibilitychange', stay)
  stay()
}
