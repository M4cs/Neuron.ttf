import fs from 'node:fs'
import path from 'node:path'
import { gzipSync } from 'node:zlib'
import { fileURLToPath } from 'node:url'
import { brand } from '../web/brand.mjs'
import { proof } from './proof.mjs'
import { lexicon, packFallback } from './lexicon.mjs'
import { promptTools } from './prompt.mjs'
import { inspectCheckpoint } from './inspect.mjs'

// The same source set builds from diffusion/lab or a separate staging folder.
const base = path.dirname(fileURLToPath(import.meta.url))
const diffusion = path.dirname(base)
const args = Object.fromEntries(
  process.argv
    .slice(2)
    .filter((x) => x.startsWith('--'))
    .map((s) => {
      const p = s.indexOf('=')
      return p === -1 ? [s.slice(2), true] : [s.slice(2, p), s.slice(p + 1)]
    }),
)
const names = ['XL', 'Ultra', 'Max']
const paths = ['', 'ultra', 'max']
const input = process.argv.slice(2).find((x) => !x.startsWith('--'))
const paired = !!args.editions
if (paired && (input || args.slug || args.title || args['alt-title']))
  throw Error('Use --editions by itself or specify a single model and title.')
const sources = paired
  ? String(args.editions === true ? 'xl,hd,max' : args.editions).split(',')
  : [input || 'max']
if (paired && sources.length !== names.length)
  throw Error('Use --editions=xl,hd,max with source directories in ascending resolution order.')
const read = (name, from = base) => fs.readFileSync(path.join(from, name), 'utf8').replace(/^\uFEFF/, '')
const webDirectory = path.join(diffusion, 'web')
const shardArgs = args.shards === undefined ? [] : String(args.shards).split(',')
if (shardArgs.length > 1 && shardArgs.length !== sources.length)
  throw Error('Provide one shard count per model or one number for all.')
const editions = sources.map((source, i) => {
  if (!/^[a-z0-9_-]+$/i.test(source)) throw Error('Choose a model directory within diffusion/.')
  const data = path.join(diffusion, source, 'out')
  const model = JSON.parse(read('Neuron.json', data))
  const { w, h, steps, alphabet = '~+*#', channels = 1 } = model
  const title = paired
    ? 'Neuron ' + names[i]
    : args.title || (/^Neuron (?:XL|Ultra|Max)$/.test(model.model) ? model.model : 'Neuron Max')
  const slug = args.slug || title.replaceAll(' ', '-')
  const folder = paired ? paths[i] : ''
  const sourceFont = path.join(data, 'Neuron.ttf')
  const bytes = fs.statSync(sourceFont).size
  const shards = Number(shardArgs[i] ?? shardArgs[0] ?? (slug === 'Neuron-Max' ? 5 : 3))
  if (!Number.isSafeInteger(shards) || shards < 1 || shards > 128)
    throw Error('Use a positive number of gzip shards.')
  if (![w, h, steps].every((v) => Number.isSafeInteger(v) && v > 0))
    throw Error('Invalid font dimensions or schedule.')
  if (bytes > 128 * 1024 * 1024 && !(args.compressed && args['site-only']))
    throw Error(slug + ' exceeds Chromium’s 128 MiB OpenType limit.')
  return {
    source,
    data,
    model,
    w,
    h,
    steps,
    alphabet,
    channels,
    title,
    slug,
    folder,
    sourceFont,
    bytes,
    shards,
  }
})
const trial = sources.includes('test24')
const output = path.resolve(base, args.out || (trial ? 'check/pilot' : paired ? 'editions' : 'out'))
if (!output.startsWith(base + path.sep)) throw Error('Choose an output directory within the lab.')
if (trial && !output.startsWith(path.resolve(base, 'check') + path.sep))
  throw Error('The compatibility trial may only be built in check/.')
for (const entry of editions) build(entry)

function build(entry) {
  const { source, data, model, title, slug, folder, sourceFont, bytes: stamp, shards } = entry
  const fixture = source === 'test24'
  const hosted = path.join(output, 'site', folder)
  fs.mkdirSync(hosted, { recursive: true })
  const json = (name) => JSON.parse(read(name + '.json', data))
  const esc = (s) =>
    String(s)
      .replaceAll('&', '&amp;')
      .replaceAll('<', '&lt;')
      .replaceAll('>', '&gt;')
      .replaceAll('"', '&quot;')
  const inject = (text, items) =>
    text.replace(/\{\{(\w+)\}\}/g, (_, k) => {
      if (!Object.hasOwn(items, k)) throw Error('Missing ' + k)
      return items[k]
    })
  const serialize = (x) => JSON.stringify(x).replaceAll('<', '\\u003c')
  // Parse the large text dictionary as JSON data. Escape the string literal
  // after escaping HTML-sensitive characters in the JSON source.
  const dataLiteral = (x) =>
    "JSON.parse('" + serialize(x).replaceAll('\\', '\\\\').replaceAll("'", "\\'") + "')"
  const fmt = (n) => n.toLocaleString('en-US')
  const web = (file) =>
    'data:font/woff2;base64,' + fs.readFileSync(path.join(webDirectory, file)).toString('base64')
  const training = json('training'),
    vocab = json('vocab')
  const { w, h, steps, symbols, stats, channels = 1 } = model
  const dual = !!model.ramps
  const quad = model.quad === true
  const trio = model.trio === true || quad
  const duet = !!model.duet || trio
  const relations = duet && !!vocab.relations?.length
  const cameras = !!vocab.cameras?.length
  const groupCounts = [
    'zero',
    'one',
    'two',
    'three',
    'four',
    'five',
    'six',
    'seven',
    'eight',
    'nine',
    'ten',
    'eleven',
    'twelve',
  ]
  const groups = [
    ...new Set(
      (vocab.cameras || []).flatMap((c) => {
        const term = /^group of (\w+)$/i.exec(c.name)?.[1]?.toLowerCase()
        const n = Number(term) || groupCounts.indexOf(term)
        return Number.isInteger(n) && n >= 4 ? [n] : []
      }),
    ),
  ].sort((a, b) => a - b)
  const groupGuide = groups.length
    ? ' For repeated groups, try “' +
      (groupCounts[groups[0]] || groups[0]) +
      ' cats” or “' +
      (groupCounts[groups.at(-1)] || groups.at(-1)) +
      ' birds”. A group uses the framing control.'
    : ''
  const multilingual = !!vocab.languages?.markers
  const alphabet = model.alphabet || '~+*#'
  const noise = read('noise.txt', data).trim()
  const edition = (s) =>
    String(s)
      .replace(/^Neuron\s*/i, '')
      .trim()
  if (!/^[A-Za-z0-9_-]+$/.test(slug)) throw Error('Use a filename stem for --slug.')
  const alternate = args['alt-title']
  const screenSize = args['alt-size'] || (alternate?.toLowerCase().includes('ultra') ? '96x64' : '72x48')
  const onlineHub = paired
    ? (folder ? '../' : '') + (args['online-hub'] || '../')
    : args['online-hub'] ||
      (slug === 'Neuron-Ultra' || String(args['alt-online']).startsWith('../') ? '../../' : '../')
  const localHref = (value) => {
    if (!value || !/^((?:\.\.?)\/)*[A-Za-z0-9_./-]+$/.test(value) || value.includes('//'))
      throw Error('Use a relative path for ' + value)
    return esc(value)
  }
  function modelLinks(local) {
    if (paired) {
      const labels = editions
        .map((other) => {
          const active = entry === other
          const destination = path.posix.relative(folder || '.', other.folder || '.') + '/'
          const route = local ? other.slug + '.html' : destination
          const dimensions = other.w + '×' + other.h
          const size = (other.bytes / 1e6).toFixed(1) + ' MB'
          const contents =
            '<b>' +
            esc(edition(other.title)) +
            '</b><span>' +
            dimensions +
            '</span><small>' +
            size +
            ' TTF</small>'
          const suffix = ' data-edition="' + esc(other.slug) + '"'
          return active
            ? '<span class="currentSize" aria-current="page"' + suffix + '>' + contents + '</span>'
            : '<a href="' +
                localHref(route) +
                '" data-resolution' +
                suffix +
                ' referrerpolicy="no-referrer" title="Open ' +
                esc(other.title) +
                ' with this prompt and seed. Each size keeps its own noise.">' +
                contents +
                '</a>'
        })
        .join('')
      return (
        '<div class="sizePicker" role="group" aria-label="Output dimensions"><span class="sizeTitle">Output size</span><div class="sizes">' +
        labels +
        '</div></div>'
      )
    }
    if (!alternate)
      return (
        '<div class="modelInfo" aria-label="Model size"><span>' +
        w +
        ' × ' +
        h +
        ' PX</span><i></i><span>' +
        symbols +
        ' STATES</span><i></i><span>' +
        steps +
        ' STEPS</span></div>'
      )
    const altSlug = alternate.replaceAll(' ', '-')
    const target = localHref(local ? args['alt-offline'] || altSlug + '.html' : args['alt-online'])
    const altSize = esc(screenSize.replace(/\s*[x×]\s*/i, '×'))
    const live =
      '<span class="currentModel" aria-current="page">' +
      esc(edition(title)) +
      '<small>' +
      w +
      '×' +
      h +
      '</small></span>'
    const other =
      '<a id="alternative" href="' +
      target +
      '" referrerpolicy="no-referrer" title="Use ' +
      esc(alternate) +
      ' with the same prompt and seed. Noise changes with resolution.">' +
      esc(edition(alternate)) +
      '<small>' +
      altSize +
      '</small></a>'
    return (
      '<div class="resolutions" role="group" aria-label="Choose a font model">' +
      (w > Number.parseInt(altSize, 10) ? other + live : live + other) +
      '</div>'
    )
  }
  // The dictionary needs text labels and selectors only. Keep layout
  // coordinates and color-training data out of the JavaScript payload.
  const labels = {
    objects: vocab.objects,
    scenes: vocab.scenes,
    sceneLabels: Object.fromEntries(
      Object.entries(vocab.words).flatMap(([phrase, [code]]) =>
        code[0] === 's' &&
        phrase.includes(' ') &&
        phrase.replaceAll(' ', '') === vocab.scenes[+code.slice(1)]
          ? [[code, phrase]]
          : [],
      ),
    ),
    colors: vocab.colors,
    lights: vocab.lights,
    words: vocab.words,
    fallback: vocab.fallback,
    languages: vocab.languages,
    cameraSeeds: vocab.cameraSeeds,
  }
  if (cameras)
    labels.cameras = vocab.cameras.map(({ name, phrases, tiles }) => ({
      name,
      phrases,
      repeat: tiles?.length,
    }))
  if (relations)
    Object.assign(labels, {
      relations: vocab.relations.map(({ name, setting, phrases }) => ({ name, setting, phrases })),
      overrides: vocab.overrides,
      vehicleMap: vocab.vehicleMap,
      accessoryLinks: vocab.accessoryLinks,
      leading: vocab.leading,
      joins: vocab.joins,
      paired: vocab.paired,
      insertions: vocab.insertions,
      insertAfter: vocab.insertAfter,
      insertBefore: vocab.insertBefore,
      withPartner: vocab.withPartner,
      mutual: vocab.mutual,
      innerLeading: vocab.innerLeading,
      defaultTriple: trio ? vocab.defaultTriple : undefined,
      defaultQuad: quad ? vocab.defaultQuad : undefined,
      defaultQuadName: quad ? vocab.defaultQuadName || vocab.layouts?.[vocab.defaultQuad]?.name : undefined,
      quads: quad
        ? vocab.quads?.map(({ first, second, third, index, name, setting }) => ({
            first,
            second,
            third,
            index,
            name,
            setting,
          }))
        : undefined,
      targets: vocab.targets,
      intransitive: vocab.intransitive,
      defaultName: trio ? vocab.layouts?.[vocab.defaultTriple]?.name : undefined,
      triples: trio
        ? vocab.triples?.map(({ first, second, index, name, setting }) => ({
            first,
            second,
            index,
            name,
            setting,
          }))
        : undefined,
    })
  const bank = lexicon(labels, dual, duet, trio, quad)
  const seed = String(args.seed || '5218')
  const driving = relations && bank.scan('a blue toad driving a car').slots.r
  const opening =
    args.prompt ||
    (driving
      ? 'a blue toad driving a car'
      : duet
        ? 'a fox and a blue robot in the forest'
        : dual
          ? 'an orange fox in the forest'
          : 'a castle at sunset')
  const storyDeck = [
    'a bird dreaming of a blue toad driving a red car',
    'a robot wearing a top hat holding a red balloon',
    'a fox playing guitar with a dog playing drums',
    'a fox painting a cow jumping over the moon',
  ]
  const stories =
    quad &&
    vocab.withPartner &&
    storyDeck.every((q, i) => {
      const state = bank.scan(q)
      return (
        state.slots[i === 1 ? 'o3' : 'o4'] &&
        !state.layout?.fallback &&
        !state.extra.length &&
        !state.unused.length &&
        !state.unknown.length
      )
    })
  const samples = args.samples
    ? args.samples.split('|')
    : stories
      ? storyDeck
      : quad && vocab.intransitive?.length
        ? [
            'a cow jumping over the moon',
            'a robot wearing a top hat holding a red balloon',
            'a penguin wearing a top hat with sunglasses playing guitar at a concert',
            'a fox with sunglasses beside a panda with a crown in the forest',
          ]
        : trio
          ? [
              'a robot wearing sunglasses playing a guitar on a stage',
              'a penguin holding a red heart in the snow',
              'a cat wearing sunglasses riding a bicycle',
              'a panda on top of a globe in space',
            ]
          : relations
            ? [
                'a penguin holding a red heart in the snow',
                'a robot eating a hamburger',
                'a cat wearing sunglasses at the beach',
                'a panda on top of a globe in space',
              ]
            : duet
              ? [
                  'a rocket and an astronaut in space',
                  'a castle at sunset',
                  'two pink bunnies',
                  'a dragon and a knight in a castle',
                ]
              : dual
                ? [
                    'a rocket on the moon',
                    'a castle at sunset',
                    'a dolphin in the ocean',
                    'an astronaut in space',
                  ]
                : ['a pink robot', 'a volcano', 'a golden retriever', 'moonlit mountains']
  if (!/^\d{4}$/.test(seed)) throw Error('Use a four-digit seed.')
  for (const s of [opening, ...samples]) {
    const { slots } = bank.scan(s)
    if (!slots.o && !slots.s) throw Error('Select an in-vocabulary prompt. Unknown ' + s)
  }
  if (![1, 2].includes(channels) || noise.length !== w * h * channels || new Set(alphabet).size !== symbols)
    throw Error('Check the model dimensions and noise vocabulary.')
  // Choose five visible states from the model's own corruption schedule.
  // The current 16-step cosine schedule yields PLAY 0, 5, 10, 13 and 16.
  const levels =
    Array.isArray(model.schedule) && model.schedule.length === steps + 1
      ? model.schedule
      : Array.from({ length: steps + 1 }, (_, i) => 1 - i / steps)
  const nearest = (target) =>
    levels.reduce((best, v, i) => (Math.abs(v - target) < Math.abs(levels[best] - target) ? i : best), 0)
  const quick = [...new Set([0, ...[0.78, 0.31, 0.08].map(nearest), steps])].sort((a, b) => a - b)
  // PLAY steps+1 is optional. Only opt into a strip when the compiler
  // identifies the semantic step shown at each successive 1em offset.
  const replay =
    Array.isArray(model.replay) &&
    model.replay[0] === 0 &&
    model.replay.at(-1) === steps &&
    model.replay.every((n, i, arr) => Number.isSafeInteger(n) && (!i || n > arr[i - 1]))
      ? model.replay
      : []
  const cfg = {
    quick,
    replay,
    quad,
    actions: !!vocab.intransitive?.length,
    groups,
    groupGuide,
    title,
    slug,
    fixture,
    tapeFormats: editions.map(({ w, h, channels, alphabet, steps }) => ({
      w,
      h,
      channels,
      alphabet,
      steps,
    })),
    w,
    h,
    steps,
    symbols,
    alphabet,
    dual,
    duet,
    trio,
    relations,
    cameras,
    multilingual,
    channels,
    opening,
    seed,
    samples,
    noise,
    shards,
    bytes: stamp,
    codebook: stats.codebook || [],
  }
  const knobs = dual
    ? { ramps: model.ramps, banks: model.banks }
    : { palettes: model.palettes, defaults: model.defaults }
  const symbol = brand
    .replace('currentColor', '#ff5829')
    .replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" ')
  const icons = {
    finish: 'M5 5l10 7-10 7ZM19 5v14',
    download: 'M12 3v12m-5-5 5 5 5-5M4 15v5h16v-5',
    file: 'M14 2H5v20h14V7l-5-5Z M14 2v6h5 M9 12h6m-6 4h4',
    replay: 'M4 11a8 8 0 1 1 2 7M4 4v7h7',
    full: 'M4 9V4h5m6 0h5v5m0 6v5h-5m-6 0H4v-5',
    minimize: 'M4 9h5V4m6 0v5h5m0 6h-5v5m-6 0v-5H4',
    code: 'm7 7-5 5 5 5m10-10 5 5-5 5M14 4l-4 16',
    copy: 'M8 8h12v13H8ZM4 16V3h12',
    image: 'M3 3h18v18H3ZM3 17l6-7 5 5 3-3 4 5M14 7h1v1h-1Z',
    pixel: 'M4 4h6v6H4Zm10 0h6v6h-6ZM4 14h6v6H4Zm10 0h6v6h-6Z',
    dice: 'M5 3h14q2 0 2 2v14q0 2-2 2H5q-2 0-2-2V5q0-2 2-2ZM8 8h.4M8 16h.4M16 8h.4M16 16h.4M12 12h.4',
    enter: 'M20 5v10H4m5 5-5-5 5-5',
    shuffle: 'M3 6h2q3 0 6.5 6t6.5 6h3m-3-3 3 3-3 3M3 18h2q2 0 4-3m5-6q2-3 4-3h3m-3-3 3 3-3 3',
    previous: 'M8 5v14M17 5l-7 7 7 7',
    next: 'M16 5v14M7 5l7 7-7 7',
    left: 'M21 12H3m7-7-7 7 7 7',
    right: 'M3 12h18m-7-7 7 7-7 7',
    close: 'M5 5l14 14M5 19 19 5',
    down: 'm6 9 6 6 6-6',
    edit: 'M4 16 17 3l4 4L8 20H4zm10-10 4 4',
    search: 'M18 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0ZM16 16l5 5',
    step: 'M3 18h6v-6h6V6h6',
    wave: 'M3 10v4m4-8v12m5-15v18m5-14v10m4-7v4',
    book: 'M12 6c-3-2-6-2-10-2v14c4 0 7 0 10 2 3-2 6-2 10-2V4c-4 0-7 0-10 2Zm0 0v14',
    globe: 'M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0ZM3 12h18M12 3c-5 5-5 13 0 18M12 3c5 5 5 13 0 18',
    plus: 'M12 4v16M4 12h16',
    arrow: 'M5 19 19 5M6 5h13v13',
    tick: 'm4 12 5 5 11-11',
    pause: 'M8 5v14m8-14v14',
    play: 'M6 4v16l14-8Z',
  }
  const icon = (id) =>
    `<svg aria-hidden="true" viewBox="0 0 24 24" fill="${id === 'play' ? 'currentColor' : 'none'}" stroke="currentColor" stroke-width="${id === 'pause' ? 3 : 1.9}" stroke-linecap="round" stroke-linejoin="round"><path d="${icons[id]}"/></svg>`
  const template = read('page.html').replace(/\[([a-z]+)\]/g, (s, id) =>
    Object.hasOwn(icons, id) ? icon(id) : s,
  )
  const css = inject(read('style.css'), {
    grotesk: web('grotesk.woff2'),
    mono: web('mono.woff2'),
    w,
    h,
    steps,
  })
  const js = [
    proof.toString(),
    lexicon.toString(),
    promptTools.toString(),
    inspectCheckpoint.toString(),
    'const knobs=' + serialize(knobs),
    'const vocabulary=' + dataLiteral(packFallback(labels)),
    'const svg=' + serialize({ down: icon('down'), arrow: icon('arrow') }),
    read('player.mjs'),
  ].join('\n')
  const marker = '__NEURON_TTF_CHUNKS__'
  function page(url, offline, compressed) {
    const local = !!offline
    const nodes = {
      transportNote: compressed
        ? '<p class="explanation">This page uses a smaller WOFF2 with the compiled model. Opening this panel loads the complete .ttf, which also includes the original training checkpoint.</p>'
        : '',
      actionNote: vocab.intransitive?.length
        ? 'Some actions infer a prop when no target is named. The editor marks these as inferred. Verbs can also turn settings into objects. Try “a cow jumping over the moon”.' +
          (vocab.paired?.includes('kissing') ? ' Try “two kissing penguins” to pair the subjects.' : '') +
          (vocab.insertions?.some((x) => x.role === 'painting')
            ? ' A prompt like “a fox painting a green apple” adds an easel and keeps the color on the apple.'
            : '')
        : '',
      switchNote: paired
        ? '<p>Choose an output size to open a different font. Each size remembers your last edited noise while you switch. The prompt, seed, mode, step and edited noise travel in the address fragment. They stay out of web requests but may appear in browser history.</p>'
        : '',
      languageNote: multilingual
        ? 'Choose a prompt language to add a language tag before your words. The font recognizes some Spanish, French, Italian, Portuguese and German phrases. Auto uses the English vocabulary and shared aliases.'
        : '',
      cameraNote: cameras
        ? ' The seed also changes the framing. Choose <b>Fixed shot</b> under Framing to compare seeds while keeping the camera still.'
        : '',
      policy: quad
        ? 'It reads up to four different subjects and three actions in order. Put a color before each noun and an action between the nouns. Use “two” or “three” to repeat a subject. Some combinations share a layout and details can overlap.' +
          esc(groupGuide)
        : trio
          ? 'It reads up to three subjects, with a color before each and an action between them. Start with “two” or “three” to repeat one subject. Some combinations share a layout and details can overlap.'
          : relations
            ? 'An action between two subjects sets their positions. Without one, they appear side by side. Put a color before each noun or start with “two” to repeat a subject. Actions arrange learned designs and can leave awkward overlaps.'
            : duet
              ? 'It places two subjects side by side in reading order. Put a color before each noun, or start with “two” to repeat a subject. The scene and lighting apply to both.'
              : 'It uses the first match of each kind.',
      title: esc(title),
      warning: fixture
        ? '<p class="fixture">Compatibility trial only. This file has no trained Max weights.</p>'
        : '',
      edition: esc(edition(title)),
      modelLinks: modelLinks(local),
      opening: esc(opening),
      seed,
      alphabet: esc(alphabet),
      brand: symbol,
      favicon: 'data:image/svg+xml;base64,' + Buffer.from(symbol).toString('base64'),
      shortcuts:
        steps > 9
          ? '<dt>0 – 9</dt><dd>Jump to a step</dd><dt>Shift + 0 – ' +
            (steps - 10) +
            '</dt><dd>Steps 10 – ' +
            steps +
            '</dd>'
          : '<dt>0 – ' + steps + '</dt><dd>Jump to step</dd>',
      characters: fmt(noise.length),
      noiseRule:
        channels === 2
          ? 'Each pixel gets two symbols. The first sets the initial state. The second controls a random draw within that state.'
          : 'Each pixel gets one symbol that sets its initial state.',
      w,
      h,
      steps,
      symbols,
      pixels: fmt(w * h),
      fastCount: quick.length,
      fastSteps: quick.join(', '),
      subjects: fmt(vocab.objects.length),
      scenes: fmt(vocab.scenes.length),
      fallback: vocab.fallback
        ? 'After checking exact entries, the font can try ' +
          fmt(Object.keys(vocab.fallback).length) +
          ' approximate spellings and related terms. The lab marks these guesses.'
        : '',
      lexemes: fmt(Object.keys(vocab.words).length),
      params: fmt(training.params),
      denoiser: fmt(training.denoiser),
      features: model.features,
      rows: fmt(model.steps * model.stencils * model.conditions),
      perStep: fmt(model.stencils * model.conditions),
      neighbors: dual ? 'one bit from each of the four adjacent pixels' : 'the four adjacent pixel values',
      fileSize: (stamp / 1e6).toFixed(1) + ' MB',
      names: relations
        ? 'colors, lighting and ' + bank.rows.filter((row) => row.kind === 'r').length + ' actions'
        : dual
          ? 'colors and lighting'
          : 'palettes',
      css,
      js: 'const cfg=' + serialize({ ...cfg, compressed, local }) + '\n' + js,
      notices: read('licenses.txt', webDirectory).replaceAll('-->', '—>'),
      hub: local ? esc(args.hub || 'Glyphs-Preview.html') : localHref(onlineHub),
      docs: local ? slug + '-noJS.html' : 'proof.html',
      typeface: local
        ? ''
        : `@font-face{font-family:Neuron;src:url("${esc(url)}") format("${compressed ? 'woff2' : 'truetype'}");font-display:block}`,
      embedded: local ? marker : '',
      text: esc(opening + ' ' + seed + '|' + noise),
      info: args.info ? esc(args.info) : '',
    }
    return inject(template, nodes)
  }
  const ttf = slug + '.ttf'
  const compressed = !!args.compressed
  const relative = compressed ? slug + '.woff2' : ttf
  if (!compressed) fs.copyFileSync(sourceFont, path.join(hosted, ttf))
  fs.writeFileSync(path.join(hosted, 'index.html'), page(relative, false, compressed))
  fs.writeFileSync(path.join(hosted, 'proof.html'), proof(cfg, relative, opening + ' ' + seed, noise))
  // Avoid concatenating a 150+ MB data URL and a non-ASCII page. Write
  // the ASCII base64 in pieces whose boundaries are multiples of 3 bytes.
  // The proof remains plain HTML/CSS, with a single @font-face data URL.
  function embedded(file, html, sentinel, bytes, packed) {
    const index = html.indexOf(sentinel)
    if (index < 0 || html.indexOf(sentinel, index + 1) !== -1)
      throw Error('Ambiguous inline font placeholder.')
    const fd = fs.openSync(path.join(output, file), 'w')
    const block = 3 * 1024 * 1024
    try {
      fs.writeFileSync(fd, html.slice(0, index))
      if (!packed)
        fs.writeFileSync(fd, 'data:font/' + (sentinel.endsWith('.woff2') ? 'woff2' : 'ttf') + ';base64,')
      for (let i = 0; i < bytes.length; i += block) {
        if (packed) fs.writeFileSync(fd, '<script type="application/octet-stream" class="fontChunk">')
        fs.writeFileSync(fd, bytes.subarray(i, i + block).toString('base64'))
        if (packed) fs.writeFileSync(fd, '</script>\n')
      }
      fs.writeFileSync(fd, html.slice(index + sentinel.length))
    } finally {
      fs.closeSync(fd)
    }
  }
  if (!args['site-only']) {
    const bytes = fs.readFileSync(sourceFont)
    embedded(slug + '.html', page('', true, false), marker, gzipSync(bytes, { level: 3 }), true)
    const compact = !!args['compact-proof']
    if (compact && !compressed) throw Error('--compact-proof needs an existing --compressed webfont.')
    const sentinel = marker + (compact ? '.woff2' : '.ttf')
    embedded(
      slug + '-noJS.html',
      proof(cfg, sentinel, opening + ' ' + seed, noise),
      sentinel,
      compact ? fs.readFileSync(path.join(hosted, relative)) : bytes,
      false,
    )
  }
  console.log(title, source, '→', hosted, relative, fmt(stamp), 'bytes /', fmt(stats.lookups), 'lookups')
}
