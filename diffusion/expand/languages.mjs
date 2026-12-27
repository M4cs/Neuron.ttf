/**
 * Optional locale helpers for the engine's word tokenizer.
 * The caller supplies encode() before committing the shared 2-letter prefixes.
 * No host-side prompt translation. All decisions become GSUB operations.
 */
import { lig, reverse } from '../type.mjs'

// NFD leaves these letters unsplit. Map each to two ordinary Latin letters
// before finding word boundaries. Preserve unaccented aliases as a fallback.
export function latinPairs({ f, l, alloc, vocab: v }, glyph) {
  if (!v.languages) return
  const lookup = new Map()
  for (const [letters, pair] of [
    ['ßẞ', 'ss'],
    ['œŒ', 'oe'],
    ['æÆ', 'ae'],
  ]) {
    const [id] = alloc(1)
    for (const letter of letters) f.chars.set(letter.codePointAt(0), id)
    lookup.set(id, [...pair].map(glyph))
  }
  l.run(l.multiple(lookup))
}

export function prepareLocales(c, { encode, token, groups, alphabet, prefixes, punctuation }) {
  const { l, alloc, vocab: v } = c
  const pack = v.languages
  if (!pack) return { match() {}, shared() {}, colors() {} }
  const [neutral] = alloc(1)
  const post = alloc(groups.c.length),
    consumed = alloc(groups.c.length)
  const markerRules = [],
    scopedRules = [],
    plainRules = [],
    single = new Map(),
    reset = new Map(),
    modes = []
  const mapped = (code) => {
    if (code[0] !== 'r') return code
    const relation = pack.relations[Number(code.slice(1))]
    const i = v.relations.findIndex((row) => row.name === relation)
    return i < 0 ? null : 'r' + i
  }
  const target = (raw, invert) => {
    const key = mapped(raw)
    if (!key) return null
    return invert && key[0] === 'c' ? post[Number(key.slice(1))] : token(key)
  }
  // Default mode uses only validated, unambiguous forms. Keep explicit
  // English expressions from the active engine build ahead of all others.
  const known = new Set([...Object.keys(v.words), ...Object.keys(v.fallback || {})])
  const conflicts = (text) => {
    const parts = text.split(' ')
    for (let i = 0; i < parts.length; i++)
      for (let j = i + 1; j <= parts.length; j++) {
        if (known.has(parts.slice(i, j).join(' '))) return true
      }
    return false
  }
  for (const [term, [code]] of Object.entries(pack.shared || {})) {
    if (conflicts(term)) continue
    const isPost = pack.postpositive.some((lang) => pack.locales[lang]?.[term])
    const id = target(code, isPost)
    if (id == null) continue
    const keys = encode(term)
    if (keys.length > 1) plainRules.push([keys, id])
  }
  // Only the first glyph of each word needs a different locale identity.
  // The shared medial letters, end letters and separators remain intact.
  for (const [marker, lang] of Object.entries(pack.markers || {})) {
    if (!pack.locales[lang]) continue
    const ignored = Object.fromEntries((pack.ignore?.[lang] || []).map((word) => [word, [null]]))
    const phrases = { ...ignored, ...pack.locales[lang] }
    const [mode] = alloc(1)
    markerRules.push([encode(marker), mode])
    const replace = new Map()
    for (const term of Object.keys(phrases))
      for (const word of term.split(' ')) {
        const start = encode(word)[0]
        if (!replace.has(start)) {
          const [localized] = alloc(1)
          replace.set(start, localized)
          reset.set(localized, start)
        }
      }
    const postpositive = pack.postpositive.includes(lang)
    for (const [term, [code]] of Object.entries(phrases)) {
      const id = code == null ? punctuation : target(code, postpositive)
      if (id == null) continue
      const keys = encode(term).map((g) => replace.get(g) ?? g)
      if (keys.length === 1) single.set(keys[0], id)
      else scopedRules.push([keys, id])
    }
    modes.push({ mode, replace })
  }
  const drop = (ids) => l.run(l.multiple(new Map(ids.map((id) => [id, []]))))
  function match() {
    // Call immediately after l.run(lig(l,pairs)) and before English rules.
    if (markerRules.length) {
      l.run(lig(l, markerRules))
      const chars = [...alphabet, ...prefixes.values(), punctuation, ...groups.h, ...groups.u]
      l.run(l.multiple(new Map(chars.map((k) => [k, [neutral, k]]))))
      const propagate = []
      for (const { mode } of modes) {
        const replace = l.single(new Map([[neutral, mode]]))
        propagate.push(
          l.rule([neutral], [[0, replace]], [mode]),
          l.rule([neutral], [[0, replace]], [mode, chars]),
        )
      }
      l.run(l.add(6, propagate))
      l.run(
        l.add(
          6,
          modes.map(({ mode, replace }) => l.rule([[...replace.keys()]], [[0, l.single(replace)]], [mode])),
        ),
      )
      drop([neutral, ...modes.map((row) => row.mode)])
      if (scopedRules.length) l.run(lig(l, scopedRules))
      if (single.size) l.run(l.single(single))
      // Unrecognized words in a localized prompt can still be English.
      if (reset.size) l.run(l.single(reset))
    }
  }
  function shared() {
    // English first, or "cheval glass" would parse as a French horse.
    // Call after English fallback singletons, before filler suppression.
    if (plainRules.length) l.run(lig(l, plainRules))
  }
  function colors() {
    // Call immediately after dropping punctuation, before weak fallback
    // suppression and quantity copying. "sapo azul" becomes blue + toad.
    const [spare] = alloc(1)
    l.run(l.add(8, [reverse(l, post, consumed, [groups.o])]))
    l.run(l.single(new Map(post.map((id, i) => [id, groups.c[i]]))))
    l.run(l.multiple(new Map(groups.o.map((id) => [id, [spare, id]]))))
    l.run(
      l.add(
        8,
        groups.c.map((color, i) => reverse(l, [spare], [color], [], [groups.o, consumed[i]])),
      ),
    )
    drop([spare, ...consumed])
  }
  return { match, shared, colors }
}
