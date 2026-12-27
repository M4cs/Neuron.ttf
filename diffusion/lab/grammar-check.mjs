// Verify every displayed vocabulary entry and the editor's replacement of
// individual slots without needing to launch a browser or a font shaper.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import { lexicon, packFallback } from './lexicon.mjs'
const targets = process.argv.slice(2)
for (const model of targets.length ? targets : ['max']) {
  const read = (name) => JSON.parse(fs.readFileSync('diffusion/' + model + '/out/' + name + '.json'))
  const v = read('vocab')
  const m = fs.existsSync('diffusion/' + model + '/out/Neuron.json')
    ? read('Neuron')
    : { ramps: true, duet: true, trio: !!v.triples, quad: !!v.quads }
  const packed = packFallback(v)
  if (v.fallback)
    for (const [phrase, pair] of Object.entries(v.fallback)) {
      assert.deepEqual(packed.fallbackPairs[packed.fallback[phrase]], pair)
    }
  const d = lexicon(packed, !!m.ramps, !!m.duet, m.trio === true, m.quad === true)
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
  const f = lexicon({ ...v, fallback: terms }, !!m.ramps, !!m.duet, m.trio === true, m.quad === true)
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
    const joined = d.scan('a fox and a dog in the forest').slots.r
    assert.equal(joined?.code, (v.words['and a'] || v.words.and)?.[0])
    assert(!d.scan('two cats on a road').slots.r)
    const prefixed = d.scan('driving a fox and a robot').slots.r
    if (v.leading?.includes('driving')) assert.equal(prefixed?.name, 'driving')
    else assert(!prefixed)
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
  if (m.quad) {
    const chain = 'a red fox holding a blue robot chasing a green owl behind a pink rabbit'
    const four = d.scan(chain)
    assert.deepEqual(
      ['o', 'o2', 'o3', 'o4'].map((k) => four.slots[k].name),
      ['fox', 'robot', 'owl', 'rabbit'],
    )
    assert.deepEqual(
      ['c', 'c2', 'c3', 'c4'].map((k) => four.slots[k].name),
      ['red', 'blue', 'green', 'pink'],
    )
    assert.deepEqual(
      ['r', 'r2', 'r3'].map((k) => four.slots[k].name),
      ['holding', 'chasing', 'behind'],
    )
    for (const k of ['o', 'o2', 'o3', 'o4']) {
      const left = d.scan(d.change(chain, k, '')).slots
      assert.deepEqual(
        [left.o.name, left.o2.name, left.o3.name],
        ['o', 'o2', 'o3', 'o4'].filter((name) => name !== k).map((name) => four.slots[name].name),
      )
      assert(!left.o4)
    }
    seeds.push(chain)
    if (v.targets?.some((x) => x.scene === 'moon')) {
      const moon = d.scan('a cow jumping over the moon')
      assert.equal(moon.slots.r.name, 'jumping over')
      assert(moon.slots.o2.name.includes('moon'))
      const target = v.targets.find((t) => t.scene === 'moon')
      const direct = v.overrides?.find((o) => o.when === 'jumping over' && o.object === target.object)
      assert.equal(moon.slots.s.name, direct?.setting || target.setting)
      if (
        v.leading?.includes('jumping') &&
        v.joins?.some((x) => x.first === 'jumping' && x.second === 'over')
      ) {
        assert.equal(d.scan('a jumping cow over the moon').slots.r.name, 'jumping over')
        assert.equal(d.scan('a jumping blue rabbit').slots.r.name, 'jumping')
        assert.equal(d.scan('a jumping blue rabbit').slots.c.name, 'blue')
      }
      if (v.accessoryLinks?.some((row) => row.after === 'wearing' && row.object === 'sunglasses')) {
        const actor = d.scan('a fox wearing a crown and sunglasses driving a red car')
        assert.equal(actor.inferredLinks.r2 || actor.slots.r2?.resolved, 'glasses')
        assert(!actor.layout.fallback)
      }
      assert(!moon.unused.length)
    }
    if (v.paired?.includes('kissing')) {
      const pair = d.scan('two kissing blue penguins')
      assert.equal(pair.slots.o.name, 'penguin')
      assert.equal(pair.slots.o2.name, 'penguin')
      assert.equal(pair.slots.c.name, 'blue')
      assert.equal(pair.slots.c2.name, 'blue')
      assert.equal(pair.slots.r.name, 'kissing')
      assert(!pair.extra.length && !pair.unused.length)
    }
    if (v.insertions?.some((row) => row.role === 'painting')) {
      const prompt = 'a fox painting a green apple in the park'
      const props = d.scan(prompt).slots
      assert(props.o2.inserted && props.o2.inferred)
      assert(props.r2.inserted && props.r2.inferred)
      assert.equal(props.r2.name, 'on canvas')
      assert.equal(props.c3.name, 'green')
      assert(!props.c2)
      assert(!d.scan('a fox painting an easel').slots.o3)
      const nest = v.insertions.find((r) => r.role === 'painting')?.nested?.includes('beside')
      const painted = d.scan('a fox painting a blue duck and a red owl').slots
      assert.equal(!!painted.o2.inferred, !!nest)
      if (nest) {
        assert.equal(painted.c3.name, 'blue')
        assert.equal(painted.c4.name, 'red')
      }
      const red = d.scan('a red cat').slots.c.code
      const recolored = d.change(prompt, 'c3', red)
      assert.equal(recolored, 'a fox painting a red apple in the park')
      const explicit = d.scan(d.change(prompt, 'c2', red)).slots
      assert(!explicit.o2.inferred)
      assert.equal(explicit.c2.code, red)
      assert.equal(explicit.c3.name, 'green')
      for (const key of ['o2', 'r', 'r2']) {
        const rest = d.scan(d.change(prompt, key, '')).slots
        assert(!rest.r && !rest.o3)
        assert.equal(rest.o2.code, props.o3.code)
        assert.equal(rest.c2.name, 'green')
        assert.equal(rest.s.name, 'park')
      }
    }
    if (v.insertAfter) {
      const before = 'a girl wearing a green top hat feeding a blue rabbit'
      const parsed = d.scan(before).slots
      assert(parsed.o3?.inserted && parsed.r3?.inserted)
      assert.equal(parsed.c2.name, 'green')
      assert.equal(parsed.c4.name, 'blue')
      const red = d.scan('a red cat').slots.c.code
      assert.equal(d.change(before, 'c4', red), before.replace('blue', 'red'))
      const removed = d.scan(d.change(before, 'o3', '')).slots
      assert.equal(removed.o3.name, 'rabbit')
      assert.equal(removed.c3.name, 'blue')
      assert(!removed.r2)
    }
    if (v.insertBefore) {
      const before = 'a fox photographing a red rabbit with a blue hat'
      const parsed = d.scan(before).slots
      assert(parsed.o2?.inserted && parsed.r2?.inserted)
      assert.equal(parsed.c3.name, 'red')
      assert.equal(parsed.c4.name, 'blue')
      const green = d.scan('a green cat').slots.c.code
      for (const [key, hue] of [
        ['c3', 'red'],
        ['c4', 'blue'],
      ])
        assert.equal(d.change(before, key, green), before.replace(hue, 'green'))
      const removed = d.scan(d.change(before, 'o2', '')).slots
      assert.equal(removed.o2.name, 'rabbit')
      assert.equal(removed.c2.name, 'red')
      assert.equal(removed.c3.name, 'blue')
      assert.equal(removed.o3.name, parsed.o4.name)
    }
    if (v.withPartner) {
      const duet = 'a fox playing guitar with a dog playing drums'
      const parsed = d.scan(duet).slots
      assert(parsed.o2?.inferred && parsed.o4?.inferred)
      assert.equal(parsed.r2.name, 'beside')
      const beach = d.scan('beach').slots.s.code
      const moved = d.scan(d.change(duet, 's', beach)).slots
      assert.equal(moved.s.code, beach)
      assert.equal(moved.r2.name, 'beside')
      assert.equal(moved.r3.code, parsed.r3.code)
      const blue = d.scan('blue').slots.c.code
      for (const hue of ['c2', 'c4']) {
        const materialized = d.change(duet, hue, blue)
        const tuned = d.scan(materialized).slots
        assert.equal(tuned[hue].code, blue)
        assert.equal(tuned.r2.name, 'beside')
        assert(!materialized.includes(' plus '), materialized)
      }
    }
    if (v.mutual?.includes('hugging')) {
      const shared = d.scan('a fox and a blue dog hugging in the park').slots
      assert.equal(shared.r.name, 'hugging')
      assert.equal(shared.c2.name, 'blue')
      assert.equal(shared.o2.name, 'dog')
      assert.equal(shared.s.name, 'park')
    }
    if (
      v.innerLeading?.includes('painting') &&
      v.insertions?.some((r) => r.role === 'painting' && r.nested?.includes('jumping over'))
    ) {
      const a = d.scan('a fox painting a jumping cow over the moon').slots
      const b = d.scan('a fox painting a cow jumping over the moon').slots
      for (const key of ['o', 'o2', 'o3', 'o4', 'r', 'r2', 'r3', 's'])
        assert.equal(a[key].code, b[key].code)
    }
    for (const { role } of v.intransitive || []) {
      const code = 'r' + v.relations.findIndex((r) => r.name === role)
      if (!d.index.has(code)) continue
      const input = d.change('a dog in the forest', 'r', code)
      const parsed = d.scan(input)
      assert.equal(parsed.slots.r?.code, code, role + ' ' + input)
      assert(parsed.slots.o2?.inferred, role + ' ' + input)
      assert.equal(parsed.slots.s?.name, 'forest', role + ' ' + input)
    }
  }
  if (v.cameras?.length) {
    if (v.cameras.some((c) => c.tiles?.length === 2 && !c.phrases?.length)) {
      const pair = d.scan('two frogs hugging')
      assert.equal(pair.slots.o.name, 'frog')
      assert.equal(pair.slots.o2.name, 'frog')
      assert.equal(pair.slots.r.name, 'hugging')
      assert(!pair.slots.f)
      for (const [text, count] of [
        ['two flying pigs', 2],
        ['three blue dogs jumping', 3],
      ]) {
        const state = d.scan(text)
        assert.equal(state.slots.f.name, 'group of ' + count)
        assert(state.slots.f.repeatedScene)
        assert(!state.unknown.length && !state.extra.length && !state.unused.length)
        for (const [k, word] of [
          ['s', 'beach'],
          ['c', 'red'],
          ['o', 'robot'],
        ]) {
          const entry = d.search(word, k, 1)[0]
          const updated = d.scan(d.change(text, k, entry.code, entry.phrase)).slots
          assert.equal(updated.f?.code, state.slots.f.code, text + ' ' + word)
          assert.equal(updated[k]?.code, entry.code, text + ' ' + word)
        }
        assert(!d.scan(d.change(text, 'f', '')).slots.f)
      }
    }
    assert.equal(d.scan('fixed shot a red fox').slots.f.code, 'f0')
    const base = 'A blue toad wearing a gold crown driving a red car!'
    const framed = d.change(base, 'f', 'f0')
    assert.equal(d.scan(framed).slots.f.code, 'f0')
    assert.equal(d.change(framed, 'f', ''), base)
    for (const [i, camera] of v.cameras.entries()) {
      if (!camera.phrases?.length && !d.index.has('f' + i)) continue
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
      if (slots.o4 && ['o', 'c', 'r'].includes(row.kind))
        positions.push(row.slot + (row.kind === 'r' ? '3' : '4'))
      for (const k of positions) {
        const changed = d.change(base, k, row.code, row.phrase),
          after = d.scan(changed).slots
        // Check each explicit control in its new position if the
        // selected action adds a prop before a target or accessory.
        const inserted = after.o2?.inserted ? 2 : after.o3?.inserted ? 3 : 5
        const active = (key) => {
          const n = Number(key.slice(1))
          return n >= inserted ? after[key[0] + (n + 1)] : after[key]
        }
        const wrong = ids.filter((key) => active(key)?.code !== (key === k ? row.code : slots[key].code))
        if (active(k)?.code !== row.code || wrong.length) fail.push([row.code, k, changed, wrong])
        rewrites++
      }
    }
    if (fail.length) console.error('Failed', fail.slice(0, 10))
    assert.equal(fail.length, 0)
  }
  console.log(model, direct, 'word forms,', rewrites, 'control changes')
}
