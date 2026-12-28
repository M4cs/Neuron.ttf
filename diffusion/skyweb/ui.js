const $ = id => document.getElementById(id)
const all = selector => Array.from(document.querySelectorAll(selector))
const art=$('art'), stage=$('stage'), viewer=$('viewer'), play=$('play')

const promptField=$('prompt'),note=$('readout')
const dictionary=$('dictionary'),search=$('search'),results=$('results')
const examples=all('.example'),ticks=all('[data-step]'),entries=all('.entry')
const selects=all('[data-choice]'),fields=['layout','coarse','fine']
const locks=all('[data-lock]'),shuffles=all('[data-shuffle]')
const captions=entries.map(e=>e.querySelector('button').dataset.phrase)
const known=new Map(captions.map((s,i)=>[s,vocabulary[i]]))
const phrases=new Map(captions.map((s,i)=>[vocabulary[i].join('\t'),s]))
const tidy=s=>s.toLowerCase().trim().replace(/\s+/g,' ')
const fromSeed=s=>/^\d{1,9}$/.test(s)?Number(s):NaN
const start={prompt:promptField.value,layout:0,coarse:0,fine:0}
let current={...start},step=16,running=false,literal=false,ready=false,clock=0,toastTimer
function toast(s){
  clearTimeout(toastTimer)
  $('toast').textContent=s
  $('toast').hidden=false
  toastTimer=setTimeout(()=>{$('toast').hidden=true},3000)
}

function valid(showError=false){
 const prompt=promptField.value
 const choice=known.get(prompt)
 const values={prompt}
 for(const id of fields)values[id]=fromSeed($(id).value)
 const bad=fields.find(key=>Number.isNaN(values[key])||(key==='layout'&&values[key]>7))
 const correction=!choice&&known.has(tidy(prompt))
 $('clean').hidden=!correction
 let text='Actions set framing. Only scenery appears.'
 if(correction)text='Use lowercase words and single spaces.'
 else if(!choice)text='Choose an exact caption from the guide.'
 else if(bad)text='Enter a seed from 0 to 999999999.'
 else if(Object.keys(values).some(k=>values[k]!==current[k]))text='Press Enter or Generate to apply your edits.'
 if(choice)for(const e of selects)e.value=choice[+e.dataset.choice]
 note.classList.toggle('invalid',showError&&(!choice||!!bad))
 note.textContent=text
 promptField.setAttribute('aria-invalid',String(!choice&&showError))
 for(const id of fields)$(id).setAttribute('aria-invalid',String(bad===id&&showError))
 if(showError&&(!choice||bad))(!choice?promptField:$(bad)).focus({preventScroll:true})
 return !choice||bad?null:values
}
function urlFor(){
 const u=new URL(location.href)
 const params={input:current.prompt,layout:current.layout,coarse:current.coarse,fine:current.fine,step}
 const keep=locks.filter(e=>e.getAttribute('aria-pressed')==='true').map(e=>e.dataset.lock)
 if(keep.length)params.keep=keep.join(',')
 u.hash=new URLSearchParams(params).toString()
 return u
}
function syncAddress(){
  try{history.replaceState(null,'',urlFor())}catch{}
}
function notifyFrame(){
  $('narrate').textContent=literal?'Showing '+art.textContent.length+' characters of source text.':
    'Step '+step+' of 16. '+current.prompt+'.'
}
function frame(n,quiet=false){
  step=Math.min(16,Math.max(0,n))
  art.style.setProperty('--pass',String(step))
  if(!literal)art.setAttribute('aria-label',current.prompt+' · Step '+step+' of 16')
  for(const t of ticks)t.setAttribute('aria-pressed',String(+t.dataset.step===step))
  $('prev').disabled=step===0
  $('next').disabled=step===16
  const label=running?'Pause':step===16?'Replay':'Play'
  play.classList.toggle('playing',running)
  play.classList.toggle('resume',!running&&step<16)
  play.querySelector('b').textContent=label
  play.setAttribute('aria-label',label+(step===16&&!running?' all sixteen steps':''))
  $('status').textContent=(step===0?'Hidden':step===8?'Preview':step===16?'Final':step<8?'Coarse':'Fine')+' · '+step+' / 16'
  $('compare').setAttribute('aria-label',step===8?'Compare with the final scene':'Compare with the coarse preview')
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
  frame(step===16?0:step)
  const advance=()=>{
    if(!running)return
    if(step>=15){halt();frame(16);return}
    frame(step+1,true)
    clock=setTimeout(advance,310)
  }
  clock=setTimeout(advance,310)
}

function update(values,n=16,sync=true){
 halt();setLiteral(false)
 current=values
 promptField.value=values.prompt
 for(const id of fields)$(id).value=String(values[id])
 const newLine=lineFor(values)
 if(art.textContent!==newLine)art.textContent=newLine
 for(const e of examples)e.setAttribute('aria-pressed',String(e.dataset.prompt===current.prompt))
 valid()
 frame(n,!sync)
 if(sync&&matchMedia('(max-width: 760px)').matches&&stage.getBoundingClientRect().top<0){
   viewer.scrollIntoView({block:'start',behavior:'instant'})
 }
}
function submit(){
 const x=valid(true)
 if(x)update(x)
}
function locked(key){
 return locks.find(e=>e.dataset.lock===key).getAttribute('aria-pressed')==='true'
}
function applyLocks(){
 for(const e of shuffles)e.disabled=locked(e.dataset.shuffle)
 $('shuffle').disabled=fields.every(locked)
}
function shuffle(which=null){
 const x=valid(true)
 if(!x)return
 const buf=new Uint32Array(1)
 for(const id of fields){
   if((which&&which!==id)||locked(id))continue
   const limit=id==='layout'?8:1000000000
   do{crypto.getRandomValues(buf)}while(buf[0]>=4000000000||buf[0]%limit===x[id])
   x[id]=buf[0]%limit
 }
 update(x)
}
function choose(prompt){
 if(dictionary.open)dictionary.close()
 promptField.value=prompt
 submit()
}
function matchFilter(){
 const words=tidy(search.value).split(' ').filter(w=>!['by','the','in','at',''].includes(w))
 let shown=0
 for(let j=0;j<entries.length;j++){
  const visible=words.every(w=>captions[j].includes(w))
  entries[j].hidden=!visible
  if(visible)shown++
 }
 results.scrollTop=0
 $('total').textContent=shown?shown+' of '+entries.length+' captions':'Try a shorter search.'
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
 const query=new URLSearchParams(location.hash.slice(1))
 if(!initial&&!['input',...fields,'step','keep'].some(key=>query.has(key)))return
 const prompt=query.has('input')?query.get('input'):start.prompt
 const x={prompt}
 const old=query.has('seed')?fromSeed(query.get('seed')):0
 for(const id of fields)x[id]=query.has(id)?fromSeed(query.get(id)):id==='layout'?old%8:old
 const stepValue=query.get('step'),n=/^(?:[0-9]|1[0-6])$/.test(stepValue)?Number(stepValue):16
 const keep=(query.get('keep')||'').split(',')
 for(const e of locks)e.setAttribute('aria-pressed',String(keep.includes(e.dataset.lock)))
 applyLocks()
 if(!known.has(prompt)||fields.some(key=>Number.isNaN(x[key]))||x.layout>7){
   update(start,16,false)
   toast('Unsupported settings. Showing the starting scene.')
   return
 }
 update(x,n,false)
}
async function fullscreen(){
  if(!document.fullscreenEnabled)return
  try{
    if(document.fullscreenElement)await document.exitFullscreen()
    else await viewer.requestFullscreen()
  }catch{toast('Fullscreen is unavailable here.')}
}

$('editor').addEventListener('submit',e=>{e.preventDefault();submit()})
for(const el of [promptField,$('coarse'),$('fine')])el.addEventListener('input',()=>{halt();frame(step,true);valid()})
promptField.addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.shiftKey&&!e.isComposing){e.preventDefault();submit()}})
$('layout').addEventListener('change',submit)
for(const id of ['coarse','fine'])$(id).addEventListener('keydown',e=>{
 if(!['ArrowUp','ArrowDown'].includes(e.key))return
 e.preventDefault()
 const old=fromSeed($(id).value)
 $(id).value=String(Math.max(0,Math.min(999999999,(Number.isNaN(old)?0:old)+(e.key==='ArrowUp'?1:-1))))
 submit()
})
$('shuffle').addEventListener('click',()=>shuffle())
for(const e of shuffles)e.addEventListener('click',()=>shuffle(e.dataset.shuffle))
for(const e of locks)e.addEventListener('click',()=>{
 e.setAttribute('aria-pressed',String(!locked(e.dataset.lock)))
 applyLocks()
 syncAddress()
})
$('reset').addEventListener('click',()=>{
 for(const e of locks)e.setAttribute('aria-pressed','false')
 applyLocks()
 update({...start})
})
for(const e of selects)e.addEventListener('change',()=>{
 choose(phrases.get(selects.map(q=>q.value).join('\t')))
})
$('compare').addEventListener('click',()=>scrub(step===8?16:8))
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
  dictionary.showModal();search.value='';matchFilter();search.focus({preventScroll:true})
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
  if(known.has(exact))choose(exact)
  else results.querySelector('.entry:not([hidden]) button')?.click()
})
$('clean').addEventListener('click',()=>{promptField.value=tidy(promptField.value);submit()})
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
  e.preventDefault();scrub(e.key==='Home'?0:16)
 }
})
document.addEventListener('visibilitychange',()=>{if(document.hidden&&running){halt();frame(step)}})
window.addEventListener('hashchange',()=>restore())

async function openFont(){
 const face='128px Sky'
 $('loader').hidden=document.fonts.check(face,'Aa')
 try{
   const faces=await document.fonts.load(face,'Aa')
   if(!faces.length)throw Error('Font is unavailable')
   await document.fonts.ready
   ready=true;play.disabled=false
   $('loader').hidden=true
   notifyFrame()
 }catch{
   $('loader').hidden=false
   $('loader').textContent='The font could not load here. Choose Text to inspect the input.'
 }finally{
   stage.setAttribute('aria-busy','false')
 }
}
restore(true)
openFont()
