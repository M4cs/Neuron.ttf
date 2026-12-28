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
const dictionary = lexicon(vocabulary, cfg.dual, cfg.duet, cfg.trio, cfg.quad)
const { prepare, suggest, actionHints, alphabet: allowed } = promptTools(vocabulary, dictionary)
const { alphabet, steps, dual, duet, trio, quad, relations, cameras } = cfg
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
// Each edition opens on the completed image. A fresh prompt produces one final
// frame by default. The user can explicitly ask for the full sequence.
const allFrames = Array.from({ length: steps + 1 }, (_, k) => k)
let pace = 'quick'
let mode = 'stepped',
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
  o4: 'Subject 4',
  r: 'Action',
  r2: 'Action 2',
  r3: 'Action 3',
  s: 'Scene',
  c: duet ? 'Color 1' : dual ? 'Color' : 'Palette',
  c2: 'Color 2',
  c3: 'Color 3',
  c4: 'Color 4',
  l: 'Lighting',
  f: 'Framing',
}
const alternatives = [...document.querySelectorAll('a[data-resolution],a#alternative')].map((link) => ({
  link,
  path: link.getAttribute('href'),
}))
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
document.body.classList.toggle('quad', quad)
document.body.classList.toggle('lenses', cameras)
if (cameras) {
  $('roll').title = 'Change seed and automatic framing'
  $('roll').setAttribute('aria-label', 'Random seed and automatic framing')
}
const numbered = (k) => /[234]$/.test(k)
const visibleName = (item) => item?.resolved || vocabulary.sceneLabels?.[item?.code] || item?.name
// Keep precise class names in the expanded reading. Inferred marks
// and props should read naturally in the compact editor.
const propLabels = new Map([
  ['dashing away', 'speed cloud'],
  ['zzz', 'sleep marks'],
  ['sweat droplets', 'droplets'],
  ['magnifying glass tilted left', 'magnifying glass'],
  ['action baking', 'layer cake'],
  ['action chemistry', 'chemistry set'],
  ['action high five', 'high five hands'],
  ['action welding', 'welding torch'],
  ['action pouring tea', 'tea set'],
  ['action kickflip', 'skateboard'],
])
function shortName(item) {
  const label = visibleName(item)
  if (item?.kind !== 'o') return label
  return (item.inferred && propLabels.get(label)) || label.replace(/^action /, '')
}
const naturalActions = new Set((vocabulary.intransitive || []).map((item) => item.role))
const hasProp = (entry) => entry?.kind === 'r' && naturalActions.has(vocabulary.relations[entry.i]?.name)
function toast(text) {
  clearTimeout(notice)
  $('toast').textContent = text
  $('toast').hidden = false
  notice = setTimeout(() => ($('toast').hidden = true), 3100)
}
function reveal(text) {
  if (text && timeline) singleFrame(index)
  if (text && magnified) magnify(false)
  $('zoom').disabled = text
  viewer.classList.toggle('literal', text)
  pressed($('viewText'), text)
  $('viewText').title = text ? 'Show the rendered image (T)' : 'Switch off the font (T)'
  $('viewText').setAttribute('aria-label', text ? 'Show font image' : 'Show source text')
}
// Fragments stay out of HTTP requests. Keep one edited text tape per
// compatible size and alphabet, including on file:// where storage can
// be unavailable. No default noise appears in a URL. These are plain
// text encodings only. Rendering remains entirely inside OpenType.
const portablePrompt = (text) => text.length <= 160 && !/[\x00-\x1f\x7f<>|]/.test(text)
const encodeTape = (text) => btoa(text).replaceAll('+', '-').replaceAll('/', '_').replace(/=+$/, '')
const tapeKey = (f) => 'noise' + f.w + 'x' + f.h + 'x' + (f.channels || 1) + '_' + encodeTape(f.alphabet)
const localTape = tapeKey(cfg)
const formats = new Map(cfg.tapeFormats.map((format) => [tapeKey(format), format]))
const capacity = [...formats].reduce(
  (total, [key, f]) => total + key.length + 2 + Math.ceil((f.w * f.h * f.channels * 4) / 3),
  1024,
)
const editedTapes = new Map()
let savedTape = '',
  previousFragment = ''
function shareSettings() {
  if (!current || !alternatives.length) return
  const pending = parsePrompt(prompt.value, current.noise, seed.value)
  const { text, key, original, locale } = pending.error ? current : pending
  const fragment = new URLSearchParams({
    input: text,
    seed: key,
    mode,
    step: String(index),
    total: String(steps),
    pace,
  })
  if (locale) fragment.set('lang', locale)
  if (original !== text && portablePrompt(original)) {
    fragment.set('typed', original)
    if (fragment.toString().length > 1024) fragment.delete('typed')
  }
  if (current.noise !== savedTape) {
    if (current.noise === cfg.noise) editedTapes.delete(localTape)
    else editedTapes.set(localTape, encodeTape(current.noise))
    savedTape = current.noise
  }
  for (const [tag, data] of editedTapes) fragment.set(tag, data)
  const suffix = '#' + fragment.toString()
  if (suffix === previousFragment) return
  previousFragment = suffix
  for (const { link, path } of alternatives) link.setAttribute('href', path + suffix)
}
function readTapes(params) {
  const valid = new Map()
  let noise = cfg.noise
  for (const [key, data] of [...params]) {
    if (!key.startsWith('noise')) continue
    const format = formats.get(key)
    if (!format || valid.has(key)) return false
    const n = format.w * format.h * format.channels
    if (data.length !== Math.ceil((4 * n) / 3) || !/^[A-Za-z0-9_-]+$/.test(data)) return false
    const decoded = atob(data.replaceAll('-', '+').replaceAll('_', '/'))
    if (
      decoded.length !== n ||
      [...decoded].some((letter) => !format.alphabet.includes(letter)) ||
      encodeTape(decoded) !== data
    )
      return false
    if (key === localTape) noise = decoded
    valid.set(key, data)
    params.delete(key)
  }
  return { valid, noise }
}
function fromFragment() {
  const hash = location.hash.slice(1)
  if (!hash.startsWith('input=')) return null
  if (hash.length > capacity) return false
  const params = new URLSearchParams(hash)
  const incoming = readTapes(params)
  if (!incoming || params.toString().length > 1024) return false
  const speed = params.get('pace') || 'quick'
  if (!['quick', 'full'].includes(speed)) return false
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
    !['8', '16', ...cfg.tapeFormats.map((f) => String(f.steps))].includes(count) ||
    +position > +count
  )
    return false
  const original = params.get('typed') || text
  if (!portablePrompt(original)) return false
  const rec = parsePrompt(original, incoming.noise, key, false, locale)
  const supplied = splitLocale(text, locale)
  if (rec.error || rec.key !== key || rec.text !== supplied.body || rec.locale !== supplied.locale)
    return false
  for (const [tag, data] of incoming.valid) editedTapes.set(tag, data)
  return {
    rec,
    playback,
    speed,
    position: Math.round((Number(position) * steps) / Number(count)),
    restored: incoming.valid.has(localTape),
  }
}
// In compatible model builds the special PLAY position just after the
// schedule lays out successive states as one tall piece of font ink.
// Keep the actual text run stationary. Seek a paused compositor animation
// on its parent so changing panels never asks the font for another shape.
const projection = $('projection')
const replaySteps = cfg.replay || []
const singlePass = $('singlePass')
const plainCost = $('cost').textContent
const plainExplanation = $('replayMethod').textContent
const engineCanProject =
  typeof projection.animate === 'function' &&
  /(?:Chrome|Chromium|Edg)\/\d+/.test(navigator.userAgent) &&
  !CSS.supports('-moz-appearance', 'none')
let timeline = null,
  projectionScale = 1,
  preparing = null
const available = (frames) => frames.every((k) => replaySteps.includes(k))
function replayNotes() {
  const use = singlePass.checked && available(pace === 'quick' ? cfg.quick : allFrames)
  $('cost').textContent = use
    ? 'One font pass prepares the replay. The first frame may take a moment.'
    : plainCost
  $('replayMethod').textContent = !singlePass.checked
    ? plainExplanation
    : 'At PLAY ' +
      (steps + 1) +
      ', the font prints ' +
      replaySteps.length +
      ' frames in a vertical strip. The player moves a window across the same line of text. ' +
      (available(allFrames) ? '' : 'Full playback uses an individual font pass for each step. ') +
      'Stepped mode always selects an individual PLAY value. Turn this option off to replay that way too.'
}
if (replaySteps.length && engineCanProject) {
  $('replayToggle').hidden = false
  singlePass.checked = true
}
function releaseStrip() {
  if (!timeline) return
  timeline.cancel()
  timeline = null
  projection.classList.remove('strip')
  delete projection.dataset.panel
  art.style.removeProperty('height')
}
function panel(k) {
  const offset = replaySteps.indexOf(k)
  if (offset < 0 || !singlePass.checked) return false
  try {
    const scale = magnified ? 2 : 1
    if (!timeline || projectionScale !== scale) {
      releaseStrip()
      projectionScale = scale
      const positions = replaySteps.map((_, i) => ({ transform: 'translateY(' + -i * 100 * scale + '%)' }))
      timeline = projection.animate(positions, { duration: (positions.length - 1) * 1000, fill: 'both' })
      timeline.pause()
      projection.classList.add('strip')
      art.style.height = positions.length + 'em'
      art.style.fontVariationSettings = '"PLAY" ' + (steps + 1)
    }
    timeline.currentTime = offset * 1000
    projection.dataset.panel = String(offset)
    return true
  } catch {
    releaseStrip()
    singlePass.checked = false
    $('replayToggle').hidden = true
    replayNotes()
    toast('This browser will render each step individually.')
    return false
  }
}
function singleFrame(k) {
  releaseStrip()
  art.style.fontVariationSettings = '"PLAY" ' + k
}
function setReplayMethod() {
  replayNotes()
  if (playing) run(preparing ?? index, art.classList.contains('waiting'))
  else if (timeline) frame(index)
  else transport()
}
singlePass.onchange = setReplayMethod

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
  $('finish').disabled = index === steps
}
function position(k) {
  $('count').textContent = k + ' / ' + steps
  $('seek').value = k
  $('seek').setAttribute('aria-valuetext', 'Step ' + k + ' of ' + steps)
  $('seekWrap').style.setProperty('--percent', (100 * k) / steps + '%')
}
let repaint = 0
function measurePaint() {
  const id = ++repaint
  const start = performance.now()
  $('stage').setAttribute('aria-busy', 'true')
  $('timing').textContent = 'Drawing…'
  requestAnimationFrame(() =>
    requestAnimationFrame(() => {
      if (id !== repaint) return
      const elapsed = (performance.now() - start) / 1000
      $('timing').textContent = timeline
        ? 'One pass'
        : elapsed < 0.1
          ? 'Ready'
          : '≈ ' + elapsed.toFixed(1) + ' s'
      $('stage').setAttribute('aria-busy', 'false')
      if (!playing)
        $('playStatus').textContent =
          (index === steps ? 'Final image' : 'Step ' + index + ' of ' + steps) + ' ready.'
    }),
  )
}
function frame(k, strip = false) {
  if (ready) measurePaint()
  index = Math.max(0, Math.min(steps, k))
  if (!strip || !panel(index)) singleFrame(index)
  if (timeline) $('timing').textContent = 'One pass'
  position(index)
  $('ticks').style.setProperty('--percent', (100 * index) / steps + '%')
  for (const [i, b] of [...$('ticks').children].entries()) {
    pressed(b, i === index)
    b.classList.toggle('done', i < index)
  }
  transport()
}
function clearPreparation(cancelled = false) {
  if (preparing === null) return
  preparing = null
  stage.classList.remove('preparing')
  art.classList.remove('waiting')
  if (cancelled) {
    stage.setAttribute('aria-busy', 'false')
    $('timing').textContent = 'Ready'
    position(index)
  }
}
function pause() {
  clearPreparation(true)
  if (playing)
    $('playStatus').textContent = index === steps ? 'Final step.' : 'Paused at step ' + index + '.'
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
function run(k = 0, edited = false) {
  if (!ready) return
  clearPreparation()
  const token = ++cycle
  mode = 'realtime'
  playing = true
  const frames = pace === 'quick' ? cfg.quick : allFrames
  const queue = [k, ...frames.filter((n) => n > k)]
  const strip = singlePass.checked && available(queue)
  $('playStatus').textContent =
    pace === 'quick' ? 'Playing a short preview.' : 'Playing all remaining steps.'
  reveal(false)
  const advance = () => {
    if (token !== cycle) return
    const start = performance.now()
    frame(queue.shift(), strip)
    if (!queue.length) {
      pause()
      return
    }
    // Schedule the next pass only after a paint. A slow shaper must be
    // able to finish every step without building a backlog of callbacks.
    requestAnimationFrame(() =>
      requestAnimationFrame(() => {
        if (token !== cycle) return
        // Never schedule catch-up frames. One slow raster can finish
        // before the next panel is exposed, even on a low-memory device.
        // Shaping counts toward the minimum hold. Applying the same
        // cadence to single-frame playback avoids an extra delay on
        // engines where clipping a large strip is expensive.
        const interval = pace === 'quick' ? 285 : 140
        setTimeout(advance, Math.max(28, interval - (performance.now() - start)))
      }),
    )
  }
  if (strip && (!timeline || edited)) {
    // Give the user immediate feedback and one opportunity to cancel
    // before a large, synchronous OpenType shape starts. An edited line
    // stays out of layout until its first requested PLAY is in place.
    ++repaint
    preparing = k
    if (edited) art.classList.add('waiting')
    stage.classList.add('preparing')
    stage.setAttribute('aria-busy', 'true')
    $('timing').textContent = 'Preparing…'
    $('playStatus').textContent = 'Preparing a single pass through the font.'
    transport()
    position(k)
    requestAnimationFrame(() =>
      requestAnimationFrame(() => {
        if (token !== cycle) return
        clearPreparation()
        advance()
      }),
    )
  } else advance()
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
// Pan a single live text run. No second shaping surface, sample buffer,
// captured frames or raster processing is needed for magnification.
const stage = $('stage')
let magnified = false,
  panX = 0.5,
  panY = 0.5,
  drag = null
function pan(x, y) {
  panX = Math.max(0, Math.min(1, x))
  panY = Math.max(0, Math.min(1, y))
  art.style.setProperty('--pan-x', -100 * panX + 'cqw')
  art.style.setProperty('--pan-y', (-100 * panY * cfg.h) / cfg.w + 'cqw')
}
function magnify(value) {
  if (viewer.classList.contains('literal')) return
  magnified = !!value
  viewer.classList.toggle('zoomed', magnified)
  if (timeline && !panel(index)) singleFrame(index)
  pressed($('zoom'), magnified)
  $('zoom').setAttribute('aria-label', magnified ? 'Return to full image' : 'Magnify two times')
  $('zoom').title = magnified ? 'Return to full image (Z)' : 'Magnify two times (Z)'
  stage.setAttribute(
    'aria-label',
    magnified ? 'Magnified font image. Drag or use the arrows to move. Press Z to return.' : 'Font image',
  )
  if (magnified) {
    pan(0.5, 0.5)
    stage.tabIndex = 0
    stage.focus({ preventScroll: true })
    $('playStatus').textContent = 'Magnified. Drag or press an arrow key to move.'
  } else {
    stage.removeAttribute('tabindex')
    stage.classList.remove('dragging')
    drag = null
    if (document.activeElement === stage) $('zoom').focus({ preventScroll: true })
  }
}
on('zoom', () => magnify(!magnified))
stage.onpointerdown = (e) => {
  if (!magnified || !e.isPrimary || e.button !== 0) return
  const bounds = stage.getBoundingClientRect()
  drag = { id: e.pointerId, x: e.clientX, y: e.clientY, panX, panY, w: bounds.width, h: bounds.height }
  stage.setPointerCapture(e.pointerId)
  stage.classList.add('dragging')
}
stage.onpointermove = (e) => {
  if (drag?.id === e.pointerId)
    pan(drag.panX + (drag.x - e.clientX) / drag.w, drag.panY + (drag.y - e.clientY) / drag.h)
}
stage.onlostpointercapture = () => {
  drag = null
  stage.classList.remove('dragging')
}
stage.onkeydown = (e) => {
  if (!magnified) return
  if (e.key === 'Escape') magnify(false)
  else if (e.key === 'ArrowLeft') pan(panX - 0.12, panY)
  else if (e.key === 'ArrowRight') pan(panX + 0.12, panY)
  else if (e.key === 'ArrowDown') pan(panX, panY + 0.12)
  else if (e.key === 'ArrowUp') pan(panX, panY - 0.12)
  else return
  e.preventDefault()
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
on('finish', () => step(steps))
$('pace').onchange = () => {
  pace = $('pace').value
  setReplayMethod()
}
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
  const hints = $('verbHints')
  hints.hidden = true
  hints.replaceChildren()
  status.textContent = text
  status.classList.toggle('warn', warning)
  if (!rec?.state?.unknown.length) return
  const actions = actionHints(rec.state, rec.text, rec.original)
  if (actions) {
    hints.hidden = false
    hints.append(create('small', 'Try instead of “' + actions.word + '”'))
    for (const { term, revised } of actions.options) {
      const b = create('button', term)
      b.type = 'button'
      b.title = 'Replace “' + actions.word + '” with “' + term + '” and generate'
      b.setAttribute('aria-label', b.title)
      b.onclick = () => submit(revised, rec.key, rec.noise, rec.locale)
      hints.append(b)
    }
    return
  }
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
          x.sources?.includes(g.start) ||
          (g.code && x.code === g.code && x.start === g.start)),
    )
    const label = visibleName(selected)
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
  for (const k of ['c', 'o', 'r', 'c2', 'o2', 'r2', 'c3', 'o3', 'r3', 'c4', 'o4', 's', 'l', 'f']) {
    const item = info.slots[k]
    if (!item) {
      if (info.inferredLinks[k])
        list.append(create('dt', names[k]), create('dd', info.inferredLinks[k] + ' (inferred)'))
      continue
    }
    const label = visibleName(item)
    const text = item.inferred
      ? label + ' (inferred)'
      : item.implicit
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
    if (token.repeatedScene) {
      parts.push(display(token.name) + ' · repeated pose')
      continue
    }
    if (token.copy && (!token.fallback || token.slot !== 'o')) continue
    if (token.inferred) {
      if (token.kind === 'o') parts.push('Inferred ' + shortName(token))
      continue
    }
    if (token.implicit) {
      parts.push(display(visibleName(token)) + ' by default')
      continue
    }
    const result = visibleName(token)
    if (token.fallback) {
      parts.push('Approximate “' + token.phrase + '” → ' + result)
      continue
    }
    if (info.locale && token.lang && !token.resolved) continue
    const bare = token.phrase.replace(/^(?:a|an|the) /, '').replace(/ (?:a|an|the)$/, '')
    if (bare !== result && token.phrase !== 'icon of ' + result) {
      parts.push(
        '“' + token.phrase + '” → ' + (result.startsWith('action ') ? result.slice(7) + ' pose' : result),
      )
    }
  }
  if (info.suppressed.length) parts.push('Skipped loose matches for “' + info.suppressed.join('”, “') + '”')
  if (info.unused.length) parts.push('Put “' + info.unused.join('”, “') + '” between two subjects')
  if (info.extra.length) parts.push('Already filled, skipped “' + info.extra.join('”, “') + '”')
  if (info.unknown.length) parts.push('Unrecognized, skipped “' + info.unknown.join('”, “') + '”')
  if (info.negated) parts.unshift('Negation is ignored. A named subject can still appear.')
  if (info.layout?.name)
    parts.unshift(display(info.layout.name) + (info.layout.fallback ? ' (fallback)' : ''))
  const repeated = new Map()
  for (const k of ['o', 'o2', 'o3', 'o4']) {
    const token = info.slots[k]
    if (token?.copy && token.quantity !== undefined) {
      const values = repeated.get(token.quantity) || []
      values.push(token.name)
      repeated.set(token.quantity, values)
    }
  }
  for (const group of [...repeated.values()].reverse()) {
    if (group.length > 1) parts.unshift((group.length === 3 ? 'Three' : 'Two') + ' copies of ' + group[0])
  }
  if (parts.length) return parts.join(' · ')
  if (info.slots.c && !info.slots.o && dual) return 'Color applies to a subject. Choose one below.'
  if (info.slots.o4) return 'Read four subjects and their actions in order.'
  if (info.slots.o3) return 'Read three subjects and their actions in order.'
  if (relations && info.slots.r) return 'The action sets the positions of both subjects.'
  if (relations && !info.slots.o2 && naturalActions.size && info.slots.o)
    return 'Choose an action or add a second subject.'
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
  const { o, o2, o3, o4, s, c, c2, c3, c4, l } = info.slots
  root.classList.toggle('four', !!o4)
  root.classList.toggle('offerFourth', quad && !!o3 && !o4)
  root.classList.toggle('three', !!o3)
  root.classList.toggle('offer', !!trio && !!o2 && !o3)
  const subject = o ? o.i + 1 : 0,
    scene = s ? s.i + 1 : 0
  const fallback = {
    o: 'Add subject',
    o2: 'Add subject',
    r: o && !o2 && naturalActions.size ? 'Add action' : 'Side by side',
    r2: info.inferredLinks.r2 ? display(info.inferredLinks.r2) : 'Side by side',
    r3: info.inferredLinks.r3 ? display(info.inferredLinks.r3) : 'Side by side',
    s: 'Paper',
    c: 'Original',
    c2: 'Original',
    c3: 'Original',
    c4: 'Original',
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
    if (quad && o4)
      shades.c4 = knobs.ramps[c4 ? vocabulary.objects.length + c4.i + 1 : (o4.resolvedIndex ?? o4.i) + 1]
    shades.l = knobs.banks[l ? vocabulary.scenes.length + l.i + 1 : scene]
  } else {
    fallback.c = display(Object.keys(knobs.palettes)[knobs.defaults[scene]])
    shades.c = knobs.palettes[c?.name || fallback.c.toLowerCase()]
  }
  const layout =
    quad && o4
      ? ['o', 'o2', 'o3', 'o4', 'r', 'r2', 'r3', 'c', 'c2', 'c3', 'c4', 's', 'l']
      : trio && o3
        ? ['o', 'o2', 'o3', 'r', 'r2', 'c', 'c2', 'c3', 's', 'l']
        : fields
  for (const k of cameras ? [...layout, 'f'] : layout) {
    const entry = info.slots[k]
    // The compiler's “action-” prefix identifies a pose-specific class.
    // Keep its exact name in the expanded reading and tooltip.
    const label = entry ? display(shortName(entry)) : fallback[k]
    const b = create('button')
    b.type = 'button'
    b.dataset.slot = k
    b.disabled =
      (k === 'c2' && !o2) || (k === 'r' && !o2 && !(o && naturalActions.size)) || (k === 'o2' && !o)
    b.setAttribute(
      'aria-label',
      names[k] + ', ' + label + (entry?.inferred ? ', inferred' : '') + '. Change selection.',
    )
    b.title = entry?.inferred
      ? 'Inferred ' +
        visibleName(entry) +
        '. Choose a different ' +
        (entry.kind === 'r' ? 'action' : 'object') +
        ' to replace it.'
      : entry?.implicit
        ? 'Default scene for this prompt'
        : entry?.resolved
          ? '“' + entry.phrase + '” uses ' + entry.resolved
          : label
    if (info.inferredLinks[k])
      b.title =
        'Inferred ' +
        info.inferredLinks[k] +
        ' from the preceding action. Choose a different action to replace it.'
    if (k === 'f')
      b.title = entry
        ? 'Framing · ' + label
        : 'The seed sets framing. Choose Fixed shot to lock the camera.'
    const caption = create('span')
    caption.append(
      create(
        'small',
        entry?.inferred
          ? entry.kind === 'r'
            ? 'Inferred link'
            : 'Inferred'
          : o3 && k === 'r'
            ? 'Action 1'
            : names[k],
      ),
      create('b', label),
    )
    if (shades[k]) {
      b.className = 'swatch'
      caption.append(swatches(shades[k]))
    }
    b.append(caption)
    b.insertAdjacentHTML('beforeend', svg.down)
    b.onclick = () => browse(k)
    root.append(b)
    if (k === 'r2' && quad && o3 && !o4) {
      const add = create('button', '+ Fourth', 'addFourth')
      add.type = 'button'
      add.title = 'Add a fourth subject'
      add.setAttribute('aria-label', add.title)
      add.onclick = () => browse('o4')
      root.append(add)
    }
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
function bindLivePreview(fields, renderPreview, pausePreview, message, delay) {
  const toggle = document.getElementById('livePreview')
  let pending = 0, composing = false
  function cancel() {
    clearTimeout(pending)
    pending = 0
  }
  function schedule(event) {
    cancel()
    if (composing || event?.isComposing) return
    if (!toggle.checked) return message(false)
    pausePreview()
    message(true)
    pending = setTimeout(() => {
      pending = 0
      if (toggle.checked && !composing) renderPreview()
    }, delay)
  }
  for (const field of fields) {
    field.addEventListener('compositionstart', () => { composing = true; cancel() })
    field.addEventListener('compositionend', event => { composing = false; schedule(event) })
    field.addEventListener('input', schedule)
  }
  toggle.addEventListener('change', schedule)
  window.addEventListener('pagehide', cancel)
  return cancel
}
// A preview changes the one live text run. Escape still restores the
// last explicitly accepted line, including a custom seed and noise.
let accepted
const cancelPreview = bindLivePreview([prompt, seed], () => {
  if (!current) return
  if (!seed.value.trim()) return readout('Enter a seed from 0000 to 9999.', true)
  const next = parsePrompt(prompt.value.trim(), current.noise, seed.value.trim(), false, language.value)
  update(next, false, true)
}, () => { if (playing) pause() }, () => {}, cfg.w >= 192 ? 320 : 235)
function update(rec, animate = true, preview = false) {
  cancelPreview()
  if (rec.error) {
    if (rec.state) showWords(rec.state, true)
    readout(rec.error, true, rec)
    ;(rec.badSeed ? seed : prompt).setAttribute('aria-invalid', 'true')
    return false
  }
  pause()
  reveal(false)
  current = rec
  $('shuffle').title = 'Shuffle example prompts using seed ' + rec.key
  prompt.removeAttribute('aria-invalid')
  seed.removeAttribute('aria-invalid')
  if (!preview) {
    accepted = rec
    prompt.value = rec.original
    seed.value = rec.key
    language.value = rec.locale
  }
  prompt.lang = rec.locale || 'en'
  explain(rec)
  configure(rec.state)
  if (art.textContent !== rec.line) art.textContent = rec.line
  art.setAttribute('aria-label', rec.whole)
  $('rawHint').textContent = rec.line.slice(0, 200) + '…'
  if (!animate) frame(steps)
  else if (mode === 'realtime') run(0, true)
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
$('livePreview').addEventListener('change', () => {
  readout($('livePreview').checked ? 'Updating preview…' : 'Live preview is off. Press Enter or Generate to apply edits.')
})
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
    cancelPreview()
    if (accepted && accepted !== current) return update(accepted, false)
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
  if (e.key === 'Enter' && !e.isComposing) {
    e.preventDefault()
    submit()
  }
  if (e.key === 'Escape') {
    cancelPreview()
    if (accepted && accepted !== current) return update(accepted, false)
    seed.value = current.key
    seed.removeAttribute('aria-invalid')
    explain(current)
    shareSettings()
  }
}
for (const el of [prompt, seed]) {
  el.oninput = () => {
    if (playing) pause()
    shareSettings()
    el.removeAttribute('aria-invalid')
    if (el === seed) {
      if (!$('wordPanel').hidden) showWords(draft().info, true)
      if (!prompt.hasAttribute('aria-invalid')) readout($('livePreview').checked ? 'Updating preview…' : 'Press Generate to apply your seed.')
    }
    if (el === prompt) {
      const state = draft().info
      showWords(state, true)
      configure(state)
      readout(
        state.slots.o || state.slots.s
          ? ($('livePreview').checked ? 'Updating preview…' : 'Press Generate to apply your changes.')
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
  prompt.dispatchEvent(new Event('input'))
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
  ...(vocabulary.paired?.includes('kissing') ? ['two kissing penguins'] : []),
  ...(vocabulary.cameras?.some((c) => c.repeat === 2 && !c.phrases?.length)
    ? ['two flying pigs', 'two frogs hugging', 'three blue dogs jumping']
    : []),
  ...(vocabulary.triples?.some((t) => t.first === 'painting' && t.second === 'on canvas')
    ? ['a fox painting a green apple in the park', 'a child feeding a duck']
    : []),
  ...(quad && cfg.actions
    ? [
        'a cow jumping over the moon',
        'a dog jumping in the forest',
        'a penguin wearing a top hat with sunglasses playing guitar at a concert',
        'a blue toad wearing a crown with sunglasses driving a red car',
        'a fox with sunglasses beside a panda with a crown in the forest',
        'a wizard casting a spell in a dungeon',
        'a wolf howling at the moon',
        'a red panda hugging a heart in the snow',
        'a robot wearing a top hat holding a red balloon',
        'a fox wearing sunglasses holding a gold trophy',
      ]
    : []),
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
  if (k === 'r' && !info.slots.o2 && !(info.slots.o && hasProp(entry))) {
    $('dictNote').textContent = 'Add a second subject before choosing an action.'
    return
  }
  const input = dictionary.change(stripped, k, selected, entry?.phrase, locale)
  const result = dictionary.scan(input, locale)
  const moved = [2, 3].some(
    (n) =>
      info.slots['o' + n]?.inserted &&
      !result.slots['o' + n]?.inserted &&
      Number(k.slice(1)) > n &&
      result.slots[k[0] + (Number(k.slice(1)) - 1)]?.code === selected,
  )
  if (locale && selected && result.slots[k]?.code !== selected && !moved) {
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
  const standalone = category === 'r' && selected.o && !selected.o2 && naturalActions.size
  const choices =
    typed.trim() && !query
      ? []
      : dictionary
          .search(query, category, standalone ? Infinity : 160, locale)
          .filter((e) => !standalone || hasProp(e))
  const key = !dual && category === 'l' ? 'c' : numbered(dictionarySlot) ? dictionarySlot : category
  const existing = selected[key]
  if (existing && !existing.implicit && !$('query').value && category) {
    const button = create(
      'button',
      existing.inserted
        ? 'Remove the action and its prop, keep both named subjects'
        : existing.inferred
          ? 'Remove this action and its inferred object'
          : key === 'f'
            ? 'Automatic framing by seed'
            : 'Remove “' + existing.phrase + '”',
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
    if (visibleName(e) !== e.phrase) b.append(create('span', '→ ' + visibleName(e)))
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
  else if (!standalone && choices.length < total && !$('query').value) {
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
      ? 'The seed controls framing. Choose Fixed shot to hold the camera still.' + cfg.groupGuide
      : category === 'r'
        ? standalone
          ? 'These actions can supply an inferred object. Add a second subject to choose from all actions.'
          : 'Actions set the positions of your subjects. The underlying shapes stay the same.'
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
  const url = URL.createObjectURL(bytes instanceof Blob ? bytes : new Blob([bytes], { type }))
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
  else if (key === 'z') $('zoom').click()
  else if (key === 't') $('viewText').click()
  else if (e.shiftKey && /^Digit\d$/.test(e.code) && 10 + Number(e.code.slice(5)) <= steps)
    step(10 + Number(e.code.slice(5)))
  else if (/^\d$/.test(key) && Number(key) <= steps) step(+key)
  else return
  e.preventDefault()
})
// Showing four live thumbnails at this size could run four additional
// full models while somebody is trying to type. Keep one shaping surface.
function examples(words) {
  const root = $('examples')
  root.replaceChildren()
  for (const [i, phrase] of words.entries()) {
    const b = create('button', '', 'card')
    const caption = create('span', '', 'cardCaption')
    caption.append(create('small', String(i + 1).padStart(2, '0')), create('span', display(phrase)))
    caption.insertAdjacentHTML('beforeend', svg.arrow)
    b.append(caption)
    b.onclick = () => submit(phrase, current.key, cfg.noise, '')
    root.append(b)
  }
}
// Seed only the order of the example cards. This never prepares noise,
// selects pixels or substitutes for the sampler inside the font.
let deckKey = '',
  deck = []
on('shuffle', () => {
  if (deckKey !== current.key || deck.length < 4) {
    deckKey = current.key
    let state = Number(deckKey) + 1
    deck = options.filter((text) => !cfg.samples.includes(text))
    if (deck.length < 4) deck = [...options]
    for (let i = deck.length - 1; i > 0; i--) {
      state = (Math.imul(state, 1664525) + 1013904223) >>> 0
      const j = Math.floor(((i + 1) * state) / 4294967296)
      ;[deck[i], deck[j]] = [deck[j], deck[i]]
    }
  }
  examples(deck.splice(0, 4))
})

// Offline files contain a single gzip stream in small base64 blocks.
// Decode one piece at a time so a large data URL and an intermediate
// 120 MB JavaScript string never coexist with the browser's native face.
function decodeBase64(text) {
  if (Uint8Array.fromBase64) return Uint8Array.fromBase64(text)
  const bin = atob(text)
  const bytes = new Uint8Array(bin.length)
  for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i)
  return bytes
}
async function resource(filename) {
  const response = await fetch(filename, { credentials: 'omit' })
  if (!response.ok || !response.body) throw Error('Missing font data')
  return response.body
}
async function* packedPieces() {
  if (cfg.local) {
    for (const block of document.querySelectorAll('.fontChunk')) {
      const bytes = decodeBase64(block.textContent)
      block.textContent = ''
      block.remove()
      yield bytes
    }
  } else {
    for (let i = 1; i <= cfg.shards; i++) {
      const filename = cfg.slug + '.ttf.gz' + (cfg.shards === 1 ? '' : '.' + i)
      const reader = (await resource(filename)).getReader()
      try {
        while (true) {
          const { value, done } = await reader.read()
          if (done) break
          yield value
        }
      } finally {
        reader.releaseLock()
      }
    }
  }
}
function unpacked() {
  const parts = packedPieces()
  return new ReadableStream({
    async pull(c) {
      const { value, done } = await parts.next()
      if (done) c.close()
      else c.enqueue(value)
    },
    cancel() {
      return parts.return()
    },
  }).pipeThrough(new DecompressionStream('gzip'))
}
async function loadTTF() {
  const stream = cfg.local || cfg.compressed ? unpacked() : await resource(cfg.slug + '.ttf')
  const reader = stream.getReader()
  const bytes = new Uint8Array(cfg.bytes)
  let n = 0,
    last = 0
  while (true) {
    const { value, done } = await reader.read()
    if (done) break
    bytes.set(value, n)
    n += value.length
    const pc = Math.floor((100 * n) / cfg.bytes)
    if (cfg.local && pc >= last + 10) {
      last = pc
      $('loadTitle').textContent = 'Unpacking ' + cfg.title + ' · ' + pc + '%'
      await new Promise((resolve) => setTimeout(resolve, 0))
    }
  }
  if (n !== cfg.bytes || new DataView(bytes.buffer).getUint32(0) !== 0x10000)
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
// Build the proof as Blob parts. Only the font is large, and base64
// blocks can be concatenated if all non-final blocks end at 3-byte boundaries.
async function proofFile(record, mode, at, button) {
  const marker = '__NEURON_FONT__.ttf'
  const html = proof(cfg, marker, record.whole, record.noise, mode, at, pace)
  const offset = html.indexOf(marker)
  if (offset < 0) throw Error('Proof template missing')
  const bytes = await ttf()
  const parts = [html.slice(0, offset), 'data:font/ttf;base64,']
  const block = 3 * 1024 * 1024
  for (let start = 0; start < bytes.length; start += block) {
    const segment = bytes.subarray(start, start + block)
    const text = segment.toBase64
      ? segment.toBase64()
      : await new Promise((resolve, reject) => {
          const r = new FileReader()
          r.onload = () => resolve(r.result.slice(r.result.indexOf(',') + 1))
          r.onerror = () => reject(r.error)
          r.readAsDataURL(new Blob([segment]))
        })
    parts.push(new Blob([text]))
    if (start % (4 * block) === 0) {
      button.textContent = 'Saving ' + Math.round((100 * start) / bytes.length) + '%'
      await new Promise((resolve) => setTimeout(resolve, 0))
    }
  }
  parts.push(html.slice(offset + marker.length))
  return new Blob(parts, { type: 'text/html;charset=utf-8' })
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
    const record = current
    const file = await proofFile(record, mode, index, $('export'))
    save(file, cfg.slug + '-' + record.key + '.html')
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
      $('arrayNote').textContent =
        item.name === 'projection.embedding_u1le'
          ? 'Each byte stores eight binary values. Read each row from the least significant bit first.'
          : 'Read directly from the font’s DIFW table. Values are shown in storage order.'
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
  pace = transfer.speed
  $('pace').value = pace
  update(transfer.rec, false)
  frame(transfer.position)
} else {
  update(parsePrompt(cfg.opening, cfg.noise, cfg.seed), false)
  if (transfer === false) toast('This model could not read the shared prompt. Showing a local example.')
}
replayNotes()
$('studio').inert = true
viewer.querySelector('.transport').inert = true
async function loadFace() {
  if (cfg.local) {
    const bytes = await ttf()
    $('loadTitle').textContent = 'Opening ' + cfg.title + '…'
    const face = new FontFace('Neuron', bytes)
    await face.load()
    document.fonts.add(face)
  } else {
    const faces = await document.fonts.load('96px Neuron', 'a')
    if (!faces.length) throw Error('Unavailable')
  }
}
loadFace()
  .then(async () => {
    $('loadTitle').textContent = 'Drawing ' + fmt(cfg.w * cfg.h) + ' pixels…'
    $('loadNote').textContent = 'The browser is shaping your text.'
    art.classList.remove('waiting')
    await new Promise((resolve) => requestAnimationFrame(() => requestAnimationFrame(resolve)))
    ready = true
    $('loader').hidden = true
    $('timing').textContent = 'Ready'
    stage.setAttribute('aria-busy', 'false')
    $('studio').inert = false
    viewer.querySelector('.transport').inert = false
    examples(cfg.samples)
    if (transfer)
      toast(
        transfer.restored
          ? 'Restored your edited noise for this size.'
          : 'Same prompt and seed. Using the default noise for this size.',
      )
  })
  .catch(() => {
    const note = create('span', 'This browser could not load the font. Try desktop Chrome or Edge. ')
    const link = create('a', 'Open the script-free player.')
    link.href = document.querySelector('.nojs').href
    note.append(link)
    $('loader').replaceChildren(note)
  })
