// Controls, exact-spelling validation, deterministic text and PLAY only.
// The output is one persistent pre. No image or model values are read here.
const $ = id => document.getElementById(id)
const all = selector => Array.from(document.querySelectorAll(selector))
const art=$('art'), stage=$('stage'), viewer=$('viewer'), play=$('play')
const modes=all('input[name="resolution"]')
const resolution=()=>modes.find(e=>e.checked).value
const loading=$('loader').innerHTML
const promptField=$('prompt'), seedField=$('seed'), note=$('readout')
const dictionary=$('dictionary'), search=$('search'), results=$('results')
const structural=document.body.dataset.structural==='true'
const examples=all('.example'), ticks=all('[data-step]'), entries=all('.entry')
const accepted=new Map(),featured=new Map(),picks=all('[data-prop]'),tabs=all('[data-tab]')
let section='scene'
const guideHelp=$('guideHelp').textContent
const tidy=s=>s.toLowerCase().trim().replace(/\s+/g,' ')
const fromSeed=s=>/^\d{1,9}$/.test(s)?Number(s):NaN
const message='9,568 combinations. Mix the controls below.'
const start={prompt:promptField.value,seed:fromSeed(seedField.value)}
let current={...start}, step=8, running=false, literal=false, ready=false, clock=0, toastTimer
for(const e of entries){
  if(e.dataset.kind!=='scene')continue
  const target=e.dataset.canonical
  if(grammar)featured.set(grammar.parse(target).key,target)
  const spellings=Array.from(e.querySelectorAll('[data-phrase]'),b=>b.dataset.phrase)
  for(const spelling of spellings){
    const choices=[spelling,spelling.replace(/^a /,''),spelling.replace(/^a /,'the ')]
    for(const form of choices)accepted.set(form,{target,alias:target!==spelling,held:e.hasAttribute('data-held')})
  }
}
function lookup(words){
  if(!grammar)return accepted.get(words)
  const parts=grammar.parse(words)
  if(!parts)return null
  return {parts,target:featured.get(parts.key)||null,alias:false,held:withheld(held,parts.subject,parts.place)}
}
function options(kind,choices,preferred){
  const picker=$('pick-'+kind)
  if(picker.dataset.options!==choices.join('/')){
    picker.replaceChildren(...choices.map(name=>new Option(optionLabel(name),name)))
    picker.dataset.options=choices.join('/')
  }
  picker.disabled=choices.length===1
  picker.value=choices.includes(preferred)?preferred:(kind==='light'&&preferred==='dawn'&&choices.includes('daylight')?'daylight':choices[0])
}
function refine(values){
  options('color',grammar.colors(values.actor,values.action),values.color)
  options('light',grammar.allowed(values.setting,'light'),values.light)
  options('view',grammar.allowed(values.setting,'view'),values.view)
}
function updatePicks(details){
  if(!details)return
  const {actor,action,color}=details.subject,{setting,light,view}=details.place
  refine({actor,action,color,setting,light,view})
  for(const el of picks){
    const prop=el.dataset.prop
    el.value=String((prop in details.subject?details.subject[prop]:details.place[prop])??'')
  }
}
function toast(s){
  clearTimeout(toastTimer)
  $('toast').textContent=s
  $('toast').hidden=false
  toastTimer=setTimeout(()=>{$('toast').hidden=true},3000)
}
function valid(showError=false){
  const words=promptField.value,seed=fromSeed(seedField.value)
  const match=lookup(words),badSeed=Number.isNaN(seed)
  const correction=!match&&lookup(tidy(words))
  $('clean').hidden=!correction
  if(match)updatePicks(match.parts)
  const problem=badSeed||!match
  let text=message
  if(correction)text='The font needs lowercase words and single spaces.'
  else if(!match)text=words?(grammar?'Try the prompt guide or choose the scene controls.':'That phrase is outside this font. Choose one from All prompts.'):'Choose a prompt or type an exact phrase.'
  else if(badSeed)text='Use a seed from 0 to 999999999.'
  else if(match.alias)text='Also recognized as “'+match.target+'”.'
  else if(words!==current.prompt||seed!==current.seed)text='Press Enter or Generate to use these settings.'
  else if(match.parts.subject.actor==='scene')text='Landscape only. The action sets the scene.'
  else if(match.held)text='Held-out scene'
  else if(current.prompt===start.prompt)text=message
  else text='Choose another seed to vary this scene.'
  note.classList.toggle('invalid',problem&&showError)
  note.classList.toggle('held',text==='Held-out scene')
  note.textContent=text
  if(note.classList.contains('held')){
    const hint=document.createElement('a')
    hint.href='#transfer'
    hint.addEventListener('click',()=>{$('transfer').open=true})
    hint.textContent='What was held out?'
    note.append(hint)
  }
  promptField.setAttribute('aria-invalid',String(!match&&showError))
  seedField.setAttribute('aria-invalid',String(badSeed&&showError))
  if(problem&&showError)(!match?promptField:seedField).focus({preventScroll:true})
  return problem?null:{prompt:words,seed}
}
function urlFor(){
  const u=new URL(location.href)
  u.hash=new URLSearchParams({input:current.prompt,seed:String(current.seed),step:String(step),width:resolution()}).toString()
  return u
}
function syncAddress(){
  try{history.replaceState(null,'',urlFor())}catch{}
}
function notifyFrame(){
  $('narrate').textContent=literal?'Showing '+art.textContent.length+' characters of source text.':
    'Step '+step+' of 8. '+current.prompt+'. Seed '+current.seed+'.'
}
function frame(n,quiet=false){
  step=Math.min(8,Math.max(0,n))
  art.style.setProperty('--pass',String(step))
  if(!literal)art.setAttribute('aria-label',current.prompt+' · Seed '+current.seed+' · Step '+step+' of 8')
  for(const t of ticks)t.setAttribute('aria-pressed',String(+t.dataset.step===step))
  $('prev').disabled=step===0
  $('next').disabled=step===8
  const label=running?'Pause':step===8?'Replay':'Play'
  play.classList.toggle('playing',running)
  play.classList.toggle('resume',!running&&step<8)
  play.querySelector('b').textContent=label
  play.setAttribute('aria-label',label+(step===8&&!running?' all eight steps':''))
  if(!quiet){syncAddress();notifyFrame()}
}
function halt(){
  clearTimeout(clock)
  running=false
}
function setLiteral(on){
  literal=on
  viewer.classList.toggle('literal',on)
  const switcher=$('reveal')
  const label=on?'Show the font image':'Show the exact source text'
  switcher.setAttribute('aria-pressed',String(on))
  switcher.setAttribute('aria-label',label)
  switcher.title=label+' (T)'
  art.tabIndex=on?0:-1
  if(on){
    art.removeAttribute('role')
    art.removeAttribute('aria-label')
    art.scrollTop=0
  }else{
    art.setAttribute('role','img')
    const selection=getSelection()
    if(selection&&selection.anchorNode&&art.contains(selection.anchorNode))selection.removeAllRanges()
  }
}
function scrub(n){
  halt()
  setLiteral(false)
  frame(n)
}
function toggle(){
  if(!ready)return
  if(running){halt();frame(step);return}
  setLiteral(false)
  running=true
  frame(step===8?0:step)
  const advance=()=>{
    if(!running)return
    if(step>=7){halt();frame(8);return}
    frame(step+1,true)
    clock=setTimeout(advance,465)
  }
  clock=setTimeout(advance,465)
}
function update(values,n=8,sync=true){
  halt()
  setLiteral(false)
  current=values
  promptField.value=current.prompt
  seedField.value=String(current.seed)
  const s=lineFor(current.prompt,current.seed,structural)
  if(art.textContent!==s)art.textContent=s
  const target=lookup(current.prompt).target
  const route=selection(current.seed)
  for(const e of all('[data-pose]'))e.setAttribute('aria-pressed',String(+e.dataset.pose===route.pose))
  for(const e of all('[data-landscape]'))e.setAttribute('aria-pressed',String(+e.dataset.landscape===route.landscape))
  for(const e of examples)e.setAttribute('aria-pressed',String(e.dataset.prompt===target))
  valid()
  frame(n,!sync)
  if(sync&&matchMedia('(max-width: 760px)').matches&&stage.getBoundingClientRect().top<0){
    viewer.scrollIntoView({block:'start',behavior:'instant'})
  }
}
function submit(){
  const pair=valid(true)
  if(pair)update(pair)
}
function shuffle(){
  const buf=new Uint32Array(1)
  let n
  do{crypto.getRandomValues(buf);n=buf[0]}while(n>=4000000000||n%1000000000===current.seed)
  seedField.value=String(n%1000000000)
  submit()
}
function setTab(name){
  section=name
  for(const el of tabs)el.setAttribute('aria-pressed',String(el.dataset.tab===name))
  $('guideHelp').textContent=section==='subject'?'Choose a subject phrase. The font supplies a default setting until you add one.':section==='setting'?'Choose a place, lighting and one of its available views.':guideHelp
  search.value=''
  matchFilter()
}
function matchFilter(){
  const words=tidy(search.value).split(' ').filter(w=>!['a','an','the',''].includes(w))
  let shown=0,total=0
  for(const e of entries){
    if(e.dataset.kind!==section){e.hidden=true;continue}
    total++
    const candidates=Array.from(e.querySelectorAll('[data-phrase],[data-suffix]'))
    const visible=candidates.some(b=>words.every(w=>(b.dataset.phrase||b.dataset.suffix).includes(w)))
    e.hidden=!visible
    if(visible)shown++
  }
  results.scrollTop=0
  $('total').textContent=shown?shown+' of '+total+' entries':'No match. Try a single word or clear your search.'
}
function choose(value){
  if(dictionary.open)dictionary.close()
  promptField.value=value
  if(Number.isNaN(fromSeed(seedField.value)))seedField.value=String(current.seed)
  submit()
}
async function copy(text,ok){
  try{
    if(!navigator.clipboard?.writeText)throw Error('Clipboard unavailable')
    await navigator.clipboard.writeText(text)
    toast(ok)
  }catch{
    const field=document.createElement('textarea')
    field.readOnly=true
    field.className='clip'
    field.value=text
    const recent=document.activeElement
    document.body.append(field);field.focus({preventScroll:true});field.select()
    let done=false
    try{done=document.execCommand('copy')}catch{}
    field.remove()
    recent?.focus({preventScroll:true})
    if(done)toast(ok)
    else if(text===art.textContent){
      halt();setLiteral(true);frame(step)
      const r=document.createRange();r.selectNodeContents(art)
      const s=getSelection();s.removeAllRanges();s.addRange(r)
      toast('Text is selected. Use your device’s Copy command.')
    }else{syncAddress();toast('Use the address bar to copy the scene link.')}
  }
}
function restore(initial=false){
  const args=new URLSearchParams(location.hash.slice(1))
  if(!initial&&!args.has('input')&&!args.has('seed')&&!args.has('step')&&!args.has('width'))return
  const mode=modes.find(e=>e.value===args.get('width'))
  if(mode&&!mode.checked){mode.checked=true;if(!initial)openFont()}
  const prompt=args.has('input')?args.get('input'):start.prompt
  const seed=args.has('seed')?fromSeed(args.get('seed')):start.seed
  const n=/^[0-8]$/.test(args.get('step'))?Number(args.get('step')):8
  if(!lookup(prompt)||Number.isNaN(seed)){
    update(start,8,false)
    promptField.value=prompt.slice(0,promptField.maxLength)
    if(Number.isNaN(seed))seedField.value=''
    valid(false)
    note.classList.add('invalid')
    toast('The link has unsupported settings. Showing the starting scene.')
    return
  }
  update({prompt,seed},n,false)
}
async function fullscreen(){
  if(!document.fullscreenEnabled)return
  try{
    if(document.fullscreenElement)await document.exitFullscreen()
    else await viewer.requestFullscreen()
  }catch{toast('Fullscreen is unavailable here.')}
}
$('editor').addEventListener('submit',e=>{e.preventDefault();submit()})
for(const el of [promptField,seedField])el.addEventListener('input',()=>{halt();frame(step,true);valid()})
promptField.addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.shiftKey&&!e.isComposing){e.preventDefault();submit()}})
seedField.addEventListener('keydown',e=>{
  if(!['ArrowUp','ArrowDown'].includes(e.key))return
  e.preventDefault()
  const value=fromSeed(seedField.value)
  seedField.value=String(Math.max(0,Math.min(999999999,(Number.isNaN(value)?0:value)+(e.key==='ArrowUp'?1:-1))))
  submit()
})
$('shuffle').addEventListener('click',shuffle)
for(const key of ['pose','landscape'])for(const button of all('[data-'+key+']')){
  button.addEventListener('click',()=>{
    const values=valid(true)
    if(!values)return
    const seed=selectSeed(values.seed,{[key]:+button.dataset[key]})
    update({...values,seed})
  })
}
$('initial').addEventListener('click',()=>update({...current,seed:0}))
for(const t of ticks)t.addEventListener('click',()=>scrub(+t.dataset.step))
$('prev').addEventListener('click',()=>scrub(step-1))
$('next').addEventListener('click',()=>scrub(step+1))
play.addEventListener('click',toggle)
$('reveal').addEventListener('click',()=>{halt();setLiteral(!literal);frame(step)})
$('expand').hidden=!document.fullscreenEnabled
$('expand').addEventListener('click',fullscreen)
document.addEventListener('fullscreenchange',()=>{
 const enlarged=!!document.fullscreenElement
 $('expand').setAttribute('aria-pressed',String(enlarged))
 $('expand').setAttribute('aria-label',enlarged?'Exit fullscreen':'Fullscreen')
 $('expand').title=(enlarged?'Exit fullscreen':'Fullscreen')+' (F)'
})
$('browse').addEventListener('click',()=>{
  halt();frame(step,true)
  dictionary.showModal();setTab('scene');search.focus({preventScroll:true})
})
$('close').addEventListener('click',()=>dictionary.close())
dictionary.addEventListener('click',e=>{
  const r=dictionary.getBoundingClientRect()
  if(e.target===dictionary&&(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom))dictionary.close()
})
search.addEventListener('input',matchFilter)
search.addEventListener('keydown',e=>{
  if(e.key!=='Enter'||e.isComposing)return
  e.preventDefault()
  const exact=search.value
  if(lookup(exact))choose(exact)
  else results.querySelector('.entry:not([hidden]) button')?.click()
})
$('clean').addEventListener('click',()=>{promptField.value=tidy(promptField.value);submit()})
for(const e of tabs)e.addEventListener('click',()=>setTab(e.dataset.tab))
if(grammar){
  const active=()=>grammar.parse(promptField.value)||grammar.parse(current.prompt)
  for(const e of all('[data-suffix]'))e.addEventListener('click',()=>choose(active().prefix+' '+e.dataset.suffix))
  for(const e of picks)e.addEventListener('change',()=>{
    refine(Object.fromEntries(picks.map(el=>[el.dataset.prop,el.value])))
    const next=Object.fromEntries(picks.map(el=>[el.dataset.prop,el.value]))
    choose(grammar.compose(next,active()))
  })
}
for(const e of all('[data-phrase]'))e.addEventListener('click',()=>choose(e.dataset.phrase))
for(const b of examples)b.addEventListener('click',()=>choose(b.dataset.prompt))
$('copy').addEventListener('click',()=>copy(art.textContent,'Complete line copied'))
$('share').addEventListener('click',()=>copy(urlFor().href,'Scene link copied'))
document.addEventListener('keydown',e=>{
 if(e.altKey||e.ctrlKey||e.metaKey||dictionary.open||e.defaultPrevented||e.target.closest('input,textarea,summary,a,select'))return
 if(e.key==='Escape'&&literal){scrub(step);return}
 if(e.key.toLowerCase()==='t'){$('reveal').click();return}
 if(e.key.toLowerCase()==='f'){fullscreen();return}
 if(literal)return
 if(e.key===' '&&!e.target.closest('button')){e.preventDefault();toggle();return}
 if(e.key==='ArrowLeft'||e.key==='ArrowRight'){
  e.preventDefault()
  const wasTick=e.target.hasAttribute('data-step')
  scrub(step+(e.key==='ArrowLeft'?-1:1))
  if(wasTick)ticks[step].focus({preventScroll:true})
 }
 if(viewer.contains(e.target)&&(e.key==='Home'||e.key==='End')){
  e.preventDefault();scrub(e.key==='Home'?0:8)
 }
})
document.addEventListener('visibilitychange',()=>{if(document.hidden&&running){halt();frame(step)}})
window.addEventListener('hashchange',()=>restore())
let loadId=0
async function openFont(){
 const id=++loadId
 const mode=modes.find(e=>e.checked)
 const face='128px Unified'+mode.value
 ready=false;play.disabled=true
 stage.setAttribute('aria-busy','true')
 $('loader').innerHTML=loading
 $('loader').querySelector('small').textContent=mode.dataset.size+' MB font'
 $('loader').hidden=document.fonts.check(face,'Aa')
 try{
   const faces=await document.fonts.load(face,'Aa')
   if(!faces.length)throw Error('Font is unavailable')
   await document.fonts.ready
   if(id!==loadId)return
   ready=true;play.disabled=false
   $('loader').hidden=true
   notifyFrame()
 }catch{
   if(id!==loadId)return
   $('loader').hidden=false
   $('loader').textContent='This font couldn’t load. Try the other resolution, or choose Text to inspect the input.'
 }finally{
   if(id===loadId)stage.setAttribute('aria-busy','false')
 }
}
for(const el of modes)el.addEventListener('change',()=>{
 halt()
 frame(step)
 openFont()
})
restore(true)
openFont()
