import { applyPalette, configureI18n, generatePalette, initColorMode } from 'civic-ui'
import { de } from 'civic-ui/locales'
import { createApp } from 'vue'
import App from './App.vue'
import './style.css'

configureI18n(de)
// Meer und Segel aus dem Titelbild
applyPalette(generatePalette({ primary: '#17444d', accent: '#e9b44c', danger: '#b3372b' }))
initColorMode({ default: 'auto' })
createApp(App).mount('#app')
