/**
 * Rebuild the new indexed training targets. Requires Node and @resvg/resvg-js 2.6.2.
 * The ready-made training arrays are also provided so the font build stays offline.
 * Run here once to produce out/drawings.json, then run python build.py.
 */
import fs from 'node:fs'
import { fileURLToPath } from 'node:url'
import { Resvg } from '@resvg/resvg-js'
import { art, range } from './studio.mjs'
process.chdir(fileURLToPath(new URL('.', import.meta.url)))
for (const name of process.argv.includes('--drivers')
  ? ['vehicles']
  : ['vehicles', 'wonders', 'wild', 'workshop', 'plants', 'market', 'travel', 'myth', 'home', 'supplement']) {
  await import('./' + name + '.mjs')
}
const M = process.argv.includes('--hd') ? 84 : 48,
  N = M * 4
const clamp = (x) => Math.max(0, Math.min(255, Math.round(x)))
const lum = (p) => 0.29 * p[0] + 0.52 * p[1] + 0.19 * p[2]
function encode({ body, name, box = '0 0 100 100', source = 'studio' }) {
  const head = `<svg xmlns="http://www.w3.org/2000/svg" width="${N}" height="${N}" viewBox="${box}">`
  const { pixels } = new Resvg(head + body + '</svg>', { font: { loadSystemFonts: false } }).render()
  const off = (x, y) => (x + N * y) * 4
  let x0 = N,
    y0 = N,
    x1 = -1,
    y1 = -1
  for (let y = 0; y < N; y++)
    for (let x = 0; x < N; x++)
      if (pixels[off(x, y) + 3] >= 128) {
        x0 = Math.min(x0, x)
        x1 = Math.max(x1, x)
        y0 = Math.min(y0, y)
        y1 = Math.max(y1, y)
      }
  if (x1 <= x0 || y1 <= y0) throw Error('empty source ' + name)
  const span = Math.max(x1 + 1 - x0, y1 + 1 - y0),
    dx = (x0 + x1 + 1 - span) * 0.5,
    dy = (y0 + y1 + 1 - span) * 0.5
  const raw = range(M * M).map((p) => {
    const x = p % M,
      y = Math.floor(p / M)
    let a = 0,
      r = 0,
      g = 0,
      b = 0
    for (let v = 0.125; v < 1; v += 0.25)
      for (let u = 0.125; u < 1; u += 0.25) {
        const i = Math.floor(dx + ((x + u) * span) / M),
          j = Math.floor(dy + ((y + v) * span) / M)
        if (i < 0 || j < 0 || i >= N || j >= N) continue
        const k = off(i, j)
        a += pixels[k + 3]
        r += pixels[k]
        g += pixels[k + 1]
        b += pixels[k + 2]
      }
    if (a < 16 * 110) return null
    return [r, g, b].map((z) => clamp((z * 255) / a))
  })
  const at = (x, y) => (x >= 0 && x < M && y >= 0 && y < M ? raw[x + y * M] : null)
  const colors = raw.map((col, p) => {
    if (!col) return null
    const x = p % M,
      y = Math.floor(p / M),
      lo = lum(col)
    const upper = !at(x - 1, y) || !at(x, y - 1)
    const lower = !at(x + 1, y) || !at(x, y + 1)
    const shade = lower ? 0.22 : 0
    const edge = upper && !lower && lo > 74 ? 0.26 : 0
    return col.map((c, i) =>
      clamp(
        (lo + 1.085 * (c - lo)) * (1 - shade - edge) + [20, 14, 49][i] * shade + [250, 249, 215][i] * edge,
      ),
    )
  })
  const hist = new Map()
  for (const col of colors)
    if (col) {
      const key = col.join(',')
      if (!hist.has(key)) hist.set(key, { color: col, count: 0 })
      hist.get(key).count++
    }
  const members = [...hist.values()].sort((a, b) => b.count - a.count)
  const dist = (u, v) => (u[0] - v[0]) ** 2 + 1.25 * (u[1] - v[1]) ** 2 + 0.92 * (u[2] - v[2]) ** 2
  const means = [members[0].color]
  while (means.length < 7) {
    let next = null,
      score = 170
    for (const { color, count } of members) {
      const s = Math.min(...means.map((m) => dist(color, m))) * count ** 0.47
      if (s > score) {
        score = s
        next = color
      }
    }
    if (next == null) break
    means.push(next)
  }
  let palette = []
  for (let k = 0; k < 9; k++) {
    const sums = means.map(() => [0, 0, 0, 0])
    for (const atom of members) {
      const scores = means.map((c) => dist(atom.color, c))
      const j = scores.indexOf(Math.min(...scores))
      atom.id = j + 1
      for (let ch = 0; ch < 3; ch++) sums[j][ch] += atom.color[ch] * atom.count
      sums[j][3] += atom.count
    }
    for (let i = 0; i < sums.length; i++)
      if (sums[i][3]) means[i] = sums[i].slice(0, 3).map((t) => clamp(t / sums[i][3]))
    palette = sums.map((s, i) => (s[3] ? means[i] : null))
  }
  const mapping = palette.map((c, i) => (c ? palette.slice(0, i + 1).filter(Boolean).length : 0))
  const indices = Buffer.from(colors.map((c) => (c ? mapping[hist.get(c.join(',')).id - 1] : 0)))
  if (palette.filter(Boolean).length < 2) throw Error('monochrome ' + name)
  return [M, palette.filter(Boolean), indices.toString('base64')]
}
const baked = []
const existing = new Set(JSON.parse(fs.readFileSync('../atlas/out/vocab.json')).objects.map(([key]) => key))
for (const item of art) {
  if (existing.has(item.name)) throw Error('duplicate ' + item.name)
  existing.add(item.name)
  const shape = encode(item)
  const { body, box, ...meta } = item
  baked.push({ ...meta, source: item.source || 'studio', shape })
}
fs.mkdirSync('out', { recursive: true })
if (process.argv.includes('--drivers')) {
  fs.writeFileSync(
    M === 84 ? 'out/drivers84.json' : 'out/drivers.json',
    JSON.stringify(Object.fromEntries(baked.map((r) => [r.name, r.shape]))) + '\n',
  )
} else fs.writeFileSync(M === 84 ? 'out/drawings84.json' : 'out/drawings.json', JSON.stringify(baked) + '\n')
console.log('Registered', baked.length, 'new training targets.')
