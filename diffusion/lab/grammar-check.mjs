// Verify every displayed vocabulary entry and the editor's replacement of
// individual slots without needing to launch a browser or a font shaper.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import { lexicon, packFallback } from './lexicon.mjs'
const targets = process.argv.slice(2)
for (const model of targets.length ? targets : ['xl', 'hd']) {
  const read = (name) => JSON.parse(fs.readFileSync('diffusion/' + model + '/out/' + name + '.json'))
  const v = read('vocab')
  const m = fs.existsSync('diffusion/' + model + '/out/Neuron.json')
    ? read('Neuron')
    : { ramps: true, duet: true, trio: !!v.triples }
  const packed = packFallback(v)
  if (v.fallback)
    for (const [phrase, pair] of Object.entries(v.fallback)) {
      assert.deepEqual(packed.fallbackPairs[packed.fallback[phrase]], pair)
    }
  const d = lexicon(packed, !!m.ramps, !!m.duet, m.trio === true)
  assert.equal(d.scan("I'd like to see a fox").unknown.length, 0)
  assert.equal(d.scan("It's a fox").unknown.length, 0)
  assert.equal(d.scan('Let’s draw a fox').unknown.length, 0)
  assert(d.scan("A cat that isn't blue").negated)
  assert(d.scan('A cat in 4K').unknown.includes('4k'))
  if (v.languages) {
    const phrase = 'un sapo azul conduciendo un coche rojo'
    const tagged = d.scan('langes ' + phrase).slots
    const picked = d.scan(phrase, 'es').slots
    for (const k of ['o', 'c', 'o2', 'c2', 'r', 's']) assert.equal(tagged[k].code, picked[k].code)
    assert.equal(tagged.c.name, 'blue')
    assert.equal(tagged.c2.name, 'red')
    const button = d.search('verde', 'c', 5, 'es')[0]
    const edit = d.change(phrase, 'c2', button.code, button.phrase, 'es')
    assert.equal(d.scan(edit, 'es').slots.c2.name, 'green')
    assert(!d.scan('um cachorro no parque', 'pt').negated)
  }
  let direct = 0,
    rewrites = 0
  for (const [w, [code]] of Object.entries(v.words)) {
    assert(
      d.scan(w).groups.some((g) => g.code === code),
      w,
    )
    direct++
  }
  // Exercise priority even on models with no fallback dictionary installed.
  const terms = {
    zzqx: ['o0', 4],
    'zzqx qqzz': ['o1', 3],
    'zzqx fox': ['o2', 3],
    zzqq: ['o3', 6],
    'zzqq zzqx': ['o4', 6],
  }
  const f = lexicon({ ...v, fallback: terms }, !!m.ramps, !!m.duet, m.trio === true)
  assert.equal(f.scan('zzqx qqzz 5235').slots.o.code, 'o1')
  assert.equal(f.scan('zzqx fox 5235').slots.o.code, 'o0')
  assert.equal(f.scan('zzqq 5235').slots.o.code, 'o3')
  assert.equal(f.scan('zzqq red 5235').slots.o, undefined)
  assert.equal(f.scan('zzqq zzqx 5235').slots.o.code, 'o4')
  assert.equal(f.scan('zzqx zzqq 5235').slots.o.code, 'o0')
  assert.equal(f.scan('zzqq zzqx red').slots.o, undefined)
  assert.equal(f.search('zzqx').length, 0)
  const seeds = [m.duet ? 'a red fox and a blue robot in the forest at night' : 'a red fox in the forest']
  if (v.relations) {
    seeds.push('a red fox driving a blue car in the forest at night')
    const main = d.scan('a blue toad driving a car').slots
    assert.equal(main.r.name, 'driving')
    assert.equal(main.o.name, 'toad')
    assert.equal(main.o2.resolved, 'convertible')
    assert.equal(main.c.name, 'blue')
    assert(main.s.implicit)
    assert.equal(d.scan('a blue toad in a car in a forest').slots.r.resolved, 'driving')
    assert.equal(d.scan('a blue toad in a car in a forest').slots.s.name, 'forest')
    assert(!d.scan('a fox and a dog in the forest').slots.r)
    assert(!d.scan('two cats on a road').slots.r)
    assert(!d.scan('driving a fox and a robot').slots.r)
    assert.equal(d.scan('a fox and a robot in blue').slots.c2?.name, m.trio ? undefined : 'blue')
    const changed = d.change('Please draw a blue toad driving a car', 'c', d.scan('a red car').slots.c.code)
    assert.equal(changed, 'Please draw a red toad driving a car')
  }
  if (m.trio) {
    const prompt = 'a blue toad wearing a gold crown driving a red car'
    seeds.push(prompt)
    const parsed = d.scan(prompt)
    assert.equal(parsed.slots.c.name, 'blue')
    assert.equal(parsed.slots.o.name, 'toad')
    assert.equal(parsed.slots.o2.name, 'crown')
    assert.equal(parsed.slots.r.name, 'wearing')
    assert.equal(parsed.slots.r2.name, 'driving')
    assert.equal(parsed.slots.c3.name, 'red')
    assert.equal(d.scan('three pink rabbits').slots.o3.name, 'rabbit')
  }
  if (v.cameras?.length) {
    assert.equal(d.scan('fixed shot a red fox').slots.f.code, 'f0')
    const base = 'A blue toad wearing a gold crown driving a red car!'
    const framed = d.change(base, 'f', 'f0')
    assert.equal(d.scan(framed).slots.f.code, 'f0')
    assert.equal(d.change(framed, 'f', ''), base)
    for (const [i, camera] of v.cameras.entries()) {
      const choice = d.change(framed, 'f', 'f' + i)
      assert.equal(d.scan(choice).slots.f.code, 'f' + i, camera.name)
      assert.equal(d.scan(choice).slots.c3.name, 'red')
    }
    seeds.push(framed)
  }
  for (const base of seeds) {
    const slots = d.scan(base).slots
    const ids = Object.keys(slots).filter((key) => !slots[key].implicit)
    const fail = []
    for (const row of d.rows) {
      const positions = [row.slot]
      if (m.duet && ['o', 'c'].includes(row.kind)) positions.push(row.slot + '2')
      if (slots.o3 && ['o', 'c', 'r'].includes(row.kind))
        positions.push(row.slot + (row.kind === 'r' ? '2' : '3'))
      for (const k of positions) {
        const changed = d.change(base, k, row.code, row.phrase),
          after = d.scan(changed).slots
        const wrong = ids.filter((key) => after[key]?.code !== (key === k ? row.code : slots[key].code))
        if (after[k]?.code !== row.code || wrong.length) fail.push([row.code, k, changed, wrong])
        rewrites++
      }
    }
    if (fail.length) console.error('Failed', fail.slice(0, 10))
    assert.equal(fail.length, 0)
  }
  console.log(model, direct, 'word forms,', rewrites, 'control changes')
}
