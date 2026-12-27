/**
 * Original vector-illustration primitives for the training corpus.
 * Everything in the authored collection uses the same 100-unit artboard.
 * These helpers never run in a font or a player.
 */
export const art = []
export const range = (n) => Array.from({ length: n }, (_, i) => i)
export const repeat = (n, draw) => range(n).map(draw).join('')
export const polar = (a, r, x = 50, y = 50) => [
  x + r * Math.cos((a * Math.PI) / 180),
  y + r * Math.sin((a * Math.PI) / 180),
]
export const rect = (x, y, w, h, c, r = 0) =>
  `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="#${c}" rx="${r}"/>`
export const oval = (x, y, w, h, c) => `<ellipse cx="${x}" cy="${y}" rx="${w}" ry="${h}" fill="#${c}"/>`
export const dot = (x, y, r, c) => oval(x, y, r, r, c)
export const poly = (c, ...xy) => `<polygon points="${xy.flat().join(' ')}" fill="#${c}"/>`
export const path = (c, d) => `<path fill="#${c}" d="${d}"/>`
export const trace = (c, w, d) =>
  `<path fill="none" stroke="#${c}" stroke-linejoin="round" stroke-linecap="round" stroke-width="${w}" d="${d}"/>`
export const line = (c, w, ...p) => trace(c, w, 'M' + p.flat().join(' '))
export const group = (tr, content) => `<g transform="${tr}">${content}</g>`
export const spin = (angle, x, y, content) => group(`rotate(${angle} ${x} ${y})`, content)
export const place = (cx, cy, scale, content) =>
  group(`translate(${cx} ${cy}) scale(${scale}) translate(-50 -50)`, content)
export const flip = (content) => group('translate(100 0) scale(-1 1)', content)
export const both = (content) => content + flip(content)
export const star = (x, y, r, c, points = 5, k = 0.49, angle = -90) =>
  poly(c, ...range(points * 2).map((i) => polar(angle + (i * 180) / points, i % 2 ? r * k : r, x, y)))
export const ngon = (x, y, r, c, n = 6, angle = 0) =>
  poly(c, ...range(n).map((i) => polar(angle + (i * 360) / n, r, x, y)))
export const wheel = (x, y, r, material = '20213d', hub = 'cfdeed') =>
  dot(x, y, r, material) + dot(x, y, r * 0.58, hub) + dot(x, y, r * 0.25, material)
export const eye = (x, y, r = 4, c = '19162c') =>
  dot(x, y, r, c) + (r >= 4 ? dot(x - r * 0.3, y - r * 0.3, r * 0.32, 'ffffff') : '')
export const pair = (x, y, r = 4, c) => both(eye(x, y, r, c))
export const ice = 'cdfaff',
  white = 'fff8e1',
  cream = 'ffda95',
  gold = 'ffaf29',
  rust = 'b94829',
  orange = 'ff7834',
  pink = 'ff7192',
  rose = 'bc2955',
  wine = '662043',
  red = 'eb3f48',
  ink = '211a36',
  night = '343550',
  steel = '657396',
  chrome = '98bad6',
  aqua = '39d5ec',
  sky = '348cec',
  sea = '283f9f',
  teal = '0d7377',
  lime = 'a5e44b',
  green = '38b65a',
  pine = '176258',
  mint = '64eead',
  earth = '764036',
  wood = 'ac6837',
  sand = 'e5ab6b',
  violet = '8242d2',
  lilac = 'c38aff',
  grape = '432875'
export function add(term, body, category = 'Objects', scene = 'room', tier = 2, altitude = 0) {
  const [name, ...aliases] = term.split('|')
  if (!/^[a-z][a-z-]*$/.test(name)) throw new Error('Invalid name ' + name)
  if (!body || /undefined|NaN/.test(body)) throw new Error('Invalid body of ' + name)
  art.push({ name, aliases, body, category, scene, tier, altitude })
}
