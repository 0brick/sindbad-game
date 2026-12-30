import { along, PIXELS } from './dress.ts'
import type { Figure, Manifest, Plan, Point } from './types.ts'

export type Ware = 'perle' | 'elfenbein' | 'ambra' | 'diamant'

export interface RenderOptions {
  manifest: Manifest
  /** Adresse eines Bildes, z. B. `(file) => '/images/' + file` */
  href: (file: string) => string
  /** Noch nicht besiegte Figuren mit ihrem Feld. Standard: alle auf ihren Startfeldern */
  figures?: Partial<Record<Figure, string>>
  /** Preise in Miskhals je Stadt, z. B. aus `buyPrices` und `basraPrices` */
  prices?: Record<string, Partial<Record<Ware, number>>>
  /** Städte, in denen man Abenteuer erzählen kann */
  stories?: string[]
  /** Vorsatz für Kennungen, falls mehrere Pläne auf einer Seite stehen */
  id?: string
}

export const figureImage: Record<Figure, string> = {
  'spider': 'spielsteine/spinne', 'giant': 'spielsteine/riese', 'genie': 'spielsteine/geist', 'serpent': 'spielsteine/seeschlange',
  'pirates-1': 'spielsteine/pirat', 'pirates-2': 'spielsteine/pirat', 'pirates-3': 'spielsteine/pirat', 'pirates-4': 'spielsteine/pirat',
}

const n = (v: number) => String(Math.round(v * 10) / 10)
const escape = (s: string) => s.replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`)
const px = (p: Point) => `${n(p[0] * PIXELS)} ${n(p[1] * PIXELS)}`
const shape = (rings: Point[][]) => rings.map((ring) => `M${ring.map(px).join('L')}Z`).join('')

/** Lage eines Felds in der Ausgabe, für Schiffe, Ringe und Klickflächen */
export const position = (plan: Plan, id: string): Point => [plan.nodes[id]!.x * PIXELS, plan.nodes[id]!.y * PIXELS]

/** Pfad für eine Fahrt über mehrere Felder, z. B. für `offset-path` oder `getPointAtLength` */
export function voyage(plan: Plan, path: string[]): string {
  return path.slice(1).reduce((d, to, i) => {
    const l = plan.routes.find((x) => x.from === path[i] && x.to === to)
    const p = px([plan.nodes[to]!.x, plan.nodes[to]!.y])
    return l ? `${d}L${px(l.start)}Q${px(l.bend)} ${px(l.end)}L${p}` : `${d}L${p}`
  }, `M${px([plan.nodes[path[0]!]!.x, plan.nodes[path[0]!]!.y])}`)
}

/** Zeichnet den Plan als eigenständiges SVG. Schiffe, Ringe und Schätze legt die Anwendung darüber. */
export function render(plan: Plan, options: RenderOptions): string {
  const { manifest, href, figures = plan.figures, prices = {}, stories = ['nhill', 'ayr', 'souan'], id = 'plan' } = options
  const w = plan.width * PIXELS, h = plan.height * PIXELS, k = plan.scale, key = escape(id)
  const image = (asset: string, [x, y]: Point, scale = k, turn = 0, attributes = '') => {
    const a = manifest[asset]
    if (!a) throw new Error(`image ${asset} is not in the manifest`)
    const [ax, ay] = a.anker ?? [a.breite / 2, a.hoehe / 2], X = x * PIXELS, Y = y * PIXELS
    return `<image${attributes} href="${escape(href(a.datei ?? a.bilder![0]!))}" x="${n(X - ax * scale)}" y="${n(Y - ay * scale)}" width="${n(a.breite * scale)}" height="${n(a.hoehe * scale)}"${turn ? ` transform="rotate(${n(turn)} ${n(X)} ${n(Y)})"` : ''}/>`
  }
  const tile = (name: string, asset: string) => `<pattern id="${key}-${name}" width="256" height="256" patternUnits="userSpaceOnUse"><image data-asset="${asset}" href="${escape(href(manifest[asset]!.datei ?? manifest[asset]!.bilder![0]!))}" width="256" height="256"/></pattern>`
  const land = shape(plan.desert), jungle = shape(plan.jungle), coast = land + jungle
  const line = (d: string, color: string, width: number, more = '') => `<path d="${d}" fill="none" stroke="${color}" stroke-width="${n(width * k)}" stroke-linejoin="round" stroke-linecap="round"${more}/>`
  const out: string[] = []

  out.push(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" width="${w}" height="${h}"><defs>`,
    tile('water', 'spielplan/wasser'), tile('sand', 'spielplan/boden-sand'), tile('jungle', 'spielplan/boden-dschungel'),
    `<clipPath id="${key}-frame"><rect width="${w}" height="${h}"/></clipPath><clipPath id="${key}-land"><path d="${land}"/></clipPath></defs><g clip-path="url(#${key}-frame)">`,
    `<rect width="${w}" height="${h}" fill="url(#${key}-water)"/>`)

  // Küste: Flachwasser, Brandung, Felskante, Boden
  out.push(line(coast, '#8fd0c4', 74, ' opacity=".28"'), line(coast, '#a9dccb', 44, ' opacity=".45"'), line(coast, '#eef7ea', 21, ' opacity=".9"'), line(coast, '#7dbfb9', 13),
    `<path d="${coast}" transform="translate(0 ${n(9 * k)})" fill="#8a5a3a" stroke="#241a26" stroke-width="${n(5 * k)}" stroke-linejoin="round"/>`,
    `<path d="${land}" fill="url(#${key}-sand)" stroke="#241a26" stroke-width="${n(4.5 * k)}" stroke-linejoin="round"/>`,
    `<g clip-path="url(#${key}-land)">${line(land, '#b97a42', 15, ' opacity=".55"')}</g>`,
    `<path d="${jungle}" fill="url(#${key}-jungle)" stroke="#2c4a2a" stroke-width="${n(4 * k)}" stroke-linejoin="round"/>`)

  for (const c of Object.values(plan.basins)) out.push(`<circle cx="${n(c[0] * PIXELS)}" cy="${n(c[1] * PIXELS)}" r="${n(80 * k)}" fill="#8cc7c4" stroke="#241a26" stroke-width="${n(5 * k)}"/><circle cx="${n(c[0] * PIXELS)}" cy="${n(c[1] * PIXELS)}" r="${n(64 * k)}" fill="none" stroke="#d8efe6" stroke-width="${n(3 * k)}" stroke-dasharray="${n(34 * k)} ${n(22 * k)}"/>`)

  out.push('<g class="routes">')
  for (const l of plan.routes) {
    const d = `M${px(l.start)}Q${px(l.bend)} ${px(l.end)}`, m = along(l, 0.5), a = along(l, 0.49), b = along(l, 0.51)
    out.push(line(d, '#d9f0e4', 9, ' opacity=".35"'), line(d, '#23407a', 5, ` stroke-dasharray="${n(13 * k)} ${n(12 * k)}"`), image('spielplan/seeweg-pfeil', m, k * 0.95, (Math.atan2(b[1] - a[1], b[0] - a[0]) * 180) / Math.PI))
  }
  out.push('</g>')

  // Häuser, Inseln und Schmuck; der Bogen einer Stadt liegt vor den Häusern
  for (const s of plan.sprites) out.push(image(s.asset, [s.x, s.y], s.scale, s.turn))
  for (const [city, c] of Object.entries(plan.basins)) {
    const [sx, sy] = plan.nodes[city]!.sea!, up = sy < -0.3, known = `spielplan/bogen-${city}-unten` in manifest
    const angle = (Math.atan2(sy, sx) * 180) / Math.PI
    out.push(image(known ? `spielplan/bogen-${city}-${up ? 'oben' : 'unten'}` : 'spielplan/bogen-leer', c, k, known && up ? angle + 90 : angle - 90))
  }

  for (const [city, p] of Object.entries(plan.tags)) {
    const list = Object.entries(prices[city] ?? {}) as [Ware, number][], rows = Math.ceil(list.length / 2), wide = list.length > 1 ? 2 : 1
    list.forEach(([ware, price], i) => {
      const x = p[0] + ((i % 2) - (wide - 1) / 2) * 63 * k, y = p[1] + (Math.floor(i / 2) - (rows - 1) / 2) * 22 * k
      out.push(image('spielplan/preisschild', [x, y], k * 0.96), image(`waren/${ware}-1`, [x - 21 * k, y - 1 * k], k * 0.56),
        `<text x="${n((x + 9 * k) * PIXELS)}" y="${n((y + 3.4 * k) * PIXELS)}" font-size="${n(19 * k)}" font-weight="700" font-family="Georgia,'Times New Roman',serif" text-anchor="middle" fill="#3a2430">${price.toLocaleString('de-DE')}</text>`)
    })
    if (stories.includes(city)) out.push(image('spielplan/erzaehlort', [p[0], p[1] + (rows * 11 + 17) * k], k * 0.8))
  }

  out.push('<g class="figures">')
  for (const [figure, node] of Object.entries(figures) as [Figure, string][]) {
    const at = plan.nodes[node]
    if (at) out.push(image(figureImage[figure], figure.startsWith('pirates') ? [at.x + 27 * k, at.y + 9 * k] : [at.x, at.y - 1 * k], k * (figure.startsWith('pirates') ? 0.62 : 0.86), 0, ` data-figure="${figure}"`))
  }
  out.push('</g></g>')

  // Rahmen
  out.push(`<rect x="7" y="7" width="${w - 14}" height="${h - 14}" fill="none" stroke="#1d2547" stroke-width="14"/><rect x="15" y="15" width="${w - 30}" height="${h - 30}" fill="none" stroke="#e0a83a" stroke-width="3"/>`)
  for (const [x, y, turn] of [[0, 0, 0], [w, 0, 90], [w, h, 180], [0, h, 270]] as const) out.push(`<image href="${escape(href(manifest['spielplan/rand-ecke']!.datei!))}" width="96" height="96" transform="translate(${x} ${y}) rotate(${turn})"/>`)
  return `${out.join('')}</svg>`
}
