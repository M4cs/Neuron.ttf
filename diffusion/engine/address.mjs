// Small contextual state machines used while expanding the input tape.
// Child lookups write a future field while the parent consumes a single
// glyph. This allows each freshly written value to serve as the next donor.
import { Bytes, invariant, range } from '../../glyph/binary.mjs'

export function tileCounter(l, axis, steps, wrap = null) {
  const n = axis.length, first = axis[0], origin = wrap ?? first
  invariant(axis.at(-1) === first + n - 1 && origin <= first, 'Coordinate class order')
  const classes = range(n, 1)
  if (wrap !== null) classes.unshift(n + 1, ...Array(first - origin - 1).fill(0))
  const b = new Bytes().u16(2), cover = b.ref16(), def = b.ref16()
  b.u16(n + (wrap === null ? 1 : 2)).u16(0)
  const sets = axis.map(() => b.ref16())
  if (wrap !== null) b.u16(0)
  for (let i = 0; i < n; i++) {
    b.set16(sets[i], b.length)
    // x, y, cell, x[0] -> increment x
    // y, cell, x, y[0] -> increment y iff x has wrapped to 0
    if (wrap === null) b.words([1, 4])
    else b.words([2, 6, 20])
    b.words([4, 1, 0, wrap === null ? 0 : n + 1, 1, 3, steps[(i + 1) % n]])
    if (wrap !== null) b.words([4, 1, 0, 0, 1, 3, steps[i]])
  }
  b.set16(def, b.length).words([1, origin, classes.length]).words(classes)
  b.set16(cover, b.length).words([2, 1, first, first + n - 1, 0])
  const child = l.add(5, [b.finish()])
  return l.chain([axis], [[0, child]])
}

// One class for each disjoint record field. Each field has a different
// source alphabet, so a single scan can broadcast all fields in parallel.
export function broadcast(l, rows) {
  const blocks = rows.map(([ids, child]) => [ids[0], ids.at(-1), child])
    .sort((a, b) => a[0] - b[0])
  const b = new Bytes().u16(2), cover = b.ref16(), def = b.ref16()
  b.u16(1 + blocks.length).u16(0)
  const sets = blocks.map(() => b.ref16())
  const ranges = []
  let offset = 0, last = -1
  for (const [i, [begin, end, child]] of blocks.entries()) {
    invariant(begin > last && end >= begin, 'Overlapping broadcast ranges')
    b.set16(sets[i], b.length).words([1, 4, 1, 1, 0, child])
    ranges.push(begin, end, offset)
    offset += end + 1 - begin
    last = end
  }
  b.set16(def, b.length).words([2, blocks.length])
  blocks.forEach(([begin, end], i) => b.words([begin, end, i + 1]))
  b.set16(cover, b.length).words([2, blocks.length, ...ranges])
  return l.add(5, [b.finish()])
}


// One donor can initialize several positions in the same record. Each
// entry is a row of child lookup indices in destination order.
export function fanout(l, first, offsets, rows) {
  const span = Math.max(...offsets), count = offsets.length
  const limit = Math.floor(64500 / (12 + 2 * span + 4 * count)), parts = []
  invariant(limit > 0 && offsets.every(x => x > 0), 'Invalid fan-out span')
  for (let j = 0; j < rows.length; j += limit) {
    const b = new Bytes().u16(2), cover = b.ref16(), def = b.ref16()
    const items = rows.slice(j, j + limit), n = items.length
    b.u16(n + 1).u16(0)
    const sets = items.map(() => b.ref16())
    items.forEach((children, i) => {
      invariant(children.length === count, 'Missing fan-out recipient')
      b.set16(sets[i], b.length).words([1, 4, span + 1, count]).zero(2 * span)
      offsets.forEach((at, k) => b.words([at, children[k]]))
    })
    b.set16(def, b.length).words([1, first + j, n]).words(range(n, 1))
    b.set16(cover, b.length).words([2, 1, first + j, first + j + n - 1, 0])
    parts.push(b.finish())
  }
  return l.add(5, parts)
}
