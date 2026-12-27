// This is an input convenience for the JavaScript editor only. It never
// receives pixels. The script-free proof receives the exact resulting text.
export function promptTools(vocabulary, dictionary) {
  const alphabet = /^[A-Za-z0-9 .,!?'()_-]+$/
  const replacements = {
    '’': "'",
    '‘': "'",
    '“': ' ',
    '”': ' ',
    '–': '-',
    '—': '-',
    '‑': '-',
    '…': '...',
    Æ: 'AE',
    æ: 'ae',
    Ø: 'O',
    ø: 'o',
    ß: 'ss',
    Ł: 'L',
    ł: 'l',
    Ð: 'D',
    ð: 'd',
  }
  // Prefer ordinary prompt vocabulary to platform-specific emoji names.
  // A candidate is usable only when this edition knows the indicated phrase.
  const symbols = new Map()
  for (const row of [
    '🐸 frog',
    '🐱🐈 cat',
    '🐶🐕 dog',
    '🦊 fox',
    '🐰🐇 rabbit',
    '🐭🐁 mouse',
    '🐹 hamster',
    '🐻 bear',
    '🐼 panda',
    '🐨 koala',
    '🐯🐅 tiger',
    '🦁 lion',
    '🐮🐄 cow',
    '🐷🐖 pig',
    '🐵🐒 monkey',
    '🦍 gorilla',
    '🦧 orangutan',
    '🦝 raccoon',
    '🐺 wolf',
    '🦌 deer',
    '🐗 boar',
    '🐴🐎 horse',
    '🫏 donkey',
    '🦄 unicorn',
    '🐝 bee',
    '🦋 butterfly',
    '🐛 caterpillar',
    '🐌 snail',
    '🐞 ladybug',
    '🪲 beetle',
    '🕷 spider',
    '🦂 scorpion',
    '🐢 turtle',
    '🐍 snake',
    '🦎 lizard',
    '🦖 dinosaur',
    '🦕 dinosaur',
    '🐉🐲 dragon',
    '🐊 crocodile',
    '🐘 elephant',
    '🦏 rhino',
    '🦛 hippo',
    '🐪 camel',
    '🦙 llama',
    '🦒 giraffe',
    '🐑 sheep',
    '🐐 goat',
    '🦓 zebra',
    '🦘 kangaroo',
    '🐔 chicken',
    '🐓 rooster',
    '🐤 chick',
    '🐧 penguin',
    '🐦 bird',
    '🦆 duck',
    '🦅 eagle',
    '🦉 owl',
    '🦇 bat',
    '🦜 parrot',
    '🦚 peacock',
    '🦩 flamingo',
    '🦢 swan',
    '🦭 seal',
    '🦈 shark',
    '🐬 dolphin',
    '🐋🐳 whale',
    '🐠🐟 fish',
    '🐡 blowfish',
    '🐙 octopus',
    '🦑 squid',
    '🦀 crab',
    '🦞 lobster',
    '🦐 shrimp',
    '🪼 jellyfish',
    '🐚 shell',
    '🦔 hedgehog',
    '🐿 squirrel',
    '🦦 otter',
    '🦨 skunk',
    '🐾 paw prints',
    '🌳 tree',
    '🌲 pine tree',
    '🌴 palm tree',
    '🌵 cactus',
    '🌻 sunflower',
    '🌹 rose',
    '🌷 tulip',
    '🌼 flower',
    '🌸 cherry blossom',
    '🌱 seedling',
    '🍂 leaf',
    '🍄 mushroom',
    '🍀 four leaf clover',
    '🌊 ocean',
    '🏖 beach',
    '🏝 island',
    '🏜 desert',
    '🏔⛰ mountains',
    '🗻 mountain',
    '🌋 volcano',
    '🏕 camp',
    '🏙🌆 city',
    '🌃 night',
    '🌇 sunset',
    '🌅 sunrise',
    '🌌 space',
    '🌈 rainbow icon',
    '⭐🌟 single star',
    '🌞☀ sun icon',
    '🌙🌕 moon icon',
    '🌎🌍🌏 globe',
    '🪐 planet',
    '☄ comet',
    '❄ snow',
    '☃⛄ snowman',
    '☁ cloud',
    '⚡ lightning',
    '🔥 fire',
    '🌂☂ umbrella',
    '🍎🍏 apple',
    '🍊 orange fruit',
    '🍋 lemon',
    '🍌 banana',
    '🍉 watermelon',
    '🍇 grapes',
    '🍓 strawberry',
    '🫐 blueberries',
    '🍒 cherries',
    '🍑 peach',
    '🍐 pear',
    '🍍 pineapple',
    '🥝 kiwi',
    '🍅 tomato',
    '🥑 avocado',
    '🥕 carrot',
    '🌽 corn',
    '🍕 pizza',
    '🍔 burger',
    '🍟 fries',
    '🌭 hot dog',
    '🥪 sandwich',
    '🌮 taco',
    '🍜 noodles',
    '🍣 sushi',
    '🍦 ice cream',
    '🍩 donut',
    '🍪 cookie',
    '🎂 cake',
    '🍰 shortcake',
    '🧁 cupcake',
    '🍫 chocolate',
    '☕ coffee',
    '🍵 teacup',
    '🍷 wine glass',
    '🍺 beer',
    '🚗🚘 car',
    '🏎 race car',
    '🚐 van',
    '🚚🛻 truck',
    '🚕 taxi',
    '🚓 police car',
    '🚒 fire truck',
    '🚑 ambulance',
    '🚜 tractor',
    '🚌 bus',
    '🚲 bicycle',
    '🏍 motorcycle',
    '🛵 scooter',
    '🚂🚆 train',
    '🚁 helicopter',
    '✈🛩 airplane',
    '🛸 flying saucer',
    '🚀 rocket',
    '🛰 satellite',
    '🚢 ship',
    '⛵ sailboat',
    '🚤 speedboat',
    '⚓ anchor',
    '🏠 house',
    '🏰 castle',
    '🗼 tower',
    '🌉 bridge',
    '⛺ tent',
    '🗽 statue of liberty',
    '🏫 school',
    '🏭 factory',
    '🤖 robot',
    '👽 alien',
    '👻 ghost',
    '💀 skull',
    '🎃 jack o lantern',
    '👑 crown',
    '🎩 top hat',
    '🕶 sunglasses',
    '👓 glasses',
    '⚔ crossed swords',
    '🗡 sword',
    '🛡 shield',
    '💎 diamond',
    '❤💗💙💜💚 heart',
    '💔 broken heart',
    '🎈 balloon',
    '🎁 gift',
    '🎸 guitar',
    '🎹 piano',
    '🎷 saxophone',
    '🎤 microphone',
    '🎧 headphones',
    '🎮 gamepad',
    '🎲 dice',
    '⚽ soccer ball',
    '🏀 basketball',
    '⚾ baseball',
    '🏆 trophy',
    '📷 camera',
    '📱 phone',
    '💻 laptop',
    '🖥 computer',
    '📺 television',
    '📚 books',
    '📖 book',
    '🔬 microscope',
    '🔭 telescope',
    '💡 light bulb',
    '🧸 teddy bear',
    '🧙 wizard',
    '🧚 fairy',
    '🥷 ninja',
    '👨 man',
    '👩 woman',
    '🧑 person',
    '👶 baby',
    '👸 princess',
    '🤴 prince',
    '😀 smiling face',
    '😎 smiling face with sunglasses',
    '🔴 red',
    '🟠 orange',
    '🟡 yellow',
    '🟢 green',
    '🔵 blue',
    '🟣 purple',
    '⚫ black',
    '⚪ white',
  ]) {
    const split = row.indexOf(' '),
      word = row.slice(split + 1)
    if (!vocabulary.words[word]) continue
    for (const symbol of row.slice(0, split)) symbols.set(symbol, word)
  }
  for (const person of ['👩', '👨', '🧑']) {
    for (const [tool, word] of [
      ['🚀', 'astronaut'],
      ['✈', 'pilot'],
      ['🔬', 'scientist'],
      ['🎨', 'artist'],
      ['🍳', 'cook'],
    ]) {
      if (vocabulary.words[word]) symbols.set(person + '\u200d' + tool, word)
    }
  }
  const segments =
    typeof Intl.Segmenter === 'function' ? new Intl.Segmenter('en', { granularity: 'grapheme' }) : null
  function prepare(raw) {
    const input = raw.trim().replace(/\s+/g, ' ')
    if (alphabet.test(input)) return { text: input, edits: [], ignored: [] }
    const edits = [],
      ignored = []
    let text = '',
      trimmed = false
    const units = segments ? segments.segment(input) : Array.from(input, (segment) => ({ segment }))
    for (const { segment } of units) {
      if (alphabet.test(segment)) {
        text += segment
        continue
      }
      const alias = symbols.get(segment.replace(/[\ufe0e\ufe0f\u{1f3fb}-\u{1f3ff}]/gu, ''))
      if (alias) {
        text += ' ' + alias + ' '
        edits.push(segment + ' → ' + alias)
        continue
      }
      const plain = replacements[segment] ?? segment.normalize('NFKD').replace(/[\u0300-\u036f]/g, '')
      if (alphabet.test(plain)) {
        text += plain
        trimmed = true
        continue
      }
      text += ' '
      if (/[\p{L}\p{N}\p{S}]/u.test(segment)) ignored.push(segment)
      else trimmed = true
    }
    if (trimmed) edits.push('Accents or punctuation simplified')
    return {
      text: text.replace(/\s+/g, ' ').trim(),
      edits: [...new Set(edits)],
      ignored: [...new Set(ignored)],
    }
  }
  // Offer a single explicit correction only when a concrete spelling is
  // unambiguous. Never silently substitute a subject or an unknown adjective.
  const simple = dictionary.rows.filter(
    (row) => /^[a-z]{3,24}$/.test(row.phrase) && row.phrase === row.name,
  )
  const near = (a, b) => {
    if (a.length > b.length) [a, b] = [b, a]
    if (b.length > a.length + 1) return false
    let i = 0
    while (i < a.length && a[i] === b[i]) i++
    if (a.length !== b.length) return a.slice(i) === b.slice(i + 1)
    if (a.slice(i + 1) === b.slice(i + 1)) return true
    return a[i] === b[i + 1] && a[i + 1] === b[i] && a.slice(i + 2) === b.slice(i + 2)
  }
  function suggest(info) {
    for (const word of info.unknown) {
      if (!/^[a-z]{4,24}$/.test(word)) continue
      const forms = [
        word.replace(/ies$/, 'y'),
        word.replace(/(ches|shes|xes|zes|sses)$/, (x) => x.slice(0, -2)),
        word.slice(0, -1),
      ]
      if (word.endsWith('s'))
        for (const term of forms) {
          const code = vocabulary.words[term]?.[0]
          if (code && ['s', 'o'].includes(code[0])) return { word, term }
        }
      const hits = simple.filter((e) => near(word, e.phrase))
      if (hits.length === 1) return { word, term: hits[0].phrase }
    }
  }
  // Only offer alternatives after an explicit submission. A near
  // spelling suggests a starting point, never a change to the input.
  // Nearby activities are plain editorial hints. Check each proposed
  // phrase in the actual sentence against this edition's parser.
  const activityGroups = [
    ['swimming', 'diving', 'surfing', 'snorkeling', 'paddling'],
    ['running', 'jumping', 'walking', 'sprinting', 'jogging', 'hopping', 'parkouring', 'vaulting'],
    ['walking', 'climbing', 'camping', 'hiking', 'trekking', 'mountaineering'],
    ['flying', 'gliding', 'ballooning', 'soaring', 'hovering', 'floating'],
    ['skating', 'skiing', 'snowboarding', 'rollerblading', 'skateboarding'],
    ['singing', 'dancing', 'playing music', 'humming', 'whistling', 'performing'],
    ['gardening', 'planting', 'watering', 'harvesting', 'pruning', 'farming'],
    ['cooking', 'baking', 'grilling', 'frying', 'roasting', 'barbecuing'],
    ['working', 'computing', 'gaming', 'programming', 'debugging', 'coding'],
    ['painting', 'photographing', 'drawing', 'sketching', 'illustrating', 'filming'],
    ['hugging', 'kissing', 'greeting', 'embracing', 'cuddling', 'snuggling'],
    ['driving', 'riding', 'piloting', 'steering', 'racing'],
    ['playing tennis', 'playing soccer', 'shooting hoops', 'exercising', 'training'],
    ['meditating', 'sleeping', 'dreaming', 'napping', 'resting', 'relaxing', 'sitting', 'waiting'],
    ['stargazing', 'searching', 'looking up', 'staring', 'gazing', 'peeking', 'watching'],
    ['balancing', 'performing tricks', 'jumping', 'juggling', 'flipping', 'somersaulting'],
    ['reading', 'writing', 'studying', 'learning', 'scribbling'],
  ]
  let verbs
  function actionHints(info, text, original = text) {
    if (!info.slots.o || !vocabulary.relations || info.locale || info.negated || !info.unknown.length)
      return
    const candidates = info.groups.filter(
      (g) =>
        !g.kind &&
        info.unknown.includes(g.phrase) &&
        /^[a-z]{5,24}$/.test(g.phrase) &&
        /(?:ing.?|ng|in|ed)$/.test(g.phrase),
    )
    if (!candidates.length) return
    if (!verbs) {
      verbs = []
      for (const [id, relation] of vocabulary.relations.entries()) {
        if (['solo', 'beside'].includes(relation.name)) continue
        for (const term of relation.phrases || [])
          if (/^[a-z]{4,24}$/.test(term) && vocabulary.words[term]?.[0] === 'r' + id) verbs.push(term)
      }
    }
    const source = dictionary.clear(original) === info.normal ? original : text
    const words = [...source.matchAll(/[a-z0-9À-ÖØ-öø-ÿŒœẞ]+/gi)]
    for (const token of candidates.slice(0, 4)) {
      const word = token.phrase
      const hit = words[token.start]
      if (!hit || dictionary.clear(hit[0]) !== word) continue
      const close = verbs
        .filter((term) => near(word, term))
        .sort((a, b) => {
          const affinity = (t) =>
            Number(t.slice(0, 3) === word.slice(0, 3)) * 4 +
            Number(activityGroups.some((items) => items.includes(t))) * 6 +
            Number(t.slice(0, 2) === word.slice(0, 2)) * 4 +
            Number(t.at(-1) === word.at(-1)) * 2 -
            Math.abs(t.length - word.length)
          return affinity(b) - affinity(a)
        })
      const exact = activityGroups.find((items) => items.includes(word))
      const family =
        exact ||
        activityGroups.find((items) => items.includes(close[0])) ||
        activityGroups.find((items) => items.some((term) => near(word, term)))
      if (!family && !close.length) continue
      // With a named target, keep a likely spelling fix. A related
      // activity can require a very different object or preposition.
      const directed = info.groups.some(
        (g) =>
          g.start > token.start &&
          (g.kind === 'o' || (g.kind === 'r' && !['in', 'inside'].includes(g.name))),
      )
      const primary = exact ? [] : close.slice(0, 1)
      const alternatives = directed ? [] : family || []
      const tried = new Set(),
        options = []
      for (const term of new Set([...primary, ...alternatives])) {
        if (term === word) continue
        const revised = source.slice(0, hit.index) + term + source.slice(hit.index + hit[0].length)
        if (revised.length > 160) continue
        const trial = dictionary.scan(prepare(revised).text)
        if (
          trial.unknown.length >= info.unknown.length ||
          trial.unused.length > info.unused.length ||
          trial.extra.length > info.extra.length
        )
          continue
        const role = ['r', 'r2', 'r3']
          .map((k) => trial.slots[k])
          .find(
            (r) =>
              r && (r.sources?.includes(token.start) || (r.start <= token.start && r.end > token.start)),
          )
        if (!role || tried.has(role.code)) continue
        tried.add(role.code)
        options.push({ term, revised })
        if (options.length === 3) break
      }
      if (options.length) return { word, options }
    }
  }
  return { prepare, suggest, actionHints, alphabet }
}
