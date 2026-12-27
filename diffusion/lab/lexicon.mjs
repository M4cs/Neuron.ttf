// The font always gets the user's actual words. This mirror of its longest
// word-boundary matches only explains the controls and dictionary suggestions.
export function lexicon(v, dual, duet = false, trio = false, quad = false) {
  trio = trio || quad
  duet = duet || trio
  const capacity = quad ? 4 : trio ? 3 : duet ? 2 : 1
  const actors = ['o', 'o2', 'o3', 'o4'].slice(0, capacity)
  const hues = ['c', 'c2', 'c3', 'c4'].slice(0, capacity)
  const links = ['r', 'r2', 'r3'].slice(0, capacity - 1)
  const tracked = [...actors, ...hues, ...links, 's', 'l', 'f']
  const kinds = { o: 'objects', s: 'scenes', c: 'colors', l: 'lights' }
  if (duet && v.relations?.length) kinds.r = 'relations'
  if (v.cameras?.length) kinds.f = 'cameras'
  const index = new Map(),
    wordMap = new Map(Object.entries(v.words))
  const naturalProps = new Map()
  const entries = [],
    labels = new Map(),
    limit = { words: 1 }
  const clear = (s) =>
    s
      .toLowerCase()
      .replaceAll('ß', 'ss')
      .replaceAll('œ', 'oe')
      .replaceAll('æ', 'ae')
      .normalize('NFD')
      .replace(/[\u0300-\u036f]/g, '')
      .replace(/[^a-z0-9]+/g, ' ')
      .trim()
  const slot = (k) => (k === 'l' && !dual ? 'c' : k)
  for (const [kind, key] of Object.entries(kinds)) {
    v[key].forEach((record, i) => {
      const name = typeof record === 'string' ? record : record.name
      labels.set(
        kind + i,
        kind === 'f' ? (i === 0 ? 'fixed shot' : name.toLowerCase()) : name.replaceAll('-', ' '),
      )
    })
  }
  for (const [phrase, [code, rank]] of wordMap) {
    const kind = code[0],
      name = labels.get(code)
    limit.words = Math.max(phrase.split(' ').length, limit.words)
    if (!name) continue
    const item = { phrase, code, rank, kind, slot: slot(kind), i: +code.slice(1), name }
    // Prefer an ordinary word such as “easel” over a technical icon
    // alias if the user later makes an inferred prop explicit.
    if (kind === 'o' && rank === 0 && !/^(icon of|action) /.test(phrase)) {
      const prior = naturalProps.get(code)
      if (!prior || phrase.length < prior.length) naturalProps.set(code, phrase)
    }
    const preferred = ['r', 'f'].includes(kind) && v[kinds[kind]]?.[item.i]?.phrases?.[0] === phrase
    const score = name === phrase ? -3 : preferred ? -2 : phrase === 'icon of ' + name ? -1 : rank
    item.priority = score
    const first = index.get(code)
    if (
      !first ||
      score < first.priority ||
      (score === first.priority && phrase.length < first.phrase.length)
    )
      index.set(code, item)
    entries.push(item)
  }
  const rows = [...index.values()].sort((a, b) => a.name.localeCompare(b.name, 'en'))
  // Approximate entries are a second, separate vocabulary. Keep them out
  // of suggestions and never match through a span consumed by the core.
  const fallback = v.fallback
  let longest = v.fallbackSpan || 1
  if (fallback && !v.fallbackSpan)
    for (const phrase of Object.keys(fallback)) longest = Math.max(longest, phrase.split(' ').length)
  function fill(groups) {
    for (let i = 0; i < groups.length; i++) {
      const first = groups[i]
      if (first.kind) continue
      let found,
        phrase = ''
      for (let j = i; j < groups.length && j < i + longest && !groups[j].kind; j++) {
        phrase += (phrase ? ' ' : '') + groups[j].phrase
        if (!Object.hasOwn(fallback, phrase)) continue
        const pair = fallback[phrase]
        const [code, rank] = v.fallbackPairs ? v.fallbackPairs[pair] : pair
        const kind = code[0],
          name = labels.get(code)
        if (!name) continue
        found = {
          phrase,
          code,
          rank,
          kind,
          slot: slot(kind),
          name,
          i: +code.slice(1),
          start: first.start,
          end: groups[j].end,
          fallback: true,
        }
      }
      if (found) groups.splice(i, found.end - first.start, found)
    }
  }
  const languages = v.languages
  const markers = new Map(Object.entries(languages?.markers || {}))
  const aliases = new Map(),
    preferredWords = new Map()
  function languageMap(lang, source) {
    const table = new Map(),
      local = new Map(),
      post = languages.postpositive.includes(lang)
    for (const word of languages.ignore?.[lang] || []) table.set(word, { kind: 'ignore', phrase: word })
    for (const [phrase, [raw, rank]] of Object.entries(source)) {
      let code = raw
      if (raw[0] === 'r') {
        const name = languages.relations[+raw.slice(1)]
        const i = v.relations.findIndex((r) => r.name === name)
        if (i < 0) continue
        code = 'r' + i
      }
      const kind = code[0],
        name = labels.get(code)
      const postpositive =
        kind === 'c' &&
        (lang ? post : languages.postpositive.some((l) => Object.hasOwn(languages.locales[l], phrase)))
      const row = {
        phrase,
        code,
        rank,
        kind,
        name,
        i: +code.slice(1),
        slot: slot(kind),
        postpositive,
        lang,
      }
      table.set(phrase, row)
      if (!name) continue
      const prior = local.get(code)
      if (!prior || phrase.length < prior.phrase.length) local.set(code, row)
    }
    const max = Math.max(1, ...Array.from(table.keys(), (p) => p.split(' ').length))
    aliases.set(lang, { table, max })
    preferredWords.set(lang, local)
  }
  if (languages) {
    for (const lang of markers.values()) languageMap(lang, languages.locales[lang])
    languageMap('', languages.shared || {})
  }

  // A later word pass never crosses a token consumed by an earlier pass.
  // Explicit tags affect following words only. Unmatched words remain
  // available to the font's English vocabulary and shared aliases.
  function match(groups, scope) {
    for (let i = 0; i < groups.length; i++) {
      const first = groups[i]
      if (first.kind) continue
      let table, max
      if (scope === 'english') {
        table = wordMap
        max = limit.words
      } else {
        if (scope === 'region' && !first.region) continue
        const record = aliases.get(scope === 'region' ? first.region : '')
        if (!record) continue
        ;({ table, max } = record)
      }
      let found,
        phrase = ''
      for (let j = i; j < groups.length && j < i + max && !groups[j].kind; j++) {
        phrase += (phrase ? ' ' : '') + groups[j].phrase
        const entry = table.get(phrase)
        if (!entry) continue
        if (scope === 'english') {
          const [code, rank] = entry,
            kind = code[0]
          found = { phrase, code, rank, kind, slot: slot(kind), i: +code.slice(1), name: labels.get(code) }
        } else found = { ...entry }
        found.start = first.start
        found.end = groups[j].end
      }
      if (found) groups.splice(i, found.end - first.start, found)
    }
  }
  const filler = new Set(
    (
      'a an the for at on in of to over by from with and plus also or above atop near under as behind below into next up down around ' +
      'please can you would will could show draw picture image me give create make render generate art pixel scene illustration sketch view my this that i would like ' +
      'see want it there let look looks tell what how they he she we here is are was were have has of but do does'
    ).split(' '),
  )
  const defaults = new Map((v.intransitive || []).map((rule) => [rule.role, rule.object]))
  const roleName = (token) => (token?.kind === 'r' ? v.relations?.[token.i]?.name : null)
  const findActor = (label) => {
    const i = v.objects.indexOf(label)
    if (i === -1) return null
    const code = 'o' + i,
      name = labels.get(code)
    const phrase = naturalProps.get(code) || index.get(code)?.phrase || name
    return { kind: 'o', slot: 'o', i, code, name, phrase }
  }
  // These are token substitutions from the model metadata, mirrored
  // only for explanations and edits. The typed prompt is unchanged.
  const leadingRoles = new Set(v.leading || [])
  const pairedRoles = new Set(v.paired || [])
  const mutualRoles = new Set(v.mutual || [])
  const nestedLeading = new Set(v.innerLeading || [])
  const groupCamera = new Map()
  for (const [i, camera] of (v.cameras || []).entries()) {
    const n = camera.repeat ?? camera.tiles?.length
    if ((n === 2 || n === 3) && !camera.phrases?.length) groupCamera.set('q' + (n - 2), i)
  }
  const propInsertions = new Map((v.insertions || []).map((rule) => [rule.role, rule]))
  const roleIndex = new Map((v.relations || []).map((role, i) => [role.name, i]))
  const joinedRoles = new Map(
    (v.joins || []).map((rule) => [rule.first + '|' + rule.second, roleIndex.get(rule.role)]),
  )
  const pairedEnd = (parts, i) => {
    if (parts[i].code !== 'q0' || !pairedRoles.has(roleName(parts[i + 1]))) return -1
    const last = i + (parts[i + 2]?.kind === 'c' ? 3 : 2)
    return parts[last]?.kind === 'o' ? last : -1
  }
  const leadingGroup = (parts, i) => {
    if (!groupCamera.has(parts[i].code) || !leadingRoles.has(roleName(parts[i + 1]))) return false
    const last = i + (parts[i + 2]?.kind === 'c' ? 3 : 2)
    return parts[last]?.kind === 'o'
  }
  function actionEnds(parts, index) {
    const next = parts[index + 1]
    if (!next || ['l', 's', 'f', 'h', 'seed'].includes(next.kind)) return true
    return (
      !!(v.withPartner || v.insertAfter || v.mutual) &&
      roleName(next) === 'inside' &&
      parts[index + 2]?.kind === 's'
    )
  }
  function groupActions(parts) {
    const frame = (q) => {
      const i = groupCamera.get(q.code)
      const code = 'f' + i
      return {
        ...q,
        kind: 'f',
        slot: 'f',
        code,
        i,
        name: labels.get(code),
        quantity: q.start,
        repeatedScene: true,
      }
    }
    // A paired suffix belongs between the two actors, ahead of any
    // color on the second. This takes priority over tiling the pose.
    const bodyEnd = (start, count) => {
      let at = start
      for (let k = 0; k < count; k++) {
        if (parts[at]?.kind === 'c') at++
        if (parts[at]?.kind !== 'o') return -1
        at++
      }
      return at
    }
    for (let i = 0; i < parts.length; i++) {
      if (parts[i].code !== 'q0') continue
      const end = bodyEnd(i + 1, 2)
      if (end < 0 || !pairedRoles.has(roleName(parts[end]))) continue
      const [verb] = parts.splice(end, 1)
      parts.splice(bodyEnd(i + 1, 1), 0, verb)
    }
    for (let i = 0; i < parts.length; i++) if (leadingGroup(parts, i)) parts[i] = frame(parts[i])
    for (let i = 0; i < parts.length; i++) {
      const q = parts[i]
      if (!groupCamera.has(q.code)) continue
      const end = bodyEnd(i + 1, q.code === 'q0' ? 2 : 3)
      if (end < 0 || !leadingRoles.has(roleName(parts[end]))) continue
      if (!actionEnds(parts, end)) continue
      const actor = parts
        .slice(i + 1, bodyEnd(i + 1, 1))
        .map((g) => ({ ...g, copy: false, quantity: undefined }))
      parts.splice(i, end - i, frame(q), ...actor)
    }
  }
  function actions(parts) {
    if (
      !v.targets &&
      !defaults.size &&
      !leadingRoles.size &&
      !joinedRoles.size &&
      !pairedRoles.size &&
      !mutualRoles.size &&
      !propInsertions.size
    )
      return parts
    // A paired action repeats its noun and optional color on opposite
    // sides of the verb. Keep the source indices for the reading strip.
    if (pairedRoles.size) {
      for (let i = 0; i < parts.length; i++) {
        const last = pairedEnd(parts, i)
        if (last < 0) continue
        const actor = parts.slice(i + 2, last + 1)
        const both = actor.map((g) => ({ ...g, quantity: parts[i].start, copy: true }))
        parts.splice(i, last - i + 1, ...both, parts[i + 1], ...both.map((g) => ({ ...g })))
        i += both.length * 2
      }
    }
    if (groupCamera.size) groupActions(parts)
    // “A cat and a dog hugging” binds the trailing action to the
    // pair. The conjunction stays in the original wording.
    if (mutualRoles.size) {
      for (let i = 0; i < parts.length; i++) {
        if (parts[i].kind !== 'o' || roleName(parts[i + 1]) !== 'beside') continue
        const other = i + (parts[i + 2]?.kind === 'c' ? 3 : 2)
        if (
          parts[other]?.kind !== 'o' ||
          !mutualRoles.has(roleName(parts[other + 1])) ||
          !actionEnds(parts, other + 1)
        )
          continue
        const [verb] = parts.splice(other + 1, 1)
        parts[i + 1] = verb
        i = other
      }
    }
    // A painting, photograph or dream can describe an inner action
    // using the same adjective order as the outer subject.
    if (nestedLeading.size) {
      for (let i = 0; i < parts.length; i++) {
        if (!nestedLeading.has(roleName(parts[i])) || !leadingRoles.has(roleName(parts[i + 1]))) continue
        const noun = i + (parts[i + 2]?.kind === 'c' ? 3 : 2)
        if (parts[noun]?.kind !== 'o') continue
        const [verb] = parts.splice(i + 1, 1)
        parts.splice(noun, 0, verb)
        i = noun
      }
    }
    // Only the first noun can absorb a preposed action. Quantity and
    // size markers still block these contexts just as in the font.
    if (leadingRoles.size) {
      const noun = parts.findIndex((item) => item.kind === 'o')
      let before = noun - 1
      while (before >= noun - 2 && parts[before]?.kind === 'c') before--
      if (before >= 0 && leadingRoles.has(roleName(parts[before]))) {
        const [action] = parts.splice(before, 1)
        parts.splice(noun, 0, action)
      }
    }
    // “With a friend” after a performance can introduce another actor.
    // Keep the first action intact so it still supplies its own prop.
    if (v.withPartner && roleIndex.has('beside')) {
      for (let i = 1; i < parts.length; i++) {
        if (roleName(parts[i]) !== 'holding' || !v.withPartner.roles.includes(roleName(parts[i - 1])))
          continue
        const companion = parts[i + (parts[i + 1]?.kind === 'c' ? 2 : 1)]
        if (companion?.kind !== 'o' || !v.withPartner.people.includes(v.objects[companion.i])) continue
        const id = roleIndex.get('beside'),
          code = 'r' + id
        Object.assign(parts[i], { i: id, code, name: labels.get(code), partner: true })
      }
    }
    // Adjacent input roles form one ligature. A just-combined result
    // is never fed back into a second ligature in the same pass.
    const source = []
    for (let i = 0; i < parts.length; i++) {
      const item = parts[i],
        next = parts[i + 1]
      if (item.kind === 'r' && next?.kind === 'r') {
        const combined = joinedRoles.get(roleName(item) + '|' + roleName(next))
        if (combined !== undefined) {
          const code = 'r' + combined
          source.push({
            kind: 'r',
            slot: 'r',
            code,
            i: combined,
            name: labels.get(code),
            phrase: item.phrase + ' ' + next.phrase,
            sources: [item.start, next.start],
          })
          i++
          continue
        }
      }
      source.push(item)
    }
    for (let i = 0; i < source.length; i++) {
      const item = source[i]
      if (item.kind !== 's') continue
      const previous = source[i - 1]
      const verb = roleName(previous?.kind === 'c' ? source[i - 2] : previous)
      if (!verb) continue
      const target = v.targets?.find((rule) => rule.scene === v.scenes[item.i] && rule.verbs.includes(verb))
      const actor = target && findActor(target.object)
      if (actor) Object.assign(item, actor, { phrase: item.phrase, fromScene: target.scene })
    }
    const result = []
    for (const [i, part] of source.entries()) {
      result.push(part)
      const prop = defaults.get(roleName(part)),
        next = source[i + 1]
      if (
        !prop ||
        source[i - 1]?.kind !== 'o' ||
        (next && !['r', 'l', 's', 'h', 'seed', 'f'].includes(next.kind))
      )
        continue
      const actor = findActor(prop)
      if (actor) result.push({ ...actor, inferred: true })
    }
    // A prompt with two named subjects may imply a prop and a link.
    // Some editions allow an accessory on the actor or on the target.
    // Keep the original hue beside its explicitly named subject.
    if (propInsertions.size) {
      const nouns = result.flatMap((item, i) => (item.kind === 'o' ? [i] : []))
      if (nouns.length !== 2 && nouns.length !== 3) return result
      let first = nouns[0]
      if (nouns.length === 3) {
        const gear = (rules, index) => {
          const owner = nouns[index]
          const obj = owner + (result[owner + 2]?.kind === 'c' ? 3 : 2)
          const role = roleName(result[owner + 1])
          return (
            obj === nouns[index + 1] &&
            rules?.some((rule) => rule.role === role && rule.objects.includes(v.objects[result[obj].i]))
          )
        }
        if (gear(v.insertAfter, 0)) first = nouns[1]
        else if (!gear(v.insertBefore, 1)) {
          const action = propInsertions.get(roleName(result[first + 1]))
          const secondRole = roleName(result[nouns[1] + 1])
          const end = nouns[1] + (result[nouns[1] + 2]?.kind === 'c' ? 3 : 2)
          if (end !== nouns[2] || !action?.nested?.includes(secondRole)) return result
        }
      }
      const rule = propInsertions.get(roleName(result[first + 1]))
      const second = result[first + (result[first + 2]?.kind === 'c' ? 3 : 2)]
      if (rule && second?.kind === 'o') {
        const raw = v.objects[second.i]
        const prop = findActor(rule.prop)
        const i = roleIndex.get(rule.link)
        if (
          prop &&
          i !== undefined &&
          !rule.omit?.includes(raw) &&
          (!rule.only || rule.only.includes(raw))
        ) {
          const code = 'r' + i,
            name = labels.get(code)
          const link = { kind: 'r', slot: 'r', i, code, name, phrase: index.get(code)?.phrase || name }
          result.splice(
            first + 2,
            0,
            { ...prop, inferred: true, inserted: true },
            { ...link, inferred: true, inserted: true },
          )
        }
      }
    }
    return result
  }
  function scan(words, locale = '') {
    const normal = clear(words)
    const tokens = normal ? normal.split(' ') : []
    const slots = {},
      extra = [],
      skipped = [],
      unknown = [],
      unused = [],
      suppressed = []
    let region = locale
    const groups = tokens.map((phrase, start) => {
      const row = { phrase, start, end: start + 1 }
      if (markers.has(phrase)) {
        region = markers.get(phrase)
        return { ...row, kind: 'marker', region }
      }
      if (/^\d{4}$/.test(phrase)) {
        const record = { ...row, kind: 'seed', slot: 'seed', name: phrase, i: +phrase }
        if (!slots.seed) slots.seed = record
        else extra.push(phrase)
        return record
      }
      return region ? { ...row, region } : row
    })
    if (region && languages) match(groups, 'region')
    match(groups, 'english')
    if (fallback) fill(groups)
    if (languages) match(groups, 'shared')
    // The language program has already processed any recognized compound.
    // Keep the end of a contraction attached to its word in the transcript.
    // An isolated s or d should still be identified as unrecognized.
    const negated = !region && /\b(?:not|without|no|never|[a-z]+n['’]t)\b/i.test(words)
    if (/['’]/.test(words)) {
      const source = words.normalize('NFC')
      const parts = [...source.matchAll(/[a-z0-9À-ÖØ-öø-ÿŒœẞ]+/gi)]
      if (parts.length === tokens.length) {
        for (const g of groups) {
          if (g.kind || !g.start || !/^(s|d|ve|re|ll|m|t)$/.test(g.phrase)) continue
          const first = parts[g.start],
            prev = parts[g.start - 1]
          const mark = source.slice(prev.index + prev[0].length, first.index)
          if (mark !== "'" && mark !== '’') continue
          g.joined = mark
          if (g.phrase === 't' && negated) {
            const before = groups.find((part) => !part.kind && part.end === g.start)
            if (before) before.negation = true
          }
        }
      }
    }
    for (const part of groups)
      if (!part.kind) {
        skipped.push(part.phrase)
        if (!filler.has(part.phrase) && !part.joined && !part.negation) unknown.push(part.phrase)
      }
    // Move a postpositive adjective immediately following a noun to that
    // noun's color position. Preserve source order for the explanation.
    const ordered = groups.filter((g) => g.kind && g.kind !== 'ignore' && g.kind !== 'marker')
    if (languages) {
      const adjacent = ordered.map((g, j) => g.postpositive && ordered[j - 1]?.kind === 'o')
      for (const [j, move] of adjacent.entries())
        if (move) [ordered[j - 1], ordered[j]] = [ordered[j], ordered[j - 1]]
    }
    if (
      fallback &&
      ordered.some((g) => ['o', 's', 'l', 'c'].includes(g.kind) && (!g.fallback || g.rank !== 6))
    ) {
      for (const g of ordered)
        if (g.fallback && g.rank === 6) {
          g.suppressed = true
          suppressed.push(g.phrase)
        }
    }
    // The font removes filler before it expands a quantity token. A pair
    // consumes a noun with at most two intervening color modifiers.
    const recognized = ordered.filter((g) => !g.suppressed),
      expanded = []
    for (let j = 0; j < recognized.length; j++) {
      const part = recognized[j]
      if (part.kind !== 'q') {
        expanded.push(part)
        continue
      }
      // Quantity and size markers stay in the OpenType stream until
      // after action disambiguation. "Behind two mountains" must not
      // collapse into the same target as "behind the mountains".
      expanded.push(part)
      let next = j + 1
      while (next < j + 3 && ['c', 'z'].includes(recognized[next]?.kind)) next++
      if (duet && (part.code === 'q0' || (trio && part.code === 'q1')) && recognized[next]?.kind === 'o') {
        const command = recognized.slice(j + 1, next + 1)
        for (let n = 0; n < (part.code === 'q0' ? 2 : 3); n++)
          expanded.push(
            ...command.map((g) => ({ ...g, quantity: part.start, copy: n > 0 || g.kind === 'o' })),
          )
        j = next
      } else if (pairedEnd(recognized, j) < 0 && !leadingGroup(recognized, j)) extra.push(part.phrase)
    }
    const pigments = [],
      relations = []
    for (const [pos, part] of actions(expanded).entries()) {
      if (['seed', 'z', 'p', 'q'].includes(part.kind)) continue
      if (duet && part.kind === 'c') {
        pigments.push({ ...part, pos })
        continue
      }
      if (duet && part.kind === 'r') {
        relations.push({ ...part, pos })
        continue
      }
      if (duet && part.kind === 'o' && slots.o) part.slot = actors.find((k) => !slots[k]) || actors.at(-1)
      if (slots[part.slot]) extra.push(part.phrase)
      else slots[part.slot] = { ...part, pos }
    }
    let layout
    const inferredLinks = {}
    if (duet) {
      for (const color of pigments) {
        const i = actors.findIndex((k) => slots[k] && color.pos < slots[k].pos)
        const key = !slots.o2 ? 'c' : i < 0 ? (trio ? '' : 'c2') : hues[i]
        if (!key || slots[key]) extra.push(color.phrase)
        else slots[key] = { ...color, slot: key }
      }
      // A relation belongs to one pair of neighboring subjects. Ignore
      // a preposition used only before an independent scene.
      for (const r of relations) {
        const pair = links.find(
          (k, i) =>
            slots[actors[i + 1]] && r.pos > slots[actors[i]].pos && r.pos < slots[actors[i + 1]].pos,
        )
        if (pair) {
          if (!slots[pair]) slots[pair] = { ...r, slot: pair }
          else extra.push(r.phrase)
        } else if (
          roleName(r) !== 'solo' &&
          !filler.has(r.phrase) &&
          !(r.lang && ['inside', 'on', 'under', 'over', 'beside'].includes(r.name))
        )
          unused.push(r.phrase)
      }
      // Keep the original codes for edits. The effective role and second
      // subject explain any model-specific change, e.g. a car may turn
      // into an open vehicle when it needs a driver.
      function resolve(key, obj, previous) {
        const r = slots[key]
        if (!obj || !v.relations) return {}
        const raw = v.objects[obj.i]
        const role = r ? v.relations[r.i] : v.relations.find((row) => row.name === 'beside')
        if (!role) return {}
        const override = v.overrides?.find((rule) => rule.when === role.name && rule.object === raw)
        let effective = v.relations.find((rule) => rule.name === override?.role) || role
        if (previous && effective.name === 'beside') {
          const accessory = v.accessoryLinks?.find(
            (row) => row.after === previous.name && row.object === raw,
          )
          const attached = accessory && v.relations.find((row) => row.name === accessory.role)
          if (attached) {
            effective = attached
            // No input term belongs to a missing connector. Keep the
            // effective action separate so edits preserve the user's words.
            if (!r) inferredLinks[key] = attached.name.replaceAll('-', ' ')
          }
        }
        if (r && effective !== role) r.resolved = effective.name.replaceAll('-', ' ')
        const vehicle =
          override?.variant || (['driving', 'piloting'].includes(effective.name) && v.vehicleMap?.[raw])
        if (vehicle) {
          const i = v.objects.indexOf(vehicle)
          if (i !== -1) {
            obj.resolved = vehicle.replaceAll('-', ' ')
            obj.resolvedIndex = i
          }
        }
        return { name: effective.name, override: override?.setting, setting: effective.setting }
      }
      const first = resolve('r', slots.o2)
      const second = resolve('r2', slots.o3, first)
      const third = resolve('r3', slots.o4, second)
      if (slots.o4) {
        layout = v.quads?.find(
          (row) => row.first === first.name && row.second === second.name && row.third === third.name,
        )
        if (!layout)
          layout = { name: v.defaultQuadName || 'four across', index: v.defaultQuad, fallback: true }
      } else if (slots.o3) {
        layout = v.triples?.find((row) => row.first === first.name && row.second === second.name)
        if (!layout)
          layout = { name: v.defaultName || 'three across', index: v.defaultTriple, fallback: true }
      }
      let setting =
        first.override ||
        second.override ||
        third.override ||
        layout?.setting ||
        first.setting ||
        second.setting ||
        third.setting
      if (!slots.o && slots.l) setting = 'mountains'
      if (!slots.s && setting) {
        const code = 's' + v.scenes.indexOf(setting)
        if (index.has(code)) slots.s = { ...index.get(code), implicit: true }
      }
    }
    return {
      normal,
      slots,
      groups,
      extra,
      skipped,
      unknown,
      unused,
      suppressed,
      layout,
      inferredLinks,
      locale: region,
      negated,
    }
  }
  function change(words, k, code, selected = '', locale = '') {
    let target = slot(k)
    const article = (word) =>
      /^(hour|honest)|^[aeiou]/i.test(word) && !/^uni(corn|form|t|cycle|vers)/i.test(word) ? 'an' : 'a'
    const { slots } = scan(words, locale)
    // Normally edit the explicitly typed nouns, leaving the
    // intermediate prop to be inferred again. Choosing the prop itself
    // (or adding another actor) intentionally makes it explicit.
    const insertAt = (items) => actors.findIndex((k) => items[k]?.inserted)
    const at = insertAt(slots)
    const propKeys = [actors[at], links[at], hues[at]]
    const actorsUsed = (items) => actors.filter((key) => items[key]).length
    const used = actorsUsed(slots)
    const useInput =
      at > 0 &&
      !(code && propKeys.includes(target)) &&
      actors.indexOf(target) < used &&
      hues.indexOf(target) < used &&
      links.indexOf(target) < used - 1
    const explicitSlots = (parts) => {
      const n = insertAt(parts)
      if (n < 1) return
      for (const keys of [actors, hues, links]) {
        for (let i = n; i < keys.length; i++) {
          const key = keys[i],
            following = keys[i + 1]
          if (parts[following]) parts[key] = { ...parts[following], slot: key }
          else delete parts[key]
        }
      }
    }
    if (useInput) {
      if (!code && propKeys.includes(target)) target = links[at - 1]
      else {
        const keys = [actors, hues, links].find((keys) => keys.indexOf(target) > at)
        if (keys) target = keys[keys.indexOf(target) - 1]
      }
      explicitSlots(slots)
    }
    const local = preferredWords.get(locale)
    if (locale && code && aliases.get(locale)?.table.get(selected)?.code !== code) {
      selected = local?.get(code)?.phrase || selected
    }
    const previous = slots[target]
    const inferredTarget = actors[links.indexOf(target) + 1]
    if (
      target[0] === 'r' &&
      code &&
      slots.o &&
      (!slots[inferredTarget] || slots[inferredTarget].inferred)
    ) {
      const action = index.get(code)
      if (action && defaults.has(roleName(action))) {
        const subject = slots[actors[links.indexOf(target)]]
        const hue = slots[hues[links.indexOf(target)]]
        const parts = [...words.matchAll(/[a-z0-9À-ÖØ-öø-ÿŒœẞ]+/gi)]
        const after = parts[Math.max(subject?.end || 0, hue?.end || 0) - 1]
        const start = previous ? parts[previous.start]?.index : after?.index + after?.[0].length
        const last = previous ? parts[previous.end - 1] : after
        if (Number.isInteger(start) && last) {
          const end = last.index + last[0].length
          // An adjacent preposition can form another verb (e.g.
          // “riding in”). Try an equivalent spelling before rebuilding.
          const forms = [selected, action.phrase, ...(v.relations[action.i]?.phrases || [])]
          for (const word of new Set(forms.filter(Boolean))) {
            const candidate = words.slice(0, start) + (previous ? '' : ' ') + word + words.slice(end)
            const result = scan(candidate, locale).slots
            if (result[target]?.code === code && result[inferredTarget]?.inferred) return candidate
          }
          // Joining a verb and a scene preposition can create another
          // action. Put the scene first if that preserves both choices.
          if (slots.s && !slots.s.implicit && slots.s.start >= (previous?.end || subject?.end)) {
            const where = words
              .slice(end)
              .trim()
              .replace(/^[, -]+/, '')
            for (const word of new Set(forms.filter(Boolean))) {
              const candidate = where + ', ' + words.slice(0, start) + (previous ? '' : ' ') + word
              const result = scan(candidate, locale).slots
              if (
                result[target]?.code === code &&
                result[inferredTarget]?.inferred &&
                result.s?.code === slots.s.code &&
                result.o?.code === slots.o.code
              )
                return candidate
            }
          }
        }
      }
    }
    if (target[0] === 'r' && !code && slots[inferredTarget]?.inferred) {
      delete slots[inferredTarget]
      delete slots[hues[links.indexOf(target) + 1]]
    }
    if (slots.s?.implicit) delete slots.s
    if (code) slots[target] = { ...index.get(code), phrase: selected || index.get(code).phrase }
    else {
      delete slots[target]
      if (actors.includes(target)) {
        // Keep each color with its subject when one is removed. Remove
        // the preceding action too, or the first when removing subject 1.
        const removed = actors.indexOf(target)
        function compact(keys, from) {
          for (let i = from; i < keys.length; i++) {
            const next = slots[keys[i + 1]]
            if (next) slots[keys[i]] = next
            else delete slots[keys[i]]
          }
        }
        compact(actors, removed)
        compact(hues, removed)
        compact(links, Math.max(0, removed - 1))
      }
    }
    if (slots.o2 && !slots.o) {
      slots.o = slots.o2
      delete slots.o2
    }
    for (const [i, k] of links.entries()) if (!slots[actors[i + 1]]) delete slots[k]
    const matches = (candidate) => {
      const actual = scan(candidate, locale).slots
      const inserted = insertAt(actual)
      if (inserted > 0 && actorsUsed(actual) > actorsUsed(slots)) explicitSlots(actual)
      if (actual.s?.implicit) delete actual.s
      return tracked.every(
        (key) =>
          actual[key]?.code === slots[key]?.code ||
          (slots[key]?.kind === 'o' && slots[key].inferred && actual[key]?.resolvedIndex === slots[key].i),
      )
    }
    // A framing instruction can be added or reset independently. Preserve
    // the original prompt, including words not used by this model.
    if (target === 'f' && !previous && code) {
      const prefix = slots.f.phrase
      const candidate = words.trim() ? prefix + ', ' + words : prefix
      if (matches(candidate)) return candidate
    }
    if (target === 'f' && previous && !code) {
      const wordsOnly = [...words.matchAll(/[a-z0-9À-ÖØ-öø-ÿŒœẞ]+/gi)]
      const first = wordsOnly[previous.start],
        last = wordsOnly[previous.end - 1]
      if (first && last) {
        const head = words.slice(0, first.index).trimEnd()
        const tail = words.slice(last.index + last[0].length).replace(/^[ ,.-]+/, '')
        const candidate = [head, tail]
          .filter(Boolean)
          .join(' ')
          .replace(/[, -]+$/, '')
        if (matches(candidate)) return candidate
      }
    }
    // Prefer a single, in-place edit. Preserve casing, synonyms, unknown
    // words and surrounding text when they still resolve to the same slots.
    const posed = slots.f?.repeatedScene || actors.some((key) => slots[key]?.inferred)
    if (code && (!previous || previous.implicit) && ['s', 'l'].includes(target) && posed) {
      const candidate = words + ', ' + slots[target].phrase
      if (matches(candidate)) return candidate
    }
    if (code && !previous && hues.includes(target)) {
      const noun = slots[actors[hues.indexOf(target)]]
      if (noun?.start !== undefined && !noun.copy) {
        const first = [...words.matchAll(/[a-z0-9À-ÖØ-öø-ÿŒœẞ]+/gi)][noun.start]
        if (first) {
          const color = slots[target].phrase
          const before = words.slice(0, first.index).replace(/\b(?:a|an) $/i, article(color) + ' ')
          const candidate = before + color + ' ' + words.slice(first.index)
          if (matches(candidate)) return candidate
        }
      }
    }
    if (code && previous && !previous.copy && previous.start !== undefined) {
      const tokens = [...words.matchAll(/[a-z0-9À-ÖØ-öø-ÿŒœẞ]+/gi)]
      const first = tokens[previous.start],
        last = tokens[previous.end - 1]
      if (first && last) {
        const replacement = slots[target].phrase
        let before = words.slice(0, first.index)
        if (!locale && (actors.includes(target) || hues.includes(target))) {
          before = before.replace(/\b(a|an) $/i, (old) => {
            if (/^(a|an|the) /i.test(replacement)) return ''
            const a = article(replacement)
            return (old[0] === 'A' ? 'A' + a.slice(1) : a) + ' '
          })
        }
        const candidate = before + replacement + words.slice(last.index + last[0].length)
        if ((locale || target !== 's' || posed) && matches(candidate)) return candidate
      }
    }
    const join = (xs, separator = ' ') => xs.filter(Boolean).join(separator)
    const phrase = (key) => {
      const entry = slots[key]
      if (!entry) return ''
      return entry.copy || entry.sources || entry.partner
        ? index.get(entry.code)?.phrase || entry.phrase
        : entry.phrase
    }
    const noun = (o, c) => {
      const item = join([c, o])
      if (!o || /^(a |an |the |two )/.test(item)) return item
      return article(item) + ' ' + item
    }
    const a = phrase('o'),
      b = phrase('o2'),
      third = phrase('o3'),
      fourth = phrase('o4')
    const c = slots.c?.kind === 'c' ? phrase('c') : '',
      d = phrase('c2'),
      last = phrase('c3'),
      fourthColor = phrase('c4')
    const s = phrase('s'),
      name = slots.s?.name || ''
    const l = slots.c?.kind === 'l' ? phrase('c') : phrase('l')
    const where = {
      space: 'in',
      mars: 'on',
      underwater: '',
      moon: 'on the',
      sky: 'in the',
      road: 'on the',
      islands: 'on the',
      mountains: 'in the',
      beach: 'on the',
      ocean: 'in the',
      school: 'at',
      lake: 'on a',
      cafe: 'in a',
      bridge: 'on a',
      airport: 'at the',
      street: 'on the',
    }
    const link = Object.hasOwn(where, name) ? where[name] : 'in the'
    const area = s && (a ? join([link, s]) : s)
    const when =
      l &&
      (!a && !s
        ? l
        : ['sunset', 'night', 'twilight', 'sunrise', 'dusk', 'dawn'].includes(l)
          ? 'at ' + l
          : l)
    const relation = phrase('r'),
      action = phrase('r2'),
      finalAction = phrase('r3')
    const neutral = ['and', 'with', 'plus', 'also'].find((word) => !wordMap.has(word)) || 'and'
    const pair = (r, o, c) => {
      const hasArticle = /\b(a|an|the)(?: (?:tiny|giant|huge|little|small|second))?$/.test(r)
      const label = hasArticle ? r.replace(/\b(?:a|an)$/, article(c || o)) : r
      return o ? join([label || neutral, hasArticle ? join([c, o]) : noun(o, c)]) : ''
    }
    const angle = phrase('f')
    if (locale) {
      // Keep a localized edit in the active language. Only the selected
      // phrase is changed in place when possible, otherwise retain the
      // matched words in an order accepted by the OpenType grammar.
      const nounInLanguage = (item, hue) => {
        const post = aliases.get(locale)?.table.get(hue)?.postpositive
        return post ? join([item, hue]) : join([hue, item])
      }
      const rebuilt = join([
        angle,
        nounInLanguage(a, c),
        relation,
        nounInLanguage(b, d),
        action,
        nounInLanguage(third, last),
        finalAction,
        nounInLanguage(fourth, fourthColor),
        s,
        l,
      ])
      if (matches(rebuilt)) return rebuilt
    }
    const clauses = [
      pair(relation, b, d),
      pair(action, third, last),
      pair(finalAction, fourth, fourthColor),
    ]
    const sentence = (parts) => join([angle && angle + ',', noun(a, c), ...parts, area, when])
    // Editing the color of an instrument should not spell out every
    // implied prop in the sentence. Keep other actions in their short
    // form and test natural alternatives before using a class alias.
    if (!locale && actors.some((k) => slots[k]?.inferred && !slots[k].inserted)) {
      const compact = clauses.slice()
      for (const [i, key] of links.entries()) {
        const object = slots[actors[i + 1]]
        if (object?.inferred && !object.inserted && !slots[hues[i + 1]]) compact[i] = phrase(key)
      }
      const changed = hues.indexOf(target)
      const prop = slots[actors[changed]],
        verb = slots[links[changed - 1]]
      if (changed > 0 && prop?.inferred && !prop.inserted && verb && code) {
        const forms = v.relations[verb.i]?.phrases || []
        const main = index.get(verb.code)?.phrase
        const spellings = new Set(
          [
            ...forms.filter((term) => / (?:on|into|at|with)$/.test(term)).slice(0, 3),
            main,
            verb.phrase,
          ].filter(Boolean),
        )
        for (const suffix of new Set([prop.name.replace(/^action /, ''), prop.phrase])) {
          for (const word of spellings) {
            const edited = compact.slice()
            edited[changed - 1] = pair(word, suffix, phrase(target))
            const text = sentence(edited)
            if (matches(text)) return text
          }
        }
      }
      const shorter = sentence(compact)
      if (matches(shorter)) return shorter
    }
    const candidate = sentence(clauses)
    if (matches(candidate)) return candidate
    // Separate the terms with an inert word if a compound noun would
    // accidentally override an independently selected color or setting.
    return join(
      [angle, c, a, relation, d, b, action, last, third, finalAction, fourthColor, fourth, s, l],
      ' ' + neutral + ' ',
    )
  }
  function search(query = '', kind = '', n = 90, locale = '') {
    const s = clear(query)
    const ok = (e) => !kind || e.kind === kind
    const local = locale ? preferredWords.get(locale) : null
    if (!s)
      return rows
        .filter(ok)
        .slice(0, n)
        .map((e) => local?.get(e.code) || e)
    const found = new Map()
    function consider(e) {
      if (!e.name || !ok(e)) return
      const match =
        e.phrase === s
          ? 0
          : e.name === s
            ? 1
            : e.name.startsWith(s)
              ? 2
              : e.phrase.startsWith(s)
                ? 3
                : e.name.includes(s)
                  ? 4
                  : e.phrase.includes(s)
                    ? 5
                    : -1
      if (match < 0) return
      const score = match * 10000 + (e.rank || 0) * 100 + (e === index.get(e.code) ? 0 : e.phrase.length)
      if (!found.has(e.code) || found.get(e.code).score > score) found.set(e.code, { e, score })
    }
    for (const e of entries) consider(e)
    if (languages) for (const e of aliases.get(locale)?.table.values() || []) consider(e)
    return [...found.values()]
      .sort((a, b) => a.score - b.score || a.e.name.localeCompare(b.e.name, 'en'))
      .slice(0, n)
      .map(({ e }) => (local && e.lang !== locale ? local.get(e.code) || e : e))
  }
  return { scan, change, search, clear, index, rows, labels }
}

// The same [label, rank] occurs in many fallback entries. Intern these
// pairs before shipping the lab. The dictionary can look up a pair lazily
// without building an object for each spelling when the page opens.
export function packFallback(v) {
  if (!v.fallback) return v
  const fallback = Object.create(null),
    ids = new Map(),
    pairs = []
  let span = 1
  for (const [phrase, pair] of Object.entries(v.fallback)) {
    const key = pair.join('/')
    if (!ids.has(key)) {
      ids.set(key, pairs.length)
      pairs.push(pair)
    }
    fallback[phrase] = ids.get(key)
    span = Math.max(span, phrase.split(' ').length)
  }
  return { ...v, fallback, fallbackPairs: pairs, fallbackSpan: span }
}
