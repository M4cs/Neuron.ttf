// The UI edits one string, displays it with the font and sets the PLAY axis.
// It never receives or predicts an image, a pixel array or a neural activation.
const $ = (id) => document.getElementById(id)
const on = (id, fn) => $(id).addEventListener('click', fn)
const pressed = (el, value) => el.setAttribute('aria-pressed', String(value))
const create = (tag, text = '', className = '') => {
  const el = document.createElement(tag)
  if (text !== '') el.textContent = text
  if (className) el.className = className
  return el
}
const fmt = (n) => n.toLocaleString('en-US')
const size = (n) => (n >= 1e6 ? (n / 1e6).toFixed(2) + ' MB' : (n / 1e3).toFixed(1) + ' kB')
const display = (s) => s.charAt(0).toUpperCase() + s.slice(1)
const random = (n) => Math.floor(Math.random() * n)
const seedCode = (x) => String(x).padStart(4, '0')
const withoutSeed = (text) => text.replace(/(^|[^a-z0-9])\d{4}(?![a-z0-9])/i, '$1').trim()
const dictionary = lexicon(vocabulary, cfg.dual, cfg.duet, cfg.trio)
const { prepare, suggest, alphabet: allowed } = promptTools(vocabulary, dictionary)
const { alphabet, steps, dual, duet, trio, relations, cameras } = cfg
const noiseLength = cfg.w * cfg.h * (cfg.channels ?? 1)
const motion = matchMedia('(prefers-reduced-motion:reduce)')
const art = $('art'),
  viewer = $('viewer'),
  prompt = $('prompt'),
  seed = $('seed')
const language = $('language')
const tags = Object.entries(vocabulary.languages?.markers || {})
const languages = new Map(tags.map(([mark, locale]) => [locale, mark]))
const samples = {
  es: ['Español', 'un sapo azul conduciendo un coche rojo'],
  fr: ['Français', 'un crapaud bleu qui conduit une voiture rouge'],
  it: ['Italiano', 'un rospo blu alla guida di una macchina rossa'],
  pt: ['Português', 'um sapo azul dirigindo um carro vermelho'],
  de: ['Deutsch', 'eine blaue Kröte fährt ein rotes Auto'],
}
if (tags.length) {
  language.hidden = false
  for (const code of ['', ...languages.keys()]) {
    const option = create('option', code ? samples[code]?.[0] || code : 'Auto')
    option.value = code
    if (code) option.lang = code
    language.append(option)
  }
}
const nativeLatin = /^[a-zA-Z0-9À-ÖØ-öø-ÿŒœẞ .,!?'()_-]+$/
const prefix = (locale) => (locale ? languages.get(locale) + ' ' : '')
// A picker inserts a real marker in the text. The same marker may also
// be typed directly or imported in a line from the no-script editor.
function splitLocale(words, selected = language.value) {
  const match = tags.find(
    ([tag]) => words.toLowerCase() === tag || words.toLowerCase().startsWith(tag + ' '),
  )
  return match
    ? { locale: match[1], body: words.slice(match[0].length).trimStart() }
    : { locale: selected, body: words }
}
function normalize(body, locale) {
  return locale && nativeLatin.test(body) ? { text: body, edits: [], ignored: [] } : prepare(body)
}
function draft() {
  const { locale, body } = splitLocale(prompt.value.trim())
  const prepared = normalize(body, locale).text
  return { locale, prepared, info: dictionary.scan(prepared, locale) }
}
let mode = motion.matches ? 'stepped' : 'realtime',
  index = steps,
  playing = false,
  cycle = 0
let current,
  notice,
  ready = false,
  category = '',
  dictionarySlot = ''
const names = {
  o: duet ? 'Subject 1' : 'Subject',
  o2: 'Subject 2',
  o3: 'Subject 3',
  r: 'Action',
  r2: 'Action 2',
  s: 'Scene',
  c: duet ? 'Color 1' : dual ? 'Color' : 'Palette',
  c2: 'Color 2',
  c3: 'Color 3',
  l: 'Lighting',
  f: 'Framing',
}
const alternative = $('alternative'),
  alternatePath = alternative?.getAttribute('href')
if (vocabulary.fallback) {
  const key = create('span', 'Approximate')
  key.dataset.link = 'guess'
  document.querySelector('.wordKey [data-link=skip]').before(key)
}
const fields = relations
  ? ['o', 'o2', 'r', 'c', 'c2', 's', 'l']
  : duet
    ? ['o', 'o2', 'c', 'c2', 's', 'l']
    : dual
      ? ['o', 's', 'c', 'l']
      : ['o', 's', 'c']
document.body.classList.toggle('many', steps > 9)
document.body.classList.toggle('duet', duet)
document.body.classList.toggle('relations', relations)
document.body.classList.toggle('trio', trio)
document.body.classList.toggle('lenses', cameras)
if (cameras) {
  $('roll').title = 'Change seed and automatic framing'
  $('roll').setAttribute('aria-label', 'Random seed and automatic framing')
}
const numbered = (k) => /[23]$/.test(k)
function toast(text) {
  clearTimeout(notice)
  $('toast').textContent = text
  $('toast').hidden = false
  notice = setTimeout(() => ($('toast').hidden = true), 3100)
}
function reveal(text) {
  viewer.classList.toggle('literal', text)
  pressed($('viewText'), text)
  $('viewText').title = text ? 'Show the rendered image (T)' : 'Switch off the font (T)'
}
// A URL fragment belongs to the page and is never part of the HTTP request.
// Never put user text in a path, query string, log or fetch. Different
// resolutions require different noise lengths, so only the prompt, seed and
// transport settings carry across. No other model is fetched in advance.
const portablePrompt = (text) => text.length <= 160 && !/[\x00-\x1f\x7f<>|]/.test(text)
function shareSettings() {
  if (!current || !alternative) return
  const pending = parsePrompt(prompt.value, current.noise, seed.value)
  const { text, key, original, locale } = pending.error ? current : pending
  const fragment = new URLSearchParams({
    input: text,
    seed: key,
    mode,
    step: String(index),
    total: String(steps),
  })
  if (locale) fragment.set('lang', locale)
  // If an emoji or accent was expanded, preserve its spelling separately.
  // The receiving page must independently reproduce the same plain text.
  if (original !== text && portablePrompt(original)) {
    fragment.set('typed', original)
    if (fragment.toString().length > 1024) fragment.delete('typed')
  }
  alternative.setAttribute('href', alternatePath + '#' + fragment.toString())
}
function fromFragment() {
  const hash = location.hash.slice(1)
  if (!hash.startsWith('input=')) return null
  if (hash.length > 1024) return false
  const params = new URLSearchParams(hash)
  const locale = params.get('lang') || ''
  if (locale && !languages.has(locale)) return false
  const text = params.get('input') || '',
    key = params.get('seed') || '',
    playback = params.get('mode')
  const position = params.get('step'),
    count = params.get('total') || String(steps)
  if (
    text.length > 160 ||
    !(splitLocale(text, locale).locale ? nativeLatin : allowed).test(text) ||
    !/^\d{4}$/.test(key) ||
    !['stepped', 'realtime'].includes(playback) ||
    !/^\d{1,2}$/.test(position) ||
    !['8', '16', String(steps)].includes(count) ||
    +position > +count
  )
    return false
  const original = params.get('typed') || text
  if (!portablePrompt(original)) return false
  const rec = parsePrompt(original, cfg.noise, key, false, locale)
  const supplied = splitLocale(text, locale)
  if (rec.error || rec.key !== key || rec.text !== supplied.body || rec.locale !== supplied.locale)
    return false
  return { rec, playback, position: Math.round((Number(position) * steps) / Number(count)) }
}
function transport() {
  shareSettings()
  pressed($('realtime'), mode === 'realtime')
  pressed($('stepped'), mode === 'stepped')
  const play = $('play')
  const label = playing ? 'Pause' : index === steps ? 'Replay' : 'Play'
  $('playLabel').textContent = label
  play.setAttribute('aria-label', label)
  play.title = label + ' (Space)'
  if (playing) play.dataset.mode = 'pause'
  else if (index !== steps) play.dataset.mode = 'play'
  else delete play.dataset.mode
  $('back').disabled = index === 0
  $('next').disabled = index === steps
}
function position(k) {
  $('count').textContent = k + ' / ' + steps
  $('seek').value = k
  $('seek').setAttribute('aria-valuetext', 'Step ' + k + ' of ' + steps)
  $('seekWrap').style.setProperty('--percent', (100 * k) / steps + '%')
}
function frame(k) {
  index = Math.max(0, Math.min(steps, k))
  art.style.fontVariationSettings = '"PLAY" ' + index
  position(index)
  $('ticks').style.setProperty('--percent', (100 * index) / steps + '%')
  for (const [i, b] of [...$('ticks').children].entries()) {
    pressed(b, i === index)
    b.classList.toggle('done', i < index)
  }
  transport()
}
function pause() {
  cycle++
  playing = false
  transport()
}
function step(k) {
  pause()
  mode = 'stepped'
  reveal(false)
  frame(k)
}
function run(k = 0) {
  if (!ready) return
  const token = ++cycle
  mode = 'realtime'
  playing = true
  reveal(false)
  const advance = () => {
    if (token !== cycle) return
    const start = performance.now()
    frame(k)
    if (k++ >= steps) {
      pause()
      return
    }
    // Schedule the next pass only after a paint. A slow shaper must be
    // able to finish every step without building a backlog of callbacks.
    requestAnimationFrame(() =>
      requestAnimationFrame(() => {
        if (token !== cycle) return
        setTimeout(advance, Math.max(80, 530 - (performance.now() - start)))
      }),
    )
  }
  advance()
}
function toggle() {
  if (playing) pause()
  else run(index >= steps ? 0 : index)
}
function fullscreen() {
  const pending = document.fullscreenElement ? document.exitFullscreen() : viewer.requestFullscreen?.()
  if (pending) pending.catch(() => toast('Use the browser fullscreen command.'))
  else toast('Use the browser fullscreen command.')
}
for (let k = 0; k <= steps; k++) {
  const b = create('button')
  b.append(create('span', k))
  const label = k === 0 ? 'Initial noise' : k === steps ? 'Final image' : 'Step ' + k
  b.setAttribute('aria-label', label)
  b.title = label + ' (' + (k < 10 ? k : 'Shift + ' + (k - 10)) + ')'
  b.onclick = () => step(k)
  $('ticks').append(b)
}
// A narrow screen uses a native integer slider for a long schedule.
// Preview its position freely, then shape once on release. This keeps
// a slow text engine from queuing up intermediate positions while dragging.
for (let k = 0; k <= 4; k++) $('seekMarks').append(create('small', Math.round((steps * k) / 4)))
$('seek').oninput = () => {
  pause()
  mode = 'stepped'
  transport()
  position(+$('seek').value)
}
$('seek').onchange = () => step(+$('seek').value)
$('seek').onpointercancel = () => position(index)
on('stepped', () => step(index))
on('realtime', () => {
  if (!playing) run(index >= steps ? 0 : index)
})
on('back', () => step(index - 1))
on('next', () => step(index + 1))
on('play', toggle)
on('viewText', () => {
  pause()
  reveal(!viewer.classList.contains('literal'))
})
on('expand', fullscreen)
document.addEventListener('fullscreenchange', () =>
  $('expand').setAttribute('aria-label', document.fullscreenElement ? 'Exit fullscreen' : 'Fullscreen'),
)
document.addEventListener('visibilitychange', () => {
  if (document.hidden && playing) pause()
})
motion.addEventListener('change', (e) => {
  if (e.matches) step(index)
})
function readout(text, warning = false, rec) {
  const status = $('readout')
  status.textContent = text
  status.classList.toggle('warn', warning)
  if (!rec?.state?.unknown.length) return
  const fix = suggest(rec.state)
  if (!fix) return
  const b = create('button', 'Use “' + fix.term + '”', 'suggestion')
  b.type = 'button'
  b.title = 'Replace “' + fix.word + '” with “' + fix.term + '” and generate'
  b.onclick = () =>
    submit(rec.text.replace(new RegExp('\\b' + fix.word + '\\b', 'i'), fix.term), rec.key, rec.noise)
  status.append(' ', b)
}
// This only mirrors recognized phrases. The font still gets every actual
// input word, including filler, aliases, unknown terms and extra nouns.
function showWords(info, draft = false) {
  const terms = $('wordLine'),
    list = $('meanings')
  terms.replaceChildren()
  list.replaceChildren()
  terms.hidden = !draft && $('wordPanel').hidden
  const active = Object.values(info.slots)
  for (const g of info.groups) {
    const selected = active.find(
      (x) =>
        !x.implicit &&
        ((g.kind === 'seed' && x.kind === 'seed') ||
          (g.kind === 'q' && x.quantity === g.start) ||
          (g.code && x.code === g.code && x.start === g.start)),
    )
    const label = selected?.resolved || selected?.name
    const filler = !g.kind && !info.unknown.includes(g.phrase)
    const skip =
      g.suppressed ||
      info.unknown.includes(g.phrase) ||
      info.extra.includes(g.phrase) ||
      info.unused.includes(g.phrase)
    const kind = selected
      ? selected.fallback
        ? 'guess'
        : g.kind === 'q' || label === g.phrase
          ? 'match'
          : 'alias'
      : skip
        ? 'skip'
        : 'neutral'
    if (g.joined && terms.lastChild?.nodeType === Node.TEXT_NODE) terms.lastChild.remove()
    const span = create('span', (g.joined || '') + g.phrase)
    span.dataset.link = kind
    span.title = selected
      ? g.kind === 'q'
        ? 'Repeated subject'
        : (names[selected.slot] || 'Seed') + ' · ' + label
      : skip
        ? 'Skipped'
        : filler
          ? 'Filler'
          : 'Unused here'
    terms.append(span, ' ')
  }
  for (const k of ['c', 'o', 'r', 'c2', 'o2', 'r2', 'c3', 'o3', 's', 'l', 'f']) {
    const item = info.slots[k]
    if (!item) continue
    const label = item.resolved || item.name
    const text = item.implicit
      ? label + ' (default)'
      : item.fallback
        ? item.phrase + ' ≈ ' + label
        : item.phrase === label
          ? label
          : item.phrase + ' → ' + label
    list.append(create('dt', info.slots.o3 && k === 'r' ? 'Action 1' : names[k]), create('dd', text))
  }
  if (info.locale)
    list.append(
      create('dt', 'Language'),
      create('dd', (samples[info.locale]?.[0] || info.locale) + ' · ' + languages.get(info.locale)),
    )
  if (cameras && !info.slots.f && (info.slots.o || info.slots.s)) {
    const key = info.slots.seed?.i ?? Number(seed.value || 5218)
    const frame = vocabulary.cameras?.[vocabulary.cameraSeeds?.[key % 100]]
    list.append(create('dt', 'Framing'), create('dd', (frame ? frame.name : 'Automatic') + ' · by seed'))
  }
  if (info.layout?.name) list.append(create('dt', 'Layout'), create('dd', info.layout.name))
  if (!list.childElementCount)
    list.append(create('dt', 'No match'), create('dd', 'Try a subject or scene.'))
}
on('wordToggle', () => {
  const panel = $('wordPanel')
  panel.hidden = !panel.hidden
  $('wordToggle').setAttribute('aria-expanded', String(!panel.hidden))
  showWords(draft().info, prompt.value !== current.original || language.value !== current.locale)
})
function summary(info) {
  const parts = []
  if (info.locale && languages.has(info.locale))
    parts.push((samples[info.locale]?.[0] || info.locale) + ' · ' + languages.get(info.locale))
  for (const token of Object.values(info.slots)) {
    if (token.kind === 'seed') continue
    if (token.copy && (!token.fallback || token.slot !== 'o')) continue
    if (token.implicit) {
      parts.push(display(token.name) + ' by default')
      continue
    }
    const result = token.resolved || token.name
    if (token.fallback) {
      parts.push('Approximate “' + token.phrase + '” → ' + result)
      continue
    }
    if (info.locale && token.lang && !token.resolved) continue
    if (token.phrase !== result && token.phrase !== 'icon of ' + result) {
      parts.push('“' + token.phrase + '” → ' + result)
    }
  }
  if (info.suppressed.length) parts.push('Skipped loose matches for “' + info.suppressed.join('”, “') + '”')
  if (info.unused.length) parts.push('Put “' + info.unused.join('”, “') + '” between two subjects')
  if (info.extra.length) parts.push('Already filled, skipped “' + info.extra.join('”, “') + '”')
  if (info.unknown.length) parts.push('Unrecognized, skipped “' + info.unknown.join('”, “') + '”')
  if (info.negated) parts.unshift('Negation is ignored. A named subject can still appear.')
  if (info.layout?.name)
    parts.unshift(display(info.layout.name) + (info.layout.fallback ? ' (fallback)' : ''))
  if (info.slots.o2?.copy) {
    const n = info.slots.o3?.copy && info.slots.o?.copy ? 'Three' : 'Two'
    parts.unshift(n + ' copies of ' + info.slots.o2.name)
  }
  if (parts.length) return parts.join(' · ')
  if (info.slots.c && !info.slots.o && dual) return 'Color applies to a subject. Choose one below.'
  if (info.slots.o3) return 'Read three subjects and their actions in order.'
  if (relations && info.slots.r) return 'The action sets the positions of both subjects.'
  if (relations && !info.slots.o2) return 'Add a second subject to choose an action.'
  return duet
    ? 'The first two subjects appear side by side.'
    : dual
      ? 'Choose one subject, one scene or both.'
      : 'The first color or lighting word sets the palette.'
}
function swatches(chips) {
  const bar = create('span', '', 'colorbar')
  bar.setAttribute('aria-hidden', 'true')
  for (const value of chips.split(' ')) {
    const color = create('i')
    color.style.background = '#' + value
    bar.append(color)
  }
  return bar
}
function configure(info) {
  const root = $('choices')
  root.replaceChildren()
  const { o, o2, o3, s, c, c2, c3, l } = info.slots
  root.classList.toggle('three', !!o3)
  root.classList.toggle('offer', !!trio && !!o2 && !o3)
  const subject = o ? o.i + 1 : 0,
    scene = s ? s.i + 1 : 0
  const fallback = {
    o: 'Add subject',
    o2: 'Add subject',
    r: 'Side by side',
    r2: 'Side by side',
    s: 'Paper',
    c: 'Original',
    c2: 'Original',
    c3: 'Original',
    l: 'Automatic',
    f: 'By seed',
  }
  const shades = {}
  if (dual) {
    shades.c = knobs.ramps[c ? vocabulary.objects.length + c.i + 1 : subject]
    if (duet && o2)
      shades.c2 = knobs.ramps[c2 ? vocabulary.objects.length + c2.i + 1 : (o2.resolvedIndex ?? o2.i) + 1]
    if (trio && o3)
      shades.c3 = knobs.ramps[c3 ? vocabulary.objects.length + c3.i + 1 : (o3.resolvedIndex ?? o3.i) + 1]
    shades.l = knobs.banks[l ? vocabulary.scenes.length + l.i + 1 : scene]
  } else {
    fallback.c = display(Object.keys(knobs.palettes)[knobs.defaults[scene]])
    shades.c = knobs.palettes[c?.name || fallback.c.toLowerCase()]
  }
  const layout = trio && o3 ? ['o', 'o2', 'o3', 'r', 'r2', 'c', 'c2', 'c3', 's', 'l'] : fields
  for (const k of cameras ? [...layout, 'f'] : layout) {
    const entry = info.slots[k]
    const label = entry ? display(entry.resolved || entry.name) : fallback[k]
    const b = create('button')
    b.type = 'button'
    b.dataset.slot = k
    b.disabled = ((k === 'c2' || k === 'r') && !o2) || (k === 'o2' && !o)
    b.setAttribute('aria-label', names[k] + ', ' + label + '. Click to change.')
    b.title = entry?.implicit
      ? 'Default scene for this prompt'
      : entry?.resolved
        ? '“' + entry.phrase + '” uses ' + entry.resolved
        : label
    if (k === 'f')
      b.title = entry
        ? 'Framing · ' + label
        : 'The seed sets framing. Choose Fixed shot to lock the camera.'
    const caption = create('span')
    caption.append(create('small', o3 && k === 'r' ? 'Action 1' : names[k]), create('b', label))
    if (shades[k]) {
      b.className = 'swatch'
      caption.append(swatches(shades[k]))
    }
    b.append(caption)
    b.insertAdjacentHTML('beforeend', svg.down)
    b.onclick = () => browse(k)
    root.append(b)
    if (k === 'r' && trio && o2 && !o3) {
      const add = create('button', '+ Third', 'addThird')
      add.type = 'button'
      add.title = 'Add a third subject'
      add.setAttribute('aria-label', add.title)
      add.onclick = () => browse('o3')
      root.append(add)
    }
  }
  if (!dual) {
    const b = create('button', 'Lighting options')
    b.type = 'button'
    b.onclick = () => browse('l')
    b.insertAdjacentHTML('beforeend', svg.down)
    root.append(b)
  }
}
function parsePrompt(words, noise, provided, exact = false, selected = language.value) {
  if (!words.trim()) return { error: 'Type a subject or scene to get started.' }
  if (words.length > 180 || /[\r\n|]/.test(words)) return { error: 'Use one short line of text.' }
  if (noise.length !== noiseLength || [...noise].some((x) => !alphabet.includes(x))) {
    return { error: 'Use exactly ' + fmt(noiseLength) + ' noise symbols from the alphabet above.' }
  }
  const { body: clean, locale } = splitLocale(words.trim().replace(/\s+/g, ' '), exact ? '' : selected)
  if (exact && !(tags.length ? nativeLatin : allowed).test(words))
    return { error: 'Use Latin letters, digits, spaces and simple punctuation.' }
  const {
    text: normalized,
    edits,
    ignored,
  } = exact ? { text: clean, edits: [], ignored: [] } : normalize(clean, locale)
  const changes = []
  if (edits.length)
    changes.push(
      'Input adjusted · ' +
        edits.slice(0, 3).join(', ') +
        (edits.length > 3 ? ' and ' + (edits.length - 3) + ' more changes' : ''),
    )
  if (ignored.length)
    changes.push(
      'Unsupported, skipped “' + ignored.slice(0, 8).join('') + (ignored.length > 8 ? '…' : '') + '”',
    )
  const parsed = dictionary.scan(normalized, locale)
  const digits = parsed.groups.filter((g) => g.kind === 'seed').map((g) => g.phrase)
  // Earlier parsers could take two digits from an unknown word as half
  // a seed. The multilingual release requires a whole four-digit token.
  const ambiguous =
    !cfg.multilingual && parsed.skipped.some((word) => word.length > 2 && /^\d\d|\d\d$/.test(word))
  if (digits.length > 1 || ambiguous) return { error: 'Use one four-digit seed, separated from the words.' }
  const text = withoutSeed(normalized)
  const value = digits[0] || provided || '5218'
  if (!/^\d{1,4}$/.test(value)) return { error: 'Choose a seed from 0000 to 9999.', badSeed: true }
  const state = dictionary.scan(text, locale)
  const key = seedCode(value)
  if (text.length > 160) return { error: 'That expands to over 160 characters. Use a shorter prompt.' }
  if (!state.slots.o && !state.slots.s) {
    const msg = state.unknown.length
      ? 'No subject or scene matched “' + state.unknown.slice(0, 4).join('”, “') + '”.'
      : 'No subject or scene matched.'
    return {
      error: [...changes, msg + ' The previous picture is still shown.'].join(' · '),
      text,
      key,
      noise,
      state,
    }
  }
  const whole = exact ? words : prefix(locale) + text + ' ' + key
  return {
    text,
    locale,
    original: exact ? text : withoutSeed(clean),
    noise,
    key,
    whole,
    line: whole + '|' + noise,
    state,
    changes,
    ignored,
  }
}
function explain(rec) {
  showWords(rec.state)
  const warning =
    rec.state.unknown.length || rec.ignored.length || rec.state.unused.length || rec.state.negated
  readout([...rec.changes, summary(rec.state)].join(' · '), !!warning, rec)
}
function update(rec, animate = true) {
  if (rec.error) {
    if (rec.state) showWords(rec.state, true)
    readout(rec.error, true, rec)
    ;(rec.badSeed ? seed : prompt).setAttribute('aria-invalid', 'true')
    return false
  }
  pause()
  reveal(false)
  current = rec
  prompt.removeAttribute('aria-invalid')
  seed.removeAttribute('aria-invalid')
  prompt.value = rec.original
  seed.value = rec.key
  language.value = rec.locale
  prompt.lang = rec.locale || 'en'
  explain(rec)
  configure(rec.state)
  art.textContent = rec.line
  art.setAttribute('aria-label', rec.whole)
  $('rawHint').textContent = rec.line
  if (!animate) frame(steps)
  else if (mode === 'realtime') run()
  else frame(index)
  return true
}
function generate(value = prompt.value, key = seed.value, noise = current.noise, locale = language.value) {
  return update(parsePrompt(value.trim(), noise, key.trim(), false, locale))
}
function visible() {
  const rect = $('workspace').getBoundingClientRect()
  if (rect.top < -72 || rect.top > innerHeight * 0.52)
    $('workspace').scrollIntoView({ behavior: motion.matches ? 'instant' : 'smooth', block: 'start' })
}
function submit(value = prompt.value, key = seed.value, noise = current.noise, locale = language.value) {
  if (generate(value, key, noise, locale)) {
    if (matchMedia('(pointer:coarse)').matches && [prompt, seed].includes(document.activeElement))
      document.activeElement.blur()
    visible()
  }
}
$('studio').onsubmit = (e) => {
  e.preventDefault()
  submit()
}
prompt.onkeydown = (e) => {
  if (e.key === 'Enter' && !e.isComposing) {
    e.preventDefault()
    submit()
  }
  if (e.key === 'Escape') {
    prompt.value = current.original
    language.value = current.locale
    prompt.lang = current.locale || 'en'
    prompt.removeAttribute('aria-invalid')
    configure(current.state)
    explain(current)
    shareSettings()
  }
}
prompt.onbeforeinput = (e) => {
  if (!e.isComposing && ['insertLineBreak', 'insertParagraph'].includes(e.inputType)) {
    e.preventDefault()
    submit()
  }
}
seed.onkeydown = (e) => {
  if (e.key === 'Enter') {
    e.preventDefault()
    submit()
  }
  if (e.key === 'Escape') {
    seed.value = current.key
    seed.removeAttribute('aria-invalid')
    explain(current)
    shareSettings()
  }
}
for (const el of [prompt, seed]) {
  el.oninput = () => {
    shareSettings()
    el.removeAttribute('aria-invalid')
    if (el === seed && !$('wordPanel').hidden) showWords(draft().info, true)
    if (el === prompt) {
      const state = draft().info
      showWords(state, true)
      configure(state)
      readout(
        state.slots.o || state.slots.s
          ? 'Press Generate to apply your changes.'
          : 'Try a subject, a scene or both.',
      )
    }
  }
}
language.onchange = () => {
  const locale = language.value
  prompt.lang = locale || 'en'
  const sample = samples[locale]?.[1]
  prompt.placeholder = sample || 'Try a rocket on the moon'
  prompt.oninput()
  if (!sample) return
  readout('Adds “' + languages.get(locale) + '” before the prompt. ')
  const example = create('button', 'Try “' + sample + '”', 'suggestion')
  example.type = 'button'
  example.lang = locale
  example.onclick = () => submit(sample, seed.value, current.noise, locale)
  $('readout').append(example)
}
on('roll', () => submit(prompt.value, seedCode((Number(current.key) + 1 + random(9999)) % 10000)))
on('renew', () => {
  const bytes = crypto.getRandomValues(new Uint8Array(noiseLength))
  const noise = Array.from(bytes, (n) => alphabet[n % alphabet.length]).join('')
  submit(prompt.value, seed.value, noise)
})
const options = [
  ...(trio
    ? [
        'a blue toad wearing a gold crown driving a red car',
        'a robot wearing sunglasses playing a guitar on a stage',
        'a golden dog wearing sunglasses driving a truck',
        'a cat wearing sunglasses riding a bicycle',
        'a robot wearing a cowboy hat riding a horse',
        'three pink bunnies on a beach',
        'a cat wearing a pirate hat sailing a ship',
      ]
    : []),
  ...(relations
    ? [
        'a blue toad driving a car',
        'a fox driving a red car at sunset',
        'a cat riding a horse',
        'a robot holding a sword',
        'a panda under a tree',
        'a shark above a submarine in the ocean',
      ]
    : []),
  ...(duet
    ? [
        'two cats',
        'a blue car and a red car on a road',
        'a fox and a robot in the forest',
        'an astronaut and a rocket on the moon',
        'a dog and a cat on the beach',
      ]
    : []),
  'a red car',
  'an orange fox in the forest',
  'a purple owl',
  'a dolphin in the ocean',
  'a castle at sunset',
  'moonlit mountains',
  'a pink robot',
  'an astronaut in space',
  'a panda in the garden',
  'a rocket on the moon',
  'a volcano',
  'a yellow submarine',
  'an elephant in a forest',
  'a golden retriever',
  'a blue whale',
  'a frog in the jungle',
  'a blue butterfly',
  'a skull',
  'a green dragon',
  'a pink bunny',
  'an apple',
  'a ghost at night',
  'a rose',
  'a star in space',
  'a snowman',
  'a sunflower',
  'a pirate ship',
  'a penguin in snow',
  'a sword',
  'a guitar',
  'a duck on a lake',
  'a coffee',
  'a mushroom',
  'a rabbit',
  'a motorcycle',
  'a tiger',
  'a panda',
  'a strawberry',
  'a cat',
  'a whale under the sea',
].filter((text) => {
  const state = dictionary.scan(text)
  return (state.slots.o || state.slots.s) && !state.extra.length && !state.unknown.length
})
on('surprise', () => {
  const picks = options.filter((text) => text !== current.text)
  submit(picks[random(picks.length)], seedCode(random(10000)), current.noise, '')
})

function openDialog(id) {
  pause()
  $(id).showModal()
}
for (const b of document.querySelectorAll('[data-close]')) b.onclick = () => b.closest('dialog').close()
for (const el of document.querySelectorAll('dialog')) {
  el.onclick = (e) => {
    if (e.target !== el) return
    const r = el.getBoundingClientRect()
    if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) el.close()
  }
}
function choose(entry, k = entry.kind) {
  if (entry && duet && k[0] === dictionarySlot[0] && numbered(dictionarySlot)) k = dictionarySlot
  const selected = entry?.code || ''
  const { prepared, locale, info } = draft()
  const typedSeed = info.slots.seed?.phrase || seed.value
  const stripped = withoutSeed(prepared)
  if (k === 'r' && !info.slots.o2) {
    $('dictNote').textContent = 'Add a second subject before choosing an action.'
    return
  }
  const input = dictionary.change(stripped, k, selected, entry?.phrase, locale)
  const result = dictionary.scan(input, locale)
  if (locale && selected && result.slots[k]?.code !== selected) {
    $('dictNote').textContent = 'That word has a different meaning here. Try another term or choose Auto.'
    return
  }
  if (!result.slots.o && !result.slots.s && entry) {
    prompt.value = input
    language.value = locale
    prompt.removeAttribute('aria-invalid')
    $('dictionary').close()
    configure(result)
    showWords(result, true)
    shareSettings()
    readout('Add a subject or scene, then generate.')
    prompt.focus()
    return
  }
  if (!result.slots.o && !result.slots.s) {
    $('dictNote').textContent = 'Choose another subject or scene before removing the last one.'
    return
  }
  $('dictionary').close()
  submit(input, typedSeed, current.noise, locale)
}
function list() {
  const root = $('results')
  root.replaceChildren()
  const { locale, info } = draft(),
    selected = info.slots
  const typed = $('query').value
  const query = prepare(typed).text
  const choices = typed.trim() && !query ? [] : dictionary.search(query, category, 160, locale)
  const key = !dual && category === 'l' ? 'c' : numbered(dictionarySlot) ? dictionarySlot : category
  const existing = selected[key]
  if (existing && !existing.implicit && !$('query').value && category) {
    const button = create(
      'button',
      key === 'f' ? 'Automatic framing by seed' : 'Remove “' + existing.phrase + '”',
      'dictRow',
    )
    button.onclick = () => choose(null, key)
    button.append(create('small', 'Reset'))
    root.append(button)
  }
  const total = dictionary.rows.filter((e) => !category || e.kind === category).length
  for (const e of choices) {
    const b = create('button', '', 'dictRow')
    const active = selected[numbered(dictionarySlot) ? dictionarySlot : e.slot]?.code === e.code
    b.classList.toggle('selected', active)
    b.append(create('i', display(e.phrase)))
    if (e.name !== e.phrase) b.append(create('span', '→ ' + e.name))
    if (dual && e.kind === 'c') b.append(swatches(knobs.ramps[vocabulary.objects.length + 1 + e.i]))
    if (dual && e.kind === 'l') b.append(swatches(knobs.banks[vocabulary.scenes.length + 1 + e.i]))
    if (!dual && ['c', 'l'].includes(e.kind)) b.append(swatches(knobs.palettes[e.name]))
    b.append(
      create(
        'small',
        active
          ? 'Selected'
          : duet && e.kind === category
            ? names[key]
            : e.kind === 'o'
              ? 'Subject'
              : e.kind === 'c'
                ? 'Color'
                : names[e.kind],
      ),
    )
    b.onclick = () => choose(e)
    root.append(b)
  }
  if (!choices.length) root.append(create('p', 'No match. Try a broader term like “cat” or “boat”.'))
  else if (choices.length < total && !$('query').value) {
    const more = create(
      'button',
      'Show every ' + (category ? names[category].toLowerCase() : 'entry') + ' (' + fmt(total) + ')',
      'dictRow',
    )
    more.onclick = () => listAll()
    root.append(more)
  }
  root.scrollTop = 0
  for (const btn of $('categories').children) pressed(btn, btn.dataset.kind === category)
  $('dictNote').textContent =
    category === 'f'
      ? 'By default, the seed controls framing. Choose Fixed shot to hold the camera still.'
      : category === 'r'
        ? 'Actions set the positions of your subjects. The underlying shapes stay the same.'
        : trio
          ? 'Choose a subject or color on the main panel to edit a specific position.'
          : duet
            ? 'Choose Subject 2 or Color 2 on the main panel to edit a second subject.'
            : 'Selecting a word rebuilds the prompt with the matched terms.'
}
function listAll() {
  const root = $('results')
  root.replaceChildren()
  for (const e of dictionary.rows) {
    if (category && e.kind !== category) continue
    const b = create('button', display(e.phrase), 'dictRow')
    b.append(create('small', names[e.kind]))
    b.onclick = () => choose(e)
    root.append(b)
  }
  root.scrollTop = 0
}
for (const [k, label] of Object.entries({
  '': 'All',
  o: 'Subjects',
  ...(relations ? { r: 'Actions' } : {}),
  s: 'Scenes',
  c: 'Colors',
  l: 'Light',
  ...(cameras ? { f: 'Framing' } : {}),
})) {
  const b = create('button', label)
  b.dataset.kind = k
  b.onclick = () => {
    if (category !== k) dictionarySlot = k
    category = k
    list()
    $('query').focus()
  }
  $('categories').append(b)
}
$('query').oninput = list
$('query').onkeydown = (e) => {
  const first = $('results').querySelector('button')
  if (e.key === 'Enter' && $('query').value && first) {
    e.preventDefault()
    first.click()
  }
  if (e.key === 'ArrowDown' && first) {
    e.preventDefault()
    first.focus()
  }
}
$('results').onkeydown = (e) => {
  if (e.key !== 'ArrowDown' && e.key !== 'ArrowUp') return
  e.preventDefault()
  const el =
    e.key === 'ArrowDown' ? e.target.nextElementSibling : e.target.previousElementSibling || $('query')
  el?.focus()
}
function browse(kind = '') {
  category = kind.slice(0, 1)
  dictionarySlot = kind
  $('query').value = ''
  $('dictAbout').textContent =
    kind === 'f'
      ? 'Choose a camera instruction. The editor adds it to your prompt.'
      : (numbered(dictionarySlot) ? 'Editing ' + names[dictionarySlot].toLowerCase() + ' · ' : '') +
        fmt(vocabulary.objects.length) +
        ' subjects and ' +
        fmt(vocabulary.scenes.length) +
        ' scenes. The arrow shows how a phrase maps to a label.'
  list()
  openDialog('dictionary')
  $('query').focus()
}
on('browse', () => browse())
function sourceValue() {
  const raw = $('source').value
  const [words, noise = '', ...extra] = raw.split('|')
  $('length').textContent = fmt(noise.length) + ' / ' + fmt(noiseLength) + ' noise characters'
  const rec =
    extra.length || !raw.includes('|')
      ? { error: 'Use exactly one vertical bar.' }
      : parsePrompt(words, noise, '5218', true)
  $('invalid').hidden = !rec.error
  $('invalid').textContent = rec.error || ''
  $('source').setAttribute('aria-invalid', String(!!rec.error))
  $('apply').disabled = !!rec.error
  return rec
}
function restoreLine() {
  $('source').value = current.line
  $('source').scrollTop = 0
  sourceValue()
}
function editLine() {
  restoreLine()
  openDialog('editor')
  $('source').focus()
  $('source').setSelectionRange(0, 0)
  $('source').scrollTop = 0
}
on('literal', editLine)
on('editLine', editLine)
on('restore', restoreLine)
$('source').oninput = sourceValue
on('apply', () => {
  const rec = sourceValue()
  if (!rec.error) {
    $('editor').close()
    update(rec)
    visible()
  }
})
function save(bytes, name, type = 'application/octet-stream') {
  const url = URL.createObjectURL(new Blob([bytes], { type }))
  const a = document.createElement('a')
  a.href = url
  a.download = name
  document.body.append(a)
  a.click()
  a.remove()
  setTimeout(() => URL.revokeObjectURL(url), 60000)
}
on('textFile', () => save($('source').value, cfg.slug + '.txt', 'text/plain;charset=utf-8'))
on('copy', async () => {
  try {
    await navigator.clipboard.writeText(current.line)
    toast('Copied the full prompt, seed and noise.')
  } catch {
    editLine()
    $('source').select()
    if (document.execCommand('copy')) {
      $('editor').close()
      toast('Copied the full line.')
    } else $('length').textContent = 'Copy the selected text.'
  }
})
document.addEventListener('keydown', (e) => {
  if (e.defaultPrevented || e.isComposing || document.querySelector('dialog[open]')) return
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
    e.preventDefault()
    browse()
    return
  }
  if (
    e.altKey ||
    e.ctrlKey ||
    e.metaKey ||
    e.target.matches('input,textarea,select,option,[contenteditable]')
  )
    return
  const key = e.key.toLowerCase()
  if (key === 'home') step(0)
  else if (key === 'end') step(steps)
  else if (key === 'arrowleft') step(index - 1)
  else if (key === 'arrowright') step(index + 1)
  else if (key === ' ' && !e.target.closest('button,a,summary')) toggle()
  else if (key === 'f') fullscreen()
  else if (key === 't') $('viewText').click()
  else if (e.shiftKey && /^Digit\d$/.test(e.code) && 10 + Number(e.code.slice(5)) <= steps)
    step(10 + Number(e.code.slice(5)))
  else if (/^\d$/.test(key) && Number(key) <= steps) step(+key)
  else return
  e.preventDefault()
})
let activeExamples
function examples(words) {
  activeExamples?.disconnect()
  const root = $('examples')
  root.replaceChildren()
  const pending = []
  function show(b) {
    if (!b.isConnected || b.firstChild.childElementCount) return
    const pre = create('pre', b.dataset.words + ' ' + cfg.seed + '|' + cfg.noise)
    pre.translate = false
    pre.spellcheck = false
    pre.setAttribute('aria-hidden', 'true')
    pre.dir = 'ltr'
    b.firstChild.append(pre)
  }
  let scheduled = false
  function pump() {
    if (scheduled || !pending.length) return
    scheduled = true
    requestAnimationFrame(() =>
      setTimeout(() => {
        scheduled = false
        if (observer !== activeExamples) return
        if (playing || document.hidden) {
          setTimeout(pump, 400)
          return
        }
        const b = pending.shift()
        if (b) show(b)
        pump()
      }, 80),
    )
  }
  const observer = new IntersectionObserver(
    (entries) => {
      for (const entry of entries) {
        if (entry.isIntersecting) {
          pending.push(entry.target)
          observer.unobserve(entry.target)
        }
      }
      pump()
    },
    { threshold: 0.05 },
  )
  activeExamples = observer
  for (const phrase of words) {
    const b = create('button', '', 'card')
    b.dataset.words = phrase
    const img = create('span', '', 'preview')
    const caption = create('span', '', 'cardCaption')
    caption.append(create('span', display(phrase)))
    caption.insertAdjacentHTML('beforeend', svg.arrow)
    b.append(img, caption)
    b.onclick = () => submit(phrase, cfg.seed, cfg.noise, '')
    root.append(b)
    observer.observe(b)
  }
}
on('shuffle', () => {
  const pool = [...options]
  const selected = []
  while (selected.length < 4 && pool.length) selected.push(pool.splice(random(pool.length), 1)[0])
  examples(selected)
})

// Only downloads and the inspector need the original sfnt. A hosted WOFF2
// renders independently. Join gzip parts in order before inflating once.
function fontURL() {
  const css = $('typeface').textContent
  return css.slice(css.indexOf('url("') + 5, css.indexOf('") format'))
}
async function bytesAt(url) {
  const response = await fetch(url, { credentials: 'omit' })
  if (!response.ok) throw Error('Missing font data')
  return response.arrayBuffer()
}
async function loadTTF() {
  let bytes
  if (cfg.local) {
    const url = fontURL(),
      encoded = url.slice(url.indexOf(',') + 1)
    if (Uint8Array.fromBase64) bytes = Uint8Array.fromBase64(encoded)
    else {
      const buffer = atob(encoded)
      bytes = new Uint8Array(buffer.length)
      for (let i = 0; i < buffer.length; i++) bytes[i] = buffer.charCodeAt(i)
    }
  } else if (cfg.compressed) {
    const files = Array.from(
      { length: cfg.shards },
      (_, i) => cfg.slug + '.ttf.gz' + (cfg.shards === 1 ? '' : '.' + (i + 1)),
    )
    const parts = await Promise.all(files.map(bytesAt))
    if (parts.length === 1 && new DataView(parts[0]).getUint32(0) === 0x10000)
      bytes = new Uint8Array(parts[0])
    else {
      const stream = new Blob(parts).stream().pipeThrough(new DecompressionStream('gzip'))
      bytes = new Uint8Array(await new Response(stream).arrayBuffer())
    }
  } else bytes = new Uint8Array(await bytesAt(cfg.slug + '.ttf'))
  if (bytes.length !== cfg.bytes || new DataView(bytes.buffer).getUint32(0) !== 0x10000)
    throw Error('Unexpected font file')
  return bytes
}
let promise = null
function ttf() {
  if (!promise)
    promise = loadTTF().catch((e) => {
      promise = null
      throw e
    })
  return promise
}
function dataURL(bytes) {
  return new Promise((resolve, reject) => {
    const r = new FileReader()
    r.onload = () => resolve(r.result)
    r.onerror = () => reject(r.error)
    r.readAsDataURL(new Blob([bytes], { type: 'font/ttf' }))
  })
}
async function busy(el, task) {
  const saved = el.innerHTML
  el.disabled = true
  el.textContent = 'Preparing…'
  try {
    await task()
  } catch {
    toast('Could not load the model file. Try the standalone player.')
  } finally {
    el.disabled = false
    el.innerHTML = saved
  }
}
on('download', () => busy($('download'), async () => save(await ttf(), cfg.slug + '.ttf', 'font/ttf')))
on('export', () =>
  busy($('export'), async () => {
    const { whole, noise, key } = current,
      at = index,
      m = mode
    const url = cfg.local ? fontURL() : await dataURL(await ttf())
    save(proof(cfg, url, whole, noise, m, at), cfg.slug + '-' + key + '.html', 'text/html;charset=utf-8')
    toast('Saved an editable player with the font and your exact input.')
  }),
)
function stat(name, value) {
  const column = create('span')
  column.append(create('small', name), create('b', value))
  $('stats').append(column)
}
function sfnt(bytes) {
  const d = new DataView(bytes.buffer)
  const tables = new Map()
  const decode = (b) => new TextDecoder().decode(b)
  for (let i = 0; i < d.getUint16(4); i++) {
    const at = 12 + i * 16,
      offset = d.getUint32(at + 8),
      length = d.getUint32(at + 12)
    tables.set(decode(bytes.subarray(at, at + 4)), bytes.subarray(offset, offset + length))
  }
  const read = (tag, index) => d.getUint16(tables.get(tag).byteOffset + index)
  const glyphs = read('maxp', 4),
    lookups = read('GSUB', read('GSUB', 8))
  const wide = read('head', 50)
  const offset = (k) =>
    wide ? d.getUint32(tables.get('loca').byteOffset + 4 * k) : 2 * read('loca', 2 * k)
  const contours = new Set()
  for (let k = 0; k < glyphs; k++) {
    const start = offset(k),
      end = offset(k + 1)
    if (start !== end) contours.add(tables.get('glyf').slice(start, end).join('.'))
  }
  return {
    tables,
    glyphs,
    lookups,
    shapes: contours.size,
    info: tables.has('DIFS') ? JSON.parse(decode(tables.get('DIFS'))) : null,
  }
}
function checkpoint(bytes) {
  const rows = $('distRows'),
    select = $('arrayPick'),
    numbers = $('arrayData')
  const max = Math.max(...cfg.codebook)
  $('codes').hidden = !cfg.codebook.length
  for (const [i, count] of cfg.codebook.entries()) {
    const line = create('div')
    const scale = create('span'),
      bar = create('i')
    bar.style.width = (100 * count) / max + '%'
    scale.append(bar)
    line.append(create('small', 'Step ' + (i + 1)), scale, create('b', fmt(count)))
    rows.append(line)
  }
  let archive,
    request = 0
  async function show() {
    const call = ++request
    const item = archive.entries[+select.value]
    numbers.replaceChildren()
    $('arrayMeta').textContent = 'Reading the array header…'
    try {
      const { shape, type, values } = await archive.read(item)
      if (call !== request) return
      $('arrayMeta').textContent =
        shape.map(fmt).join(' × ') + ' · ' + type + ' · ' + size(item.compressed) + ' packed'
      for (const n of values) {
        const cell = create('span', Number.isInteger(n) ? String(n) : String(Number(n.toPrecision(5))))
        cell.title = String(n)
        numbers.append(cell)
      }
    } catch {
      if (call === request)
        $('arrayMeta').textContent = 'Download the weights to inspect this array offline.'
    }
  }
  let loaded = false
  on('arrayToggle', () => {
    const panel = $('arrayPanel')
    panel.hidden = !panel.hidden
    $('arrayToggle').setAttribute('aria-expanded', String(!panel.hidden))
    if (panel.hidden || loaded) return
    loaded = true
    try {
      archive = inspectCheckpoint(bytes)
      if (!archive.entries.length) throw Error('No arrays')
      for (const [i, entry] of archive.entries.entries()) {
        const option = create('option', entry.name)
        option.value = i
        select.append(option)
        if (entry.name === 'cond.weight') select.value = i
      }
      select.onchange = show
      show()
    } catch {
      select.hidden = true
      $('arrayMeta').textContent = 'Download the weights to inspect this checkpoint offline.'
    }
  })
}
let inspected = false
async function inspect() {
  if (inspected || !$('inspect').open) return
  inspected = true
  const status = $('verification')
  status.textContent = 'Reading the TrueType file…'
  try {
    const bytes = await ttf()
    const { tables, glyphs, lookups, shapes, info } = sfnt(bytes)
    const canCheck = crypto.subtle && info && tables.has('DIFW')
    if (canCheck)
      for (const [tag, expected] of [
        ['DIFW', info.weightsSha256],
        ['GSUB', info.samplerSha256],
      ]) {
        const digest = new Uint8Array(await crypto.subtle.digest('SHA-256', tables.get(tag)))
        if (Array.from(digest, (v) => v.toString(16).padStart(2, '0')).join('') !== expected)
          throw Error('Mismatch')
      }
    stat('Font tables', tables.size)
    stat('GSUB lookups', fmt(lookups))
    stat('Glyph records', fmt(glyphs))
    stat(shapes === 1 ? 'Distinct outline' : 'Distinct outlines', fmt(shapes))
    const program = tables.get('GSUB').length,
      weights = tables.get('DIFW')?.length || 0
    const paint = ['COLR', 'CPAL', 'glyf'].reduce((n, tag) => n + tables.get(tag).length, 0)
    for (const [name, n, col] of [
      ['GSUB', program, '#fe582d'],
      ['Weights', weights, '#037861'],
      ['Outlines & colors', paint, '#4c50a4'],
      ['Other tables', bytes.length - program - weights - paint, '#ada898'],
    ]) {
      const part = create('span')
      part.style.width = (100 * n) / bytes.length + '%'
      part.style.background = col
      $('bar').append(part)
      const label = create('span', name + ' ' + size(n))
      label.style.setProperty('--key', col)
      $('legend').append(label)
    }
    status.textContent = canCheck
      ? 'The GSUB program and checkpoint match the SHA-256 checksums in the embedded manifest.'
      : 'Font directory read successfully.'
    if (info && tables.has('DIFW')) {
      checkpoint(tables.get('DIFW'))
      $('modelFiles').hidden = false
      on('weights', () => save(tables.get('DIFW'), cfg.slug + '-weights.npz'))
      on('manifest', () =>
        save(JSON.stringify(info, null, 2) + '\n', cfg.slug + '-manifest.json', 'application/json'),
      )
    }
  } catch {
    inspected = false
    status.textContent = 'Could not verify this font. Download the .ttf and inspect its tables offline.'
  }
}
$('inspect').addEventListener('toggle', inspect)
on('info', () => ($('inside').open = true))
if (['#inside', '#help', '#inspect'].includes(location.hash)) $(location.hash.slice(1)).open = true
const transfer = fromFragment()
if (transfer) {
  mode = transfer.playback
  update(transfer.rec, false)
  frame(transfer.position)
} else {
  update(parsePrompt(cfg.opening, cfg.noise, cfg.seed), false)
  if (transfer === false) toast('This model could not read the shared prompt. Showing a local example.')
}
$('studio').inert = true
document.fonts
  .load('96px Neuron', current.line)
  .then((faces) => {
    if (!faces.length) throw Error('Unavailable')
    ready = true
    $('loader').hidden = true
    $('studio').inert = false
    examples(cfg.samples)
    if (transfer) toast('Same prompt and seed. Fresh noise for this resolution.')
  })
  .catch(() => {
    const note = create('span', 'This browser could not load the font. Try desktop Chrome or Edge. ')
    const link = create('a', 'Open the script-free player.')
    link.href = document.querySelector('.nojs').href
    note.append(link)
    $('loader').replaceChildren(note)
  })
