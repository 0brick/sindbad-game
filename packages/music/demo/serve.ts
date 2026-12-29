/** Hörprobe: node demo/serve.ts, dann http://127.0.0.1:5180 öffnen. Nur lokal erreichbar. */
import { createServer } from 'node:http'
import { readFile } from 'node:fs/promises'
import { stripTypeScriptTypes } from 'node:module'
import { join } from 'node:path'

const root = join(import.meta.dirname, '..')
const types: Record<string, string> = { html: 'text/html; charset=utf-8', ts: 'text/javascript; charset=utf-8', webm: 'audio/webm' }
const port = Number(process.env.PORT ?? 5180)

createServer(async (req, res) => {
  const path = new URL(req.url ?? '/', 'http://localhost').pathname
  const file = path === '/' ? 'demo/index.html' : path.slice(1)
  // Nur die Ordner der Hörprobe, keine weiteren Unterordner und keine Punkte im Pfad
  const m = /^(demo|demo\/voice|src|assets)\/[a-z-]+(?:\.[a-z-]+)?\.(html|ts|webm)$/.exec(file)
  try {
    if (!m) throw new Error('nicht erlaubt')
    const data = await readFile(join(root, file))
    res.writeHead(200, { 'content-type': types[m[2]], 'cache-control': 'no-cache' })
    res.end(m[2] === 'ts' ? stripTypeScriptTypes(data.toString()) : data)
  } catch {
    res.writeHead(404).end()
  }
}).listen(port, '127.0.0.1', () => console.log(`Hörprobe: http://127.0.0.1:${port}`))
