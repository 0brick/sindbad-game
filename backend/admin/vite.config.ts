import vue from '@vitejs/plugin-vue'
import { fileURLToPath } from 'node:url'
import { defineConfig } from 'vite'

export default defineConfig({
  base: '/admin/',
  plugins: [vue()],
  server: {
    // Für die Entwicklung PUBLIC_URL=http://localhost:5173 setzen, sonst lehnt der Server die Herkunft ab.
    proxy: { '/api': 'http://localhost:8080' },
    // Die Bilder des Spiels liegen im Repo unter assets/.
    fs: { allow: [fileURLToPath(new URL('../..', import.meta.url))] },
  },
})
