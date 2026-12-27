// Factor one exact categorical draw over the two vertical neighbor bits.
// Horizontal neighbors and the noise bin usually determine the result.
// The small subset that still depends on a vertical neighbor triggers a
// GSUB 8 comparison over one image row. Every ambiguous candidate retains
// its original center bit until both vertical comparisons are complete.
import { range, invariant } from '../../glyph/binary.mjs'
import { table, dispatch, reverse } from '../type.mjs'
import { classify } from './ranges.mjs'

// Four 4-bit answers, one for each pair (north,south), plus the center bit.
// The order is 00,10,01,11. Values are indices into a shared alphabet of
// deferred choices. The actual answer is always in the low four bits.
const flag = 1 << 16
const north = key => (key & flag) + ((key >> 4) & 15) * 0x11 + ((key >> 12) & 15) * 0x1100
const south = key => (key & flag) + ((key >> 8) & 15) * 0x1111

function vertical(l, values, codes, token, alphabet, width, replay) {
  const ids = new Map(values.map((v, i) => [v, codes[i]]))
  const ones = values.filter(key => (key & flag) !== 0).map(key => ids.get(key))
  const ops = []
  function read(test, result, above) {
    const keys = values.filter(test)
    if (!keys.length) return
    const skip = Array(width - 1).fill(alphabet)
    const before = above ? [ones, ...skip] : []
    const after = above ? [] : [...skip, ones]
    const query = reverse(l, keys.map(v => ids.get(v)), keys.map(v => ids.get(result(v))), before, after)
    const id = l.add(8, [query])
    // Ignore site metadata and recorded states during a one-row scan.
    l.items[id].flags = 2 | (replay ? 8 : 0)
    ops.push(id)
  }
  read(v => north(v) !== v, north, true)
  read(v => (v & 15) !== ((v >> 8) & 15), south, false)
  ops.push(table(l, codes[0], values.map(v => token[v & 15])))
  return ops
}

export function posteriorStep(l, t, { m, raw, noise, cond, token, ctx, pack, codes, alphabet, replay }) {
  const stride = m.stencils / 4
  const per = m.symbols - 1
  const seen = new Set(), blocks = new Map(), outcomes = new Set()
  const bins = range(m.bins).map(() => [])
  invariant(stride === 64 && per === 15, 'Expected the four-bit stencil')
  function register(base, i) {
    const bit = (i & m.masks[t]) ? flag : 0
    const rows = []
    let key = bit ? '1' : '0'
    for (let v = 0; v < 4; v++) {
      const off = base + (v * stride + i) * per
      const row = raw.toString('latin1', off, off + per)
      seen.add(row)
      key += row
      rows.push(off)
    }
    if (blocks.has(key)) return blocks.get(key)
    const index = blocks.size
    blocks.set(key, index)
    // CDF thresholds are nondecreasing. Advance a monotone cursor per
    // candidate. The equality case follows the sampler's upper bound.
    const states = [0, 0, 0, 0]
    for (let u = 0; u < bins.length; u++) {
      let out = bit
      for (let v = 0; v < 4; v++) {
        while (states[v] < per && raw[rows[v] + states[v]] <= u) states[v]++
        out |= states[v] << (4 * v)
      }
      bins[u].push(out)
      outcomes.add(out)
      outcomes.add(north(out))
      outcomes.add(south(out))
      outcomes.add(south(north(out)))
    }
    return index
  }
  const pages = range(m.conditions / pack).map(group => {
    const rows = []
    for (let j = 0; j < pack; j++) {
      const base = ((t * m.conditions + group * pack + j) * m.stencils) * per
      for (let i = 0; i < stride; i++) rows.push(codes[register(base, i)])
    }
    invariant(blocks.size <= codes.length, 'Posterior groups exceed scratch space')
    return table(l, ctx[0], rows)
  })
  const ordered = [...outcomes].sort((a, b) => a - b)
  invariant(ordered.length <= codes.length, 'Deferred choices exceed scratch space')
  const choices = new Map(ordered.map((v, i) => [v, codes[i]]))
  const score = dispatch(l, cond[0], cond.map((_, i) => pages[Math.floor(i / pack)]))
  const choose = classify(l, noise, bins.map(values => table(l, codes[0], values.map(v => choices.get(v)))), 4)
  const resolve = vertical(l, ordered, codes, token, alphabet, m.w, replay)
  return { score, choose, resolve, distinct: seen.size }
}
