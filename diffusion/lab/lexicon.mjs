// The font always gets the user's actual words. This mirror of its longest
// word-boundary matches only explains the controls and dictionary suggestions.
export function lexicon(v, dual, duet = false, trio = false) {
  duet = duet || trio
  const kinds = { o: 'objects', s: 'scenes', c: 'colors', l: 'lights' }
  if (duet && v.relations?.length) kinds.r = 'relations'
  if (v.cameras?.length) kinds.f = 'cameras'
  const index = new Map(),
    wordMap = new Map(Object.entries(v.words))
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
      'a an the for at on in of to over by from with and or above atop near under as behind below into next up down around ' +
      'please can you would will could show draw picture image me give create make render generate art pixel scene illustration sketch view my this that i would like ' +
      'see want it there let look looks tell what how they he she we here is are was were have has of but do does'
    ).split(' '),
  )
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
      let next = j + 1
      while (next < j + 3 && ['c', 'z'].includes(recognized[next]?.kind)) next++
      if (duet && (part.code === 'q0' || (trio && part.code === 'q1')) && recognized[next]?.kind === 'o') {
        const command = recognized.slice(j + 1, next + 1)
        for (let n = 0; n < (part.code === 'q0' ? 2 : 3); n++)
          expanded.push(
            ...command.map((g) => ({ ...g, quantity: part.start, copy: n > 0 || g.kind === 'o' })),
          )
        j = next
      } else extra.push(part.phrase)
    }
    const pigments = [],
      relations = []
    for (const [pos, part] of expanded.entries()) {
      if (part.kind === 'seed' || part.kind === 'z') continue
      if (duet && part.kind === 'c') {
        pigments.push({ ...part, pos })
        continue
      }
      if (duet && part.kind === 'r') {
        relations.push({ ...part, pos })
        continue
      }
      if (duet && part.kind === 'o' && slots.o) part.slot = trio && slots.o2 ? 'o3' : 'o2'
      if (slots[part.slot]) extra.push(part.phrase)
      else slots[part.slot] = { ...part, pos }
    }
    let layout
    if (duet) {
      for (const color of pigments) {
        const key =
          !slots.o2 || color.pos < slots.o.pos ? 'c' : slots.o3 && color.pos > slots.o2.pos ? 'c3' : 'c2'
        const postfix = trio && slots.o2 && color.pos > (slots.o3 || slots.o2).pos
        if (postfix || slots[key]) extra.push(color.phrase)
        else slots[key] = { ...color, slot: key }
      }
      // Only a connector between the two nouns selects a layout. For
      // example, "in" before a trailing scene must leave a pair side by side.
      for (const r of relations) {
        const pair =
          slots.o2 && r.pos > slots.o.pos && r.pos < slots.o2.pos
            ? 'r'
            : slots.o3 && r.pos > slots.o2.pos && r.pos < slots.o3.pos
              ? 'r2'
              : ''
        if (pair) {
          if (!slots[pair]) slots[pair] = { ...r, slot: pair }
          else extra.push(r.phrase)
        } else if (
          !filler.has(r.phrase) &&
          !(r.lang && ['inside', 'on', 'under', 'over', 'beside'].includes(r.name))
        )
          unused.push(r.phrase)
      }
      // Keep the original codes for edits. The effective role and second
      // subject explain any model-specific change, e.g. a car may turn
      // into an open vehicle when it needs a driver.
      function resolve(r, obj) {
        if (!obj || !v.relations) return {}
        const raw = v.objects[obj.i]
        const role = r ? v.relations[r.i] : v.relations.find((row) => row.name === 'beside')
        if (!role) return {}
        const override = v.overrides?.find((rule) => rule.when === role.name && rule.object === raw)
        const effective = v.relations.find((rule) => rule.name === override?.role) || role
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
      const first = resolve(slots.r, slots.o2)
      const second = resolve(slots.r2, slots.o3)
      if (slots.o3) {
        layout = v.triples?.find((row) => row.first === first.name && row.second === second.name)
        if (!layout)
          layout = { name: v.defaultName || 'three across', index: v.defaultTriple, fallback: true }
      }
      let setting = first.override || second.override || layout?.setting || first.setting || second.setting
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
      locale: region,
      negated,
    }
  }
  function change(words, k, code, selected = '', locale = '') {
    const target = slot(k)
    const article = (word) =>
      /^(hour|honest)|^[aeiou]/i.test(word) && !/^uni(corn|form|t|cycle|vers)/i.test(word) ? 'an' : 'a'
    const { slots } = scan(words, locale)
    const local = preferredWords.get(locale)
    if (locale && code && aliases.get(locale)?.table.get(selected)?.code !== code) {
      selected = local?.get(code)?.phrase || selected
    }
    const previous = slots[target]
    if (slots.s?.implicit) delete slots.s
    if (code) slots[target] = { ...index.get(code), phrase: selected || index.get(code).phrase }
    else {
      delete slots[target]
      if (target === 'o' || target === 'o2' || target === 'o3') {
        // Removing one actor shifts its neighbors, colors and connectors.
        const names = ['o', 'o2', 'o3'],
          colors = ['c', 'c2', 'c3']
        for (let i = names.indexOf(target); i < 3; i++) {
          for (const keys of [names, colors]) {
            if (i < 2 && slots[keys[i + 1]]) slots[keys[i]] = slots[keys[i + 1]]
            else delete slots[keys[i]]
          }
        }
        if (target !== 'o3') {
          if (slots.r2) slots.r = slots.r2
          else delete slots.r
        }
        delete slots.r2
      }
    }
    if (slots.o2 && !slots.o) {
      slots.o = slots.o2
      delete slots.o2
    }
    if (!slots.o2) delete slots.r
    if (!slots.o3) delete slots.r2
    const matches = (candidate) => {
      const actual = scan(candidate, locale).slots
      if (actual.s?.implicit) delete actual.s
      return ['o', 'o2', 'o3', 'c', 'c2', 'c3', 'r', 'r2', 's', 'l', 'f'].every(
        (key) => actual[key]?.code === slots[key]?.code,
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
    if (code && previous && !previous.copy && previous.start !== undefined) {
      const tokens = [...words.matchAll(/[a-z0-9À-ÖØ-öø-ÿŒœẞ]+/gi)]
      const first = tokens[previous.start],
        last = tokens[previous.end - 1]
      if (first && last) {
        const replacement = slots[target].phrase
        let before = words.slice(0, first.index)
        if (!locale && ['o', 'o2', 'o3', 'c', 'c2', 'c3'].includes(target)) {
          before = before.replace(/\b(a|an) $/i, (old) => {
            if (/^(a|an|the) /i.test(replacement)) return ''
            const a = article(replacement)
            return (old[0] === 'A' ? 'A' + a.slice(1) : a) + ' '
          })
        }
        const candidate = before + replacement + words.slice(last.index + last[0].length)
        if ((locale || target !== 's') && matches(candidate)) return candidate
      }
    }
    const join = (xs, separator = ' ') => xs.filter(Boolean).join(separator)
    const phrase = (key) => {
      const entry = slots[key]
      if (!entry) return ''
      return entry.copy ? index.get(entry.code)?.phrase || entry.phrase : entry.phrase
    }
    const noun = (o, c) => {
      const item = join([c, o])
      if (!o || /^(a |an |the |two )/.test(item)) return item
      return article(item) + ' ' + item
    }
    const a = phrase('o'),
      b = phrase('o2'),
      third = phrase('o3')
    const c = slots.c?.kind === 'c' ? phrase('c') : '',
      d = phrase('c2'),
      last = phrase('c3')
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
      action = phrase('r2')
    const neutral = ['and', 'with', 'plus', 'also'].find((word) => !wordMap.has(word)) || 'and'
    const pair = (r, o, c) => {
      const hasArticle = /\b(a|an|the)(?: (?:tiny|giant|huge|little|small|second))?$/.test(r)
      return o ? join([r || neutral, hasArticle ? join([c, o]) : noun(o, c)]) : ''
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
        s,
        l,
      ])
      if (matches(rebuilt)) return rebuilt
    }
    const candidate = join([
      angle && angle + ',',
      noun(a, c),
      pair(relation, b, d),
      pair(action, third, last),
      area,
      when,
    ])
    if (matches(candidate)) return candidate
    // Separate the terms with an inert word if a compound noun would
    // accidentally override an independently selected color or setting.
    return join([angle, c, a, relation, d, b, action, last, third, s, l], ' ' + neutral + ' ')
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
