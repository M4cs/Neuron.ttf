'use strict'
;(() => {
  const spec = JSON.parse(document.getElementById('metadata').textContent)
  const $ = id => document.getElementById(id)
  const art = $('ink'), line = art.firstChild, prompt = $('prompt'), seed = $('seed')
  const hint = $('feedback'), scope = $('scope'), raw = $('raw'), list = [...document.querySelectorAll('[data-choice]')]
  const stages = [...document.querySelectorAll('[name=step]')]
  const subjects = [...document.querySelectorAll('[data-subject]')]
  let timer = 0
  function tape(n) {
    let x = (n ^ 0xa5366b4d) >>> 0, s = ''
    for (let i = 0; i < spec.noise + 4; i++) {
      x ^= x << 13
      x ^= x >>> 17
      x ^= x << 5
      if (i >= 4) s += spec.alphabet[i === 4 ? n & 31 : x >>> 27]
    }
    return s
  }
  function alert(text, bad = false, support = '') {
    hint.textContent = text
    hint.classList.toggle('bad', bad)
    scope.textContent = support
  }
  // Reading the advertised labels is diagnostic only. The unabridged prompt
  // goes to the same text node even if other words or cues are unrecognized.
  function token(word) {
    if (Object.hasOwn(spec.words, word)) return {noun:true, id:spec.words[word], word}
    if (Object.hasOwn(spec.sky, word)) return {noun:false, id:spec.sky[word], word}
    return null
  }
  const names = spec.names.map(([a,b,n],j) => [token(a), token(b), n, spec.phraseCues?.[j]])
  const loc = new Map(spec.locations)
  const same = (a,b) => b && a.noun === b.noun && a.id === b.id
  function diagnosis(phrase, n) {
    const tokens = [], ignored = []
    for (const w of phrase.split(' ')) {
      const t = token(w)
      if (t) tokens.push(t)
      else if ((w === 'air' || w === 'hot') && /\bhot air balloons?\b/.test(phrase)) continue
      else if (!/^(a|an|the|of|at|with|in|by|on|against|to|from|above|near|beside|up)$/.test(w)) ignored.push(w)
    }
    const merged = []
    for (let i = 0; i < tokens.length; i++) {
      const m = names.find(([a,b]) => same(a,tokens[i]) && same(b,tokens[i+1]))
      if (!m) merged.push(tokens[i])
      else {
        merged.push({noun:true, id:m[2], word:tokens[i].word+' '+tokens[i+1].word})
        if (m[3] !== undefined) merged.push({noun:false,id:m[3],word:tokens[i].word})
        i++
      }
    }
    for (let i = merged.length-1; i > 0; i--) {
      const t = merged[i]
      if (t.noun && merged[i-1].noun && loc.has(t.id)) {
        t.noun = false
        t.id = loc.get(t.id)
      }
    }
    const actor = i => merged[i]?.noun && spec.actorFirst.includes(merged[i].id)
    const cueAt = i => merged[i]?.noun === false
    for (let i = merged.length-1; i>=0; i--) {
      const t = merged[i]
      if (t.noun && loc.has(t.id) && (actor(i+1) || (cueAt(i+1)&&actor(i+2)) || (actor(i-2)&&cueAt(i-1)))) {
        t.noun=false
        t.id=loc.get(t.id)
      }
    }
    for (let i=merged.length-2; i>=0; i--) {
      if (!cueAt(i)) continue
      const j=cueAt(i+1) ? i+1 : i+2
      if(!cueAt(j)) continue
      const x=merged[i].id, y=merged[j].id
      const combo=spec.combinations.find(([a,b])=>x===a && y===b || y===a && x===b)
      if (combo) { merged[i].id=combo[2]; merged[i].also=merged[j] }
    }
    const noun = merged.find(t => t.noun), attr = merged.find(t => !t.noun)
    if (!noun) return null
    for (const t of merged) if (t !== noun && t !== attr && t !== attr?.also) ignored.push(t.word)
    const cue = attr ? spec.atmospheres[attr.id] : null
    const {styles, changes, scenery, forms, fallback} = spec.summaries[noun.id]
    const supported = Object.entries(forms).filter(([name]) => !fallback[name]).map(([name,t]) => t === name ? t : t+' ('+name+')')
    const approximate = Object.keys(forms).filter(name=>fallback[name]).map(name => name+' → '+fallback[name])
    const environment = scenery.filter(c=>!fallback[c]).map(c => forms[c]).filter(Boolean)
    let effect = ''
    if (cue && fallback[cue]) effect = ' (closest available cue is '+fallback[cue]+')'
    else if (cue && !Object.hasOwn(changes, cue)) effect = ' (ignored for this subject)'
    else if (cue) {
      const styled = changes[cue] & (1 << (n & 31))
      if (scenery.includes(cue)) effect = styled ? ' (changes style and resamples scenery)' : ' (resamples scenery)'
      else effect = styled ? ' (changes style)' : ' (same style for this seed)'
    }
    const fields = ['Subject · '+spec.display[noun.id], 'Cue · '+(cue || 'none')+effect]
    if (ignored.length) fields.push('Unused · '+ignored.join(', '))
    if (spec.fixture && noun.id >= spec.parent) fields.push('Synthetic test label')
    const support = styles+' trained style'+(styles === 1 ? '' : 's')+' · '+
      (supported.length ? 'Supported cues · '+supported.join(', ') : 'No supported cues')+
      (environment.length ? '\nScenery cues · '+environment.join(', ') : '')+
      (approximate.length ? '\nApproximate cues · '+approximate.join(', ') : '')
    return {message:fields.join('     /     '), support, id:noun.id}
  }
  function step(i) {
    stages[i].checked = true
    $('step').textContent = String(i).padStart(2,'0')+' / 16'
  }
  function pause() {
    clearTimeout(timer)
    timer = 0
    $('replay').textContent = 'Replay'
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
  const cancelPreview = bindLivePreview([prompt,seed], () => go(true), pause, live => {
    hint.classList.remove('bad')
    hint.textContent = live ? 'Updating preview…' : 'Live preview is off. Press Enter or Generate to apply edits.'
  }, 230)
  function go(preview = false) {
    cancelPreview()
    const phrase = prompt.value.toLowerCase().replace(/[^a-z]+/g,' ').trim()
    const n = Number(seed.value)
    if (!/^\d{1,10}$/.test(seed.value) || n > 4294967295) return alert('Use a whole seed from 0 to 4294967295. The displayed line is unchanged.', true)
    const diag = diagnosis(phrase, n)
    if (!diag) {
      pause()
      return alert('No supported subject. Choose a label below. The displayed line is unchanged.', true)
    }
    pause()
    raw.checked = false
    step(16)
    const text = phrase+'|'+tape(n)+'.'
    if (line.data !== text) line.data = text
    art.scrollTop = art.scrollLeft = 0
    art.setAttribute('aria-label', phrase+', seed '+n)
    if (!preview) {
      prompt.value = phrase
      seed.value = String(n)
    }
    $('current').textContent = phrase
    $('currentSeed').textContent = 'Seed '+n
    $('count').textContent = text.length.toLocaleString('en-US')+' characters'
    $('save').href = 'data:text/plain;charset=utf-8,'+encodeURIComponent(text)
    $('copy').textContent = 'Copy line'
    for (const button of list) {
      const [p,v] = spec.examples[Number(button.dataset.choice)]
      button.setAttribute('aria-pressed', String(p === phrase && n === v))
    }
    for (const button of subjects) button.setAttribute('aria-pressed', String(+button.dataset.subject === diag.id))
    alert(diag.message, false, diag.support)
  }
  $('editor').addEventListener('submit', e => {e.preventDefault();go()})
  for (const [id,d] of [['prev',-1],['next',1]]) {
    $(id).onclick = () => {seed.value = String((Number(seed.value)+d)>>>0);go()}
  }
  for (const btn of list) btn.onclick = () => {
    const [p,n] = spec.examples[Number(btn.dataset.choice)]
    prompt.value = p
    seed.value = String(n)
    go()
  }
  // Search filters labels only. It never changes the current prompt or shapes previews.
  const labels = spec.display.map(t => [t.toLowerCase()])
  for (const [w,i] of Object.entries(spec.words)) labels[i].push(w)
  for (const [a,b,i] of spec.names) labels[i].push(a+' '+b)
  $('filter').oninput = () => {
    const term = $('filter').value.toLowerCase().trim().replace(/\s+/g, ' ')
    let count = 0
    for (const btn of subjects) {
      btn.hidden = !labels[+btn.dataset.subject].some(t => t.includes(term))
      if (!btn.hidden) count++
    }
    $('matches').textContent = count ? count+' label'+(count === 1 ? '' : 's') : 'No matches'
    document.querySelector('.choices').scrollTop = 0
  }
  for (const btn of subjects) btn.onclick = () => {
    prompt.value = spec.prompts[Number(btn.dataset.subject)]
    go()
  }
  for (const [i,item] of stages.entries()) item.onchange = () => {pause();step(i)}
  raw.onchange = () => {pause();art.scrollTop = art.scrollLeft = 0}
  $('replay').onclick = () => {
    if (timer) return pause()
    raw.checked = false
    $('replay').textContent = 'Pause'
    let i = 0
    function tick() {
      step(i++)
      if (i <= 16) timer = setTimeout(tick,220)
      else pause()
    }
    tick()
  }
  $('copy').onclick = async () => {
    try {
      await navigator.clipboard.writeText(line.data)
      $('copy').textContent = 'Copied'
    } catch {
      pause()
      raw.checked = true
      const range = new Range()
      range.selectNodeContents(art)
      const selection = window.getSelection()
      selection.removeAllRanges()
      selection.addRange(range)
      alert('The full line is selected. Press Ctrl+C or Command+C to copy it.')
    }
  }
  go()
})()
