/** Synthetic actor-field probe. Compiles real GSUB using the existing
 * fittedViews path, with no production transform, art or label loaded.
 * Compares identical setup with no new contact role, one dynamic class,
 * and increasing numbers of distinct x, y and scale presets. */
import fs from 'node:fs'
import { fittedViews } from '../engine/fit.mjs'
import { Layout } from '../engine/layout.mjs'
const labels = Number(process.argv[2] || 2063)
function run(w, h, count, slots) {
  const l = new Layout()
  const f = { glyphs: { length: 500 } }
  function alloc(n) {
    const first = f.glyphs.length
    f.glyphs.length += n
    return Array.from({ length: n }, (_, i) => first + i)
  }
  const objects = alloc(labels)
  const txt = { objects, front: alloc(64), back: alloc(144), mode: alloc(14), scenes: alloc(144) }
  const xs = alloc(w),
    ys = alloc(h)
  const acc = alloc(Math.max(w * h, 12 * (w + h) + 2 + 3 * labels))
  const c = { l, f, txt, alloc, spec: { w, h }, vocab: { layouts: [] } }
  const empty = () => ({ box: null, ops: [] })
  const selector = (i) => ({ box: [500, 500, 1000, 1], ops: count ? [['driver', i]] : [] })
  // Exactly one semantic role, reused in independent actor branches.
  const anchor = {
    walkers: [],
    fitting: [[0, 1, 2, 3].map((i) => (i < slots ? selector(i) : empty()))],
    roles: {},
  }
  if (count)
    anchor.roles.driver = {
      index: objects.map((_, i) => i % count),
      // Unique x/y and scale entries (worst case for encoded axis caching).
      preset: Array.from({ length: count }, (_, i) => [
        0.455 + i * 0.006,
        0.446 + i * 0.003,
        0.5,
        0.5,
        0.922 + i * 0.008,
      ]),
    }
  const log = console.log
  let view
  try {
    console.log = () => {}
    view = fittedViews(c, anchor, { xs, ys, acc })
    view.place(acc.slice(0, w * h))
  } finally {
    console.log = log
  }
  const body = l.build()
  return { bytes: body.length, lookups: l.items.length, passes: l.main.length, glyphs: f.glyphs.length }
}
const rows = []
for (const [w, h] of [
  [72, 48],
  [96, 64],
  [144, 96],
]) {
  for (const slots of [1, 4]) {
    const baseline = run(w, h, 0, slots)
    const active = run(w, h, 1, slots)
    for (const count of [1, 2, 4, 8, 12, 16]) {
      const actual = run(w, h, count, slots)
      const delta = (ref) => Object.fromEntries(Object.keys(ref).map((k) => [k, actual[k] - ref[k]]))
      rows.push({ w, h, slots, count, labels, vsStatic: delta(baseline), vsOne: delta(active) })
    }
  }
}
fs.writeFileSync(new URL('./budget.json', import.meta.url), JSON.stringify(rows, null, 2) + '\n')
console.table(
  rows
    .filter((r) => r.slots === 1 || r.count === 8)
    .map((r) => ({
      w: r.w,
      slots: r.slots,
      count: r.count,
      ...r.vsStatic,
      additional: r.vsOne.bytes,
    })),
)
