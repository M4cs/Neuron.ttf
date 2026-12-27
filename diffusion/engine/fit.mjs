import {motionClasses,movement,strides} from './motion.mjs'
import { typedSingles, scatter } from './columns.mjs'
import {nestedFit,nestedViews} from './nested.mjs'
import {quadFit} from './quartets.mjs'
import {table} from '../type.mjs'
/**
 * Fit contact geometry from a learned low-frequency response, then emit
 * separable inverse maps as ordinary GSUB lookups. Only scalar geometry is
 * retained. No masks, examples, or precomposited images enter the font.
 */
import { Bytes, range, invariant } from '../../glyph/binary.mjs'
import { lig, reverse } from '../type.mjs'

const min = Math.min,
  max = Math.max,
  round = Math.round,
  abs = Math.abs
const clamp = (x, a, b) => max(a, min(b, x))
const rank = (a, f) => (a.length ? a.sort((x, y) => x - y)[round((a.length - 1) * f)] : 0)
const sq = (x) => x * x

function bounds(A, W, H) {
  const rows = new Int32Array(H),
    cols = new Int32Array(W),
    top = Array(W).fill(H),
    bottom = Array(W).fill(-1)
  let count = 0
  for (let p = 0; p < A.length; p++) {
    if (A[p] < 5) continue
    const y = (p / W) | 0,
      x = p % W
    count++
    rows[y]++
    cols[x]++
    if (y < top[x]) top[x] = y
    if (y > bottom[x]) bottom[x] = y
  }
  const cut = (axis, frac, end = false) => {
    let v = 0
    for (let i = 0; i < axis.length; i++) {
      const j = end ? axis.length - 1 - i : i
      if ((v += axis[j]) > count * frac) return j
    }
    return axis.length >> 1
  }
  const x0 = cut(cols, 0.005),
    x1 = cut(cols, 0.005, true),
    y0 = cut(rows, 0.004),
    y1 = cut(rows, 0.004, true)
  const width = max(1, x1 - x0 + 1),
    height = max(1, y1 - y0 + 1)
  const mx = (x0 + x1) / 2,
    my = (y0 + y1) / 2
  const edge = (axis, cx, radius, f) => {
    const band = []
    for (let x = max(0, Math.ceil(cx - radius)); x <= min(W - 1, cx + radius); x++) {
      if (top[x] + 1 <= bottom[x]) band.push(axis[x])
    }
    return rank(band, f)
  }
  return {
    x0,
    x1,
    y0,
    y1,
    width,
    height,
    mx,
    my,
    count,
    top,
    bottom,
    edge,
    rows,
    cols,
    atTop: (x, r, f = 0.5) => edge(top, x, r, f),
    atBottom: (x, r, f = 0.5) => edge(bottom, x, r, f),
  }
}

function face(A, W, H, b) {
  const { x0, x1, y0, y1, mx, width: w, height: h, atTop } = b
  // Vertical mirror agreement distinguishes a face seen from the front
  // from a side view. Give more weight to the area above the shoulders.
  let agree = 0,
    total = 0
  for (let y = y0; y <= y1; y++) {
    const weight = y < y0 + 0.47 * h ? 1.5 : 0.6
    for (let x = x0; x <= mx; x++) {
      const v = A[y * W + x],
        u = A[y * W + x0 + x1 - x]
      if (max(v, u) < 5) continue
      if (min(v, u) >= 5) agree += weight * (1 - 0.4 * min(1, abs(v - u) / 15))
      total += weight
    }
  }
  const symmetry = agree / max(1, total)
  let front = symmetry > 0.85
  // Inspect paired dark, high-contrast regions at several relative sizes.
  // A closed ring is more useful than an isolated contour on the edge.
  const spots = []
  const radii = [...new Set([0.041, 0.072, 0.107, 0.14].map((r) => max(2, round(H * r))))]
  const rings = radii.map((r) => {
    const j = round(0.72 * r)
    return [r, -r, W * r, -W * r, j * (W + 1), -j * (W + 1), j * (W - 1), -j * (W - 1)]
  })
  for (let y = max(2, round(y0 + 0.065 * h)); y <= min(H - 3, y0 + 0.66 * h); y++) {
    for (let x = max(2, round(x0 + 0.04 * w)); x <= min(W - 3, x1 - 0.04 * w); x++) {
      const i = y * W + x,
        v = A[i]
      if (v < 5 || v > 18) continue
      const core = (4 * v + A[i + 1] + A[i - 1] + A[i + W] + A[i - W]) / 8
      if (core < 4 || core > 18) continue
      let best = 0
      for (let k = 0; k < rings.length; k++) {
        const r = radii[k]
        if (x < r || x >= W - r || y < r || y >= H - r) continue
        let s = 0,
          n = 0,
          brighter = 0
        for (const off of rings[k]) {
          const value = A[i + off]
          if (value >= 5) {
            s += value - core
            n++
            if (value >= core + 3) brighter++
          }
        }
        if (n < 7 || brighter < 5) continue
        const score =
          (s / n + brighter * 1.3 + (18 - core) * 0.32) * (n === 8 ? 1 : 0.84) * (r < H * 0.125 ? 1 : 0.89)
        best = max(best, score)
      }
      if (best > 0) spots.push({ x, y, v, score: best })
    }
  }
  let ex = mx,
    ey = y0 + 0.465 * h,
    span = 0.315 * w,
    score = 0
  const candidates = []
  for (const point of spots.sort((u, v) => v.score - u.score)) {
    if (!candidates.some((t) => sq(t.x - point.x) + sq(t.y - point.y) < sq(0.055 * H))) candidates.push(point)
    if (candidates.length >= 24) break
  }
  for (const a of candidates)
    for (const c of candidates) {
      const dx = c.x - a.x,
        dy = abs(c.y - a.y)
      if (dx < w * 0.11 || dx > w * 0.66 || dy > 0.065 * H) continue
      const mid = (a.x + c.x) * 0.5,
        row = (a.y + c.y) * 0.5
      const off = abs(mid - mx) / w
      if (off > (front ? 0.115 : 0.24)) continue
      const pair =
        (min(a.score, c.score) + 0.32 * max(a.score, c.score)) *
          Math.exp(-4 * sq(dx / w - 0.32) - 3.5 * sq((row - y0) / h - 0.42)) -
        (22 * dy) / H -
        (18 * abs(a.v - c.v)) / 24 -
        42 * off
      if (pair <= score) continue
      score = pair
      ex = mid
      ey = row
      span = dx
    }
  if (!front && score > 18.4 && symmetry > 0.62 && span < 0.43 * w && abs(ex - mx) < w * 0.124) {
    front = true
    if (score < 21) ey = y0 + 0.461 * h
  }
  if (front) {
    // Broad dark visors have two bright islands inside one dark band.
    // Their best alignment follows the band centroid, not a reflection.
    const centers = []
    for (let y = round(y0 + 0.17 * h); y <= round(y0 + 0.62 * h); y++) {
      let dark = 0
      for (let x = round(mx - 0.29 * w); x <= round(mx + 0.29 * w); x++) {
        const q = A[y * W + x]
        if (q >= 5 && q < 14) dark++
      }
      if (dark > 0.36 * w) centers.push(y)
    }
    if (centers.length > 0.12 * H && span < 0.5 * w) ey = rank(centers, 0.5)
  }
  if (!front) {
    const start = x0 + 0.205 * w
    const near = atTop(start, w * 0.08, 0.4)
    const neck = atTop(x0 + 0.58 * w, 0.058 * w, 0.5) - near > 0.27 * h
    const narrow = neck && b.rows[round(y0 + 0.24 * h)] < w * 0.325
    let fallback = clamp(near + 0.17 * H, y0 + 0.18 * h, y0 + 0.64 * h)
    // Narrow raised necks and low snouts need a local fallback.
    if (atTop(x0 + 0.12 * w, w * 0.09, 0.33) < near - 0.08 * H) fallback = min(fallback, y0 + 0.17 * h)
    if (neck) fallback = min(fallback, y0 + (narrow ? 0.058 : 0.185) * h)
    ex = narrow ? x0 + 0.155 * w : start
    ey = fallback
    score = 0
    for (const v of candidates) {
      if (v.x > x0 + 0.47 * w || (neck && v.y > y0 + (narrow ? 0.21 : 0.355) * h)) continue
      const s =
        v.score -
        (24 * abs(v.x - start)) / w -
        (20 * abs(v.y - fallback)) / h -
        5 * max(0, 0.57 - b.rows[v.y] / w)
      if (v.y < y0 + 0.09 * h && v.x > x0 + 0.32 * w) continue
      if (s <= score) continue
      score = s
      ex = v.x
      ey = v.y
    }
    // In a profile the near eye often sits next to an equally dark ear
    // or stripe. Favor the leading mark in a close pair of similar spots.
    const lead = candidates.find(
      (v) =>
        abs(v.y - ey) < 0.04 * H && ex - v.x > 0.048 * W && ex - v.x < 0.083 * W && v.score > 0.84 * score,
    )
    if (lead && score > 0) ex = 0.2 * ex + 0.8 * lead.x
    span = 0.17 * w
  }
  // Estimate the visible width at the eye line. Profiles frequently
  // connect to the body on one side, so measure the near edge first.
  const rows = []
  for (let y = max(0, round(ey - 0.055 * H)); y <= min(H - 1, ey + 0.055 * H); y++) {
    let a = round(ex),
      c = a
    while (a > 0 && A[W * y + a] >= 4) a--
    while (c < W - 1 && A[W * y + c] >= 4) c++
    rows.push([ex - a, c - ex])
  }
  const left = rank(
      rows.map((x) => x[0]),
      0.6,
    ),
    right = rank(
      rows.map((x) => x[1]),
      0.6,
    )
  const faceW = front
    ? clamp(left + right, max(0.42 * w, span * 1.75), 1.04 * w)
    : clamp(min(2.06 * left, 1.12 * (left + right)), 0.28 * w, 0.55 * w)
  const x = front ? 0.24 * ex + 0.76 * mx : clamp(ex, x0 + 0.078 * w, x0 + 0.46 * w)
  const crown = atTop(x, max(1, faceW * 0.18), 0.45)
  const top = clamp(crown, y0, min(ey - 0.07 * H, y1))
  const contact = top + clamp(0.3 * (ey - top), 0.008 * H, 0.121 * H)
  // Sizes are fractions of actor height. The pair separation keeps
  // small faces on large bodies from receiving full-width eyewear.
  const glasses = front
    ? clamp(max(span * 1.8, faceW * 0.775) / H, 0.34, 0.987)
    : clamp((faceW * 0.9) / H, 0.285, 0.515)
  const hat = clamp((faceW * 0.745) / H, front ? 0.455 : 0.412, 0.664)
  return {
    x: (x + 0.5) / W,
    eye: (ey + 0.5) / H,
    head: (contact + 0.5) / H,
    glasses,
    hat,
    cheek: (ey + 0.5 + faceW * 0.24) / H,
    front,
    symmetry,
    score,
    span: span / W,
  }
}

function support(W, H, b) {
  const { top, bottom, atTop, atBottom, y0, y1 } = b
  const center = W * 0.5 - 0.5
  const start = center + 0.043 * W
  // Estimate the open section in the middle of a vehicle. Weight the
  // central part of a cabin and avoid tall windshields and seats.
  let best = -Infinity,
    x = start
  for (let t = round(center - 0.04 * W); t <= round(center + 0.114 * W); t++) {
    if (top[t] > bottom[t]) continue
    const median = atTop(t, W * 0.075, 0.55)
    const obstruction = median - atTop(t, W * 0.086, 0.17)
    const quality = median - 1.16 * obstruction - 0.28 * abs(t - start)
    if (quality > best) {
      best = quality
      x = t
    }
  }
  const deck = atTop(x, W * 0.06, 0.55)
  const narrow = atTop(center, W * 0.052, 0.4)
  const saddle = max(atTop(center, W * 0.102, 0.31), narrow - 0.061 * H)
  const brim = atBottom(center, W * 0.138, 0.61)
  const music = atTop(center, W * 0.29, 0.145)
  const low = atBottom(center, W * 0.29, 0.85)
  return {
    deckX: (x + 0.5) / W,
    deck: (deck + 0.5) / H,
    saddle: (saddle + 0.5) / H,
    brim: (brim + 0.5) / H,
    music: (music + 0.5) / H,
    musicH: (low - music + 1) / H,
    center: (y0 + y1 + 1) / (2 * H),
  }
}

export function measureResponse(A, W, H) {
  const b = bounds(A, W, H)
  const f = face(A, W, H, b),
    base = support(W, H, b)
  return { ...f, ...base, top: (b.y0 + 0.5) / H, foot: (b.y1 + 0.5) / H, width: b.width / H }
}

export function landmarks(c, ctx) {
  const { m, part, oCodes, region, xy, bins, origin, K } = ctx
  const { w, h } = m,
    A = new Uint8Array(w * h)
  return m.subjects.map((_, j) => {
    for (let p = 0; p < A.length; p++) {
      const row = oCodes[j * m.blocks + region[p]] - oCodes[0]
      const index = row * K + xy[p]
      let raw = 0
      for (let k = 0; k < part.length; k++) raw += part[k][index]
      A[p] = clamp(Math.floor(((raw % bins) + origin + 2) / 3), 0, 31)
    }
    return measureResponse(A, w, h)
  })
}

// Each map acts on one normalized coordinate u. The inverse transform
// is a + (u - b) / s. Source anchors a and target anchors b are relative
// to the subject field. Isotropic size s is shared between both axes.
const A = (ax = 0.5, ay = 0.5, bx = 0.5, by = 0.5, s = 1) => [ax, ay, bx, by, s]
const at = (v, k, t) => v[k] + (t - v[k + 2]) / v[4]
const dist = (a, b) =>
  9 * sq(a[0] - b[0]) + 6 * sq(a[1] - b[1]) + 9 * sq(a[2] - b[2]) + 7 * sq(a[3] - b[3]) + sq(a[4] - b[4])
function clusters(values, n, train = null) {
  const data = train?.length ? train.map((i) => values[i]) : values
  const mean = (a) => a[0].map((_, j) => a.reduce((total, v) => total + v[j], 0) / a.length)
  const centers = [mean(data)]
  const closest = (v) => centers.reduce((best, c, j) => (dist(v, c) < dist(v, centers[best]) ? j : best), 0)
  const loss = data.map((v) => dist(v, centers[0]))
  while (centers.length < n) {
    const far = loss.indexOf(Math.max(...loss))
    if (loss[far] < 0.00007) break
    const c = data[far]
    centers.push(c)
    for (let i = 0; i < data.length; i++) loss[i] = min(loss[i], dist(c, data[i]))
  }
  for (let it = 0; it < 12; it++) {
    const buckets = centers.map(() => [])
    for (const v of data) buckets[closest(v)].push(v)
    for (let j = 0; j < centers.length; j++) if (buckets[j].length) centers[j] = mean(buckets[j])
  }
  const preset = centers.map((v) => v.map((x) => round(x * 10000) / 10000))
  return { preset, index: values.map(closest) }
}
export function arrange(c, marks) {
  const { spec: m, vocab: v } = c
  const roles = {}
  function register(key, fn, count, whitelist) {
    const ids =
      whitelist && m.subjects.map((name, i) => (whitelist.has(name) ? i : null)).filter((i) => i !== null)
    roles[key] = clusters(marks.map(fn), count, ids)
  }
  const targets = (...roles) =>
    new Set(v.overrides.filter((r) => roles.includes(r.role)).map((r) => r.variant || r.object))
  const road = targets('driving', 'sailing', 'piloting'),
    boards = targets('skating', 'surfing'),
    saddle = targets('sitting')
  const hull = (f) => clamp(0.223 / max(0.2, f.foot - 0.5), 0.804, 1)
  const deck = (f) => 0.5 + (clamp(f.deck, 0.36, 0.475) - 0.5) * hull(f)
  register('hull', (f) => A(0.5, 0.5, 0.5, 0.5, hull(f)), 7, road)
  register('wheel', (f) => A(0.5, 0.8, clamp(f.deckX - 0.006, 0.475, 0.575), deck(f), 0.409), 14, road)
  register(
    'driver',
    (f) => {
      const length = f.foot - f.top
      const contact = clamp(f.eye + 0.361, f.top + length * 0.848, f.top + length * 0.901)
      const z = clamp(0.759 / max(0.4, contact - f.top), 0.972, 1.132)
      return A(0.5 + (f.x - 0.5) * 0.69, contact, 0.5, 0.8, z)
    },
    34,
  )
  register('pair', (f) => A(0.5, 0.8, 0.529, deck(f), 0.315), 6, road)
  register('passengerLeft', () => A(0.5, 0.8, 0.155, 0.8, 0.982), 1)
  register('passengerRight', () => A(0.5, 0.8, 0.845, 0.8, 0.982), 1)
  register('foot', (f) => A(0.5, clamp(f.foot, 0.605, 0.945), 0.5, 0.91), 15)
  register(
    'board',
    (f) =>
      A(0.5, clamp(f.saddle, 0.34, 0.491), 0.5, 0.42, clamp(0.24 / max(0.2, f.foot - f.saddle), 0.792, 1)),
    8,
    boards,
  )
  register('saddle', (f) => A(0.5, clamp(max(f.saddle, f.foot - 0.456), 0.25, 0.48), 0.5, 0.364), 9, saddle)
  register('scooter', (f) => A(0.5, clamp(f.saddle, 0.56, 0.69), 0.5, 0.66), 2, targets('scooting'))
  register('cap', (f) => A(0.5, 0.5, f.x, f.head, f.hat), 71)
  register(
    'brim',
    (f) =>
      A(
        0.5,
        clamp(f.brim - 0.008, 0.68, 0.96),
        0.5,
        0.5,
        clamp(0.733 / max(0.2, f.brim - f.top), 0.818, 1.176),
      ),
    14,
    targets('wearing'),
  )
  register('shades', (f) => A(0.5, 0.5, f.x, f.eye, f.glasses), 94)
  register(
    'lens',
    (f) => A(0.5, f.center, 0.5, 0.5, clamp(0.442 / max(0.2, f.foot - f.top), 0.688, 1)),
    5,
    targets('glasses'),
  )
  register('tune', (f) => A(0.5, 0.5, 0.579, clamp(f.cheek + 0.077, 0.644, 0.839), 0.948), 10)
  register(
    'tool',
    (f) => A(0.5, f.music, 0.5, 0.5, clamp(0.431 / f.musicH, 0.63, 1.032)),
    6,
    targets('playing music'),
  )
  register('phone', f=>A(.5,.5, f.front?.785:clamp(f.x-.08,.205,.356),clamp(f.eye+.109,.285,.6),.493),28)
  register('bite', f=>A(.5,.5, f.front?.49:clamp(f.x-.083,.202,.366),clamp(f.cheek+.098,.39,.822),.385),35)
  register('tailor', () => A(.5,.5,.5,.394,.754),1)
  register('collar', f => A(.5,.5,f.x,clamp(f.cheek+.236,.57,.897),.567),19)
  register('outfit', f => A(.5,.5,f.x,clamp(f.cheek+.32,.76,.985),.955),17)
  register('ears', f => A(.5,.5,f.x,clamp(f.eye-.05,.26,.47),.954),26)
  register('grip', () => A(0.5, 0.5, 0.69, 0.715, 0.466), 1)
  // Local maps share the actor's coordinate system. A hat on a rider
  // follows the seat, then the actor's posture, then its own brim.
  const frame = (box, ops = []) => ({ box, ops })
  const as = (x, y, s, flip = 1) => [round(x), round(y), round(s), flip]
  const subject = (a, slot, k) => [...a.ops, [k, slot]]
  const gear = (a, slot, actor, cap) =>
    frame(
      a.box,
      cap ? [...subject(a, actor, 'cap'), ['brim', slot]] : [...subject(a, actor, 'shades'), ['lens', slot]],
    )
  const tripleById=new Map(v.triples.map(t=>[t.index,t]))
  const fitting = v.layouts.map((layout, i) => {
    if (layout.quad || layout.attach || layout.nest) return null
    const row = [frame(layout.a), frame(layout.b), frame(layout.c)]
    const [base, suffix = ''] = layout.name.split(' with ')
    const descriptor = tripleById.get(i)
    const company = suffix === 'company'
    const accessory = descriptor && (suffix === 'headwear' || suffix === 'eyewear' || suffix === 'an item')
    const index = accessory ? (descriptor.first === base ? 2 : 1) : null
    const support = index === 1 ? 2 : 1
    const hat = suffix === 'headwear'
    const multi = layout.name === 'passenger and driver'
    const dual = layout.name === 'two riders'
    const position = (x, y, z, flip) =>
      company ? as(x * 0.64, y * 0.75 + 110, z * 0.75, flip) : as(x, y, z, flip)
    if (['two hats', 'two pairs of glasses'].includes(layout.name)) {
      const cap = layout.name === 'two hats'
      const split = []
      for (let k = 0; k < 2; k++) {
        row[k] = frame(as(k * 500 + 250, cap ? 618 : 500, cap ? 692 : 744))
        split.push(gear(row[k], 2, k, cap))
      }
      row[2] = { split }
    } else if (['hat and glasses', 'glasses and hat'].includes(layout.name)) {
      row[0] = frame(as(500, 619, 725))
      row[1] = gear(row[0], 1, 0, layout.name === 'hat and glasses')
      row[2] = gear(row[0], 2, 0, layout.name === 'glasses and hat')
    } else if (base === 'wearing' || base === 'glasses') {
      const cap = base === 'wearing'
      row[0] = frame(as(500, cap ? 619 : 500, cap ? 729 : 1000))
      row[1] = gear(row[0], 1, 0, cap)
    } else if (multi || ['driving', 'piloting', 'sailing','kayaking'].includes(base)) {
      const box = hat ? position(500, 683, 1146) : position(500, 628, 1319)
      row[multi ? 2 : support] = frame(box, [['hull', multi ? 2 : support]])
      if (multi) {
        row[0] = frame(box, [
          ['pair', 2],
          ['passengerLeft', 0],
          ['driver', 0],
        ])
        row[1] = frame(box, [
          ['pair', 2],
          ['passengerRight', 1],
          ['driver', 1],
        ])
      } else
        row[0] = frame(box, [
          ['wheel', support],
          ['driver', 0],
        ])
    } else if (dual || ['sitting', 'skating', 'surfing', 'scooting'].includes(base)) {
      const board = base === 'skating' || base === 'surfing',
        scoot = base === 'scooting'
      const top = board ? 0.686 : scoot ? 0.761 : 0.552
      const supportSize = board ? (base === 'surfing' ? 1.06 : 0.98) : scoot ? 0.81 : 0.861
      const bearing = board ? 0.42 : scoot ? 0.66 : 0.364
      const size = board ? (hat ? 0.467 : 0.689) : scoot ? 0.587 : hat ? 0.368 : dual ? 0.42 : 0.51
      const surface = position(
        scoot ? 482 : 500,
        (top + supportSize * (0.5 - bearing)) * 1000,
        supportSize * 1000,
      )
      const scale = 1000 * size,
        center = (top + (board ? 0.009 : 0.005) - 0.41 * size) * 1000
      row[0] = frame(position(dual ? 410 : scoot ? 531 : board ? 505 : 534, center, scale), [['foot', 0]])
      if (dual) row[1] = frame(position(635, center, scale), [['foot', 1]])
      const j = dual ? 2 : support
      row[j] = frame(surface, [[board ? 'board' : scoot ? 'scooter' : 'saddle', j]])
    } else if (base === 'calling' || base === 'eating') {
      row[0] = frame(hat ? position(501,568,678) : position(503,460,850))
      row[support] = frame(row[0].box, [[base==='calling'?'phone':'bite',0]])
    } else if (base === 'playing music') {
      row[0] = frame(hat ? position(473, 534, 578) : position(469, 394, 769))
      row[support] = frame(row[0].box, [
        ['tune', 0],
        ['tool', support],
      ])
    } else if (['riding', 'on'].includes(base)) {
      row[0] = frame(layout.a, [['foot', 0]])
    }
    if (accessory) {
      if (hat && row[0].ops.every(([key]) => key === 'foot')) {
        // Preserve the actor's lower contact plane when reserving room for
        // an extra hat in a relation that has no dedicated riding pose.
        const [x, y, z, flip] = row[0].box
        const scale = min(z, (y + 0.41 * z - 19) / 1.244)
        row[0].box = as(x, y + 0.41 * (z - scale), scale, flip)
      }
      if (suffix === 'an item') row[index] = frame(row[0].box, subject(row[0], 0, 'grip'))
      else row[index] = gear(row[0], index, 0, hat)
    }
    if(movement(base))row[0].motion=movement(base)
    if(base==='chasing')row[1].motion='stride'
    row.push(frame(layout.d || null))
    for (const [slot,angle] of (layout.angles||[]).entries()) if (angle) row[slot].angle=angle
    return row
  })
  v.layouts.forEach((layout,i)=>{
    if(!layout.attach)return
    const {base,kind,index,owner=0}=layout.attach
    const support=index===1?2:1
    const row=Array.from({length:4},()=>frame(null))
    const bind=index===1?[0,2,3]:[0,1,2]
    const copy=f=>({...f,ops:f.ops.map(([key,k])=>[key,bind[k]])})
    for(let j=0;j<(layout.layered?3:2);j++)row[bind[j]]=copy(fitting[base][j])
    const actor=row[owner],prop=row[support]
    const [x,y,z,flip]=actor.box
    if(kind==='wearing'){
      // Keep the point of contact fixed when reserving hat headroom.
      const scale=min(z,(y+.41*z-19)/1.244)
      actor.box=as(x,y+.41*(z-scale),scale,flip)
      if(prop.ops.some(([key])=>key==='phone'||key==='bite'||key==='tune'))prop.box=actor.box
    }
    if(kind==='dressed'&&!actor.ops.length){
       // A coat adds a lower body to a portrait. Make room above the
       // original contact plane so the coat doesn't cover its support.
       actor.ops.push(['tailor',owner])
    }
    if(kind==='wearing'||kind==='glasses'){
      row[index]=gear(actor,index,owner,kind==='wearing')
    }else{
      const key=kind==='neckwear'?'collar':kind==='dressed'?'outfit':'ears'
      row[index]=frame(actor.box,subject(actor,owner,key))
    }
    fitting[i]=row
  })
  v.layouts.forEach((layout,i)=>{if(layout.quad)fitting[i]=quadFit(layout,fitting)})
  v.layouts.forEach((layout,i)=>{if(layout.nest)fitting[i]=nestedFit(layout.nest,fitting)})
  return { roles, fitting, walkers:motionClasses(m) }
}

export function fittedViews(c, anchor, { xs, ys, acc }) {
  const {
    l,
    f,
    txt: { objects },
    spec: m,
  } = c
  const { fitting, roles } = anchor
  const dirs = new Map(),
    split = []
  function view(frame, branch) {
    const id = () => dirs.size
    if (Array.isArray(frame.box?.[0])) frame = { split: frame.box.map((box) => ({ box, ops: frame.ops })) }
    if (frame.split) {
      const a = view(frame.split[0], branch),
        b = view(frame.split[1], branch)
      const key = 'split ' + a + ' ' + b
      if (!dirs.has(key)) {
        const src = id()
        dirs.set(key, { id: src, split: true })
        split.push([src, a, b])
      }
      return dirs.get(key).id
    }
    const box = frame.box
    const ops = frame.ops.map(([key, k]) => [key, k - branch, k])
    const angle = frame.angle || 0
    const motion=frame.motion||null
    const key = JSON.stringify([box, ops, angle, motion])
    if (!dirs.has(key)) dirs.set(key, { id: id(), box, ops, angle, motion })
    return dirs.get(key).id
  }
  const requests = fitting.map((row) => row.map(view))
  const directions = [...dirs.values()]
  // View IDs die in place() before their numbers are used as projection
  // row addresses. While views are live only the text header, its fields
  // and freshly allocated projection registers must remain disjoint.
  const stop = Math.min(...Object.values(c.txt).map(v => Array.isArray(v) ? v[0] : v))
  const ids = dirs.size <= stop - 4 ? range(dirs.size, 4) : c.alloc(dirs.size)
  const frames = requests.map(row => row.map(i => ids[i]))
  for (const direction of directions) direction.id = ids[direction.id]
  for (const row of split) for (let i=0;i<row.length;i++) row[i] = ids[row[i]]
  {
    const specs = [xs, ys],
      dimensions = [m.w, m.h]
    const q = 4
    const lens = dimensions.map((n) => 3 * n * q + 1)
    const need = lens[0] + lens[1] + 3 * objects.length
    const work = acc.length >= need ? acc : c.alloc(need)
    const scratch = [work.slice(0, lens[0]), work.slice(lens[0], lens[0] + lens[1])]
    // Give each actor slot its own temporary ID range. A class rule
    // can then recognize one subject across intervening objects.
    const end = lens[0] + lens[1]
    const slots = [objects, work.slice(end, end + objects.length), work.slice(end + objects.length, end + 2 * objects.length),work.slice(end+2*objects.length,need)]
    const bad = c.alloc(2)
    const all = range(f.glyphs.length)
    const dynamic = directions.filter((row) => row.ops?.length)
    const dimension = (axis, t) => dimensions[axis] * q * t
    const encoded = (axis, t) => scratch[axis][clamp(round(dimension(axis, t + 1)), 0, lens[axis] - 1)]
    const value = (axis, i) => i / (q * dimensions[axis]) - 1
    const real = (axis, t) => {
      const j = Math.floor(t * dimensions[axis] + 1e-7)
      return specs[axis][j] ?? bad[axis]
    }
    // Each contextual dispatch sets exactly one field in an independent
    // alphabet. The view marker, the two global axes and the two local
    // axes are disjoint. Share the same SingleSubst lookup indices for
    // all five operations, keeping the LookupList within 16-bit offsets.
    const packed = []
    const count = new Map()
    function append(first, values) {
      const k = count.get(first) ?? 0
      count.set(first, k + 1)
      if (k === packed.length) packed.push([])
      packed[k].push([first, values])
      return k
    }
    const views=directions.map(({id})=>id)
    const staticAxes = []
    // Static views use exact integer division as in sourceMap(). Keep
    // extended local coordinates only for slots with flexible contacts.
    for (const axis of [0, 1]) {
      const refs = specs[axis],
        n = dimensions[axis]
      const cached = new Map()
      const children = directions.map(({ box, ops }) => {
        const parts = box ? (axis ? [box[1], box[2], 1] : [box[0], box[2], box[3]]) : null
        const active = !!ops?.length
        const key = JSON.stringify([parts, active])
        if (cached.has(key)) return cached.get(key)
        const dest = refs.map((g, i) => {
          if (!parts) return bad[axis]
          const [center, scale, sign] = parts
          const z = (sign * ((i + 0.5) * 1000 - n * center)) / scale
          if (!active) return refs[Math.floor(n / 2 + z)] ?? bad[axis]
          return encoded(axis, 0.5 + z / n)
        })
        const child = append(refs[0], dest)
        cached.set(key, child)
        return child
      })
      staticAxes.push(children)
    }
    const cache = new Map()
    const controls = {}
    for (const [name, data] of Object.entries(roles)) {
      controls[name] = data.preset.map((v) => {
        const actions = []
        for (const axis of [0, 1]) {
          if (v[axis] === v[axis + 2] && v[4] === 1) continue
          const signature = [axis, v[axis], v[axis + 2], v[4]].join(',')
          if (!cache.has(signature)) {
            const result = scratch[axis].map((_, i) => encoded(axis, at(v, axis, value(axis, i))))
            cache.set(signature, append(scratch[axis][0], result))
          }
          actions.push([1 + axis, cache.get(signature)])
        }
        return actions
      })
    }
    const lookups = typedSingles(l, packed)
    console.log('Projection views',views.length,'lookup columns',lookups.length)
    for (const list of Object.values(controls))
      for (const actions of list) for (const action of actions) action[1] = lookups[action[1]]
    function place(local) {
      invariant(local.length === m.w * m.h, 'Invalid local projection domain')
      if (split.length) {
        l.run(
          l.add(
            8,
            split.flatMap(([g, a, b]) => [
              reverse(l, [g], [a], [], [xs.slice(0, m.w / 2)]),
              reverse(l, [g], [b]),
            ]),
          ),
        )
      }
      nestedViews(c,views,xs,ys,bad,table)
      staticAxes.forEach((keys, k) =>
        l.run(
          scatter(
            l,
            directions[0].id,
            keys.map((key) => lookups[key]),
            k + 1,
          ),
        ),
      )
      l.run(
        l.add(8, [
          reverse(l, objects, slots[3], [], [c.txt.back]),
          reverse(l, objects, slots[2], [], [...Array(5).fill(all), c.txt.back]),
          reverse(l, objects, slots[1], [], [...Array(10).fill(all), c.txt.back]),
        ]),
      )
      const phases = [
        ['hull', 'wheel', 'pair', 'board', 'saddle', 'scooter', 'tune', 'phone', 'bite'],
        ['passengerLeft', 'passengerRight', 'tool'],
        ['driver', 'foot', 'tailor'],
        ['cap', 'shades', 'grip', 'collar', 'outfit', 'ears'],
        ['brim', 'lens'],
      ]
      for (const phase of phases) {
        const groups = new Map()
        for (const d of dynamic) {
          const control = d.ops.find(([tag]) => phase.includes(tag))
          if (!control) continue
          const [key, branch, selector] = control
          const name = control.join(':')
          if (!groups.has(name)) groups.set(name, { key, branch, selector, dirs: [] })
          groups.get(name).dirs.push(d.id)
        }
        const parts = []
        for (const { key, branch, selector, dirs: ids } of groups.values()) {
          parts.push(fitClass(l, ids, branch, slots[selector], roles[key].index, controls[key]))
        }
        if (parts.length) l.run(l.add(6, parts))
      }
      l.run(
        l.single(
          new Map([
            ...slots[1].map((id, i) => [id, objects[i]]),
            ...slots[2].map((id, i) => [id, objects[i]]),
            ...slots[3].map((id, i) => [id, objects[i]]),
          ]),
        ),
      )
      const final = new Map()
      for (const axis of [0, 1]) scratch[axis].forEach((id, i) => final.set(id, real(axis, value(axis, i))))
      l.run(l.single(final))
      const pairs = local.map((g, i) => [[xs[i % m.w], ys[Math.floor(i / m.w)]], g])
      for (const x of xs) pairs.push([[x, bad[1]], local[0]])
      for (const y of [...ys, bad[1]]) pairs.push([[bad[0], y], local[0]])
      l.run(lig(l, pairs))
      // Rotate the latent coordinates about the actor, not the scenery.
      // The transformation selects an activation, never an output color.
      const bends=new Map()
      const tiles=directions.map(({angle=0})=>{
        if (!bends.has(angle)){
          const radians=angle*Math.PI/180
          const c=Math.round(Math.cos(radians)*10000),s=Math.round(Math.sin(radians)*10000)
          const dest=local.map((g,i)=>{
            if(i===0 || angle===0)return g
            const dx=2*(i%m.w)+1-m.w,dy=2*Math.floor(i/m.w)+1-m.h
            const x=Math.floor((c*dx+s*dy+m.w*10000)/20000)
            const y=Math.floor((c*dy-s*dx+m.h*10000)/20000)
            return (x>=0&&x<m.w&&y>=0&&y<m.h)?local[y*m.w+x]:local[0]
          })
          bends.set(angle,table(l,local[0],dest))
        }
        return bends.get(angle)
      })
      if(bends.size>1)l.run(scatter(l,directions[0].id,tiles,1))
      strides(c,anchor,directions,local)
      l.run(l.multiple(new Map(directions.map(({ id }) => [id, []]))))
    }
    return { frames, place, views }
  }
}

// GSUB 6, format 2. The input is [view, x, y]. A class of the near
// or remote actor chooses one pair of inverse-coordinate substitutions.
function fitClass(l, views, branch, labels, index, children) {
  invariant(
    labels.length === index.length && labels.at(-1) === labels[0] + index.length - 1,
    'Non-contiguous subject labels',
  )
  const b = new Bytes()
  b.u16(2)
  const cov = b.ref16(),
    back = b.ref16(),
    input = b.ref16(),
    ahead = b.ref16()
  b.u16(1)
  const first = b.ref16()
  b.set16(cov, b.length)
  b.blob(l.cov(views))
  const empty = b.length
  b.words([1, 0, 1, 0])
  const classes = b.length
  b.words([1, labels[0], labels.length]).words(index.map((i) => i + 1))
  const delta = branch * 5 + 3
  b.set16(back, delta < 0 ? classes : empty)
  b.set16(input, empty)
  b.set16(ahead, delta > 0 ? classes : empty)
  const start = b.length
  b.set16(first, start)
  b.u16(children.length)
  const refs = children.map(() => b.ref16())
  children.forEach((actions, i) => {
    b.set16(refs[i], b.length - start)
    if (delta < 0)
      b.u16(-delta)
        .zero(2 * (-delta - 1))
        .u16(i + 1)
    else b.u16(0)
    b.words([3, 0, 0])
    if (delta > 0)
      b.u16(delta - 2)
        .zero(2 * (delta - 3))
        .u16(i + 1)
    else b.u16(0)
    b.u16(actions.length)
    for (const [k, lookup] of actions) b.words([k, lookup])
  })
  return b.finish()
}
