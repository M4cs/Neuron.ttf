/**
 * Share typed contextual children across the compiler. A field such as
 * the x-coordinate marker has its own alphabet. Each call to typedSingles()
 * registers the table for one input alphabet at all possible indices.
 * No caller may run these as feature-level lookups. A contextual parent
 * must supply a destination that is known to be from its own alphabet.
 * Disjoint inputs let one GSUB SingleSubst serve multiple parent lookups.
 */
import {dispatch} from '../type.mjs'
import { Bytes, invariant } from '../../glyph/binary.mjs'

const pools = new WeakMap()

function encode(ranges) {
  const b = new Bytes()
  const n = ranges.reduce((s, [, values]) => s + values.length, 0)
  invariant(n > 0 && n < 32752, 'Packed child exceeds a SingleSubst')
  b.words([2, 6 + 2 * n, n])
  let end = -1, offset = 0
  const coverage = []
  for (const [first, values] of ranges.sort(([x], [y]) => x - y)) {
    invariant(values.length > 0 && first > end, 'Overlapping packed input ranges')
    end = first + values.length - 1
    coverage.push(first, end, offset)
    b.words(values)
    offset += values.length
  }
  b.words([2, ranges.length, ...coverage])
  return b.finish()
}

export function typedSingles(l, rows) {
  let pool = pools.get(l)
  if (!pool) {
    pool = []
    pools.set(l, pool)
  }
  return rows.map((entries, i) => {
    if (i === pool.length) {
      const ranges = entries.slice()
      pool.push({ ranges, id: l.add(1, [encode(ranges)]) })
    } else {
      const slot = pool[i]
      slot.ranges.push(...entries)
      l.items[slot.id].parts[0] = encode(slot.ranges)
    }
    return pool[i].id
  })
}

export function typedColumn(l, marker, values) {
  return typedSingles(l, Array.from(values, g => [[marker, [g]]]))
}


// Keep class-dispatch subtable offsets in range when there are thousands
// of layout IDs. The first glyph's ranges are disjoint, while each
// trailing input belongs to the same unclassified set in every slice.
export function scatter(l,first,ids,delta){
 const cap=Math.floor(64800/(16+2*delta)),parts=[]
 for(let i=0;i<ids.length;i+=cap){
    dispatch(l,first+i,ids.slice(i,i+cap),delta)
    parts.push(...l.items.pop().parts)
 }
 return l.add(5,parts)
}
