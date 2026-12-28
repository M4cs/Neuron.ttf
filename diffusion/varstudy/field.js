'use strict'
// Only an input editor. No image data, learned features, rendering or model routing here.
const $=id=>document.getElementById(id), spec=JSON.parse($('spec').textContent)
const node=$('art').firstChild, input=$('prompt'), seed=$('seed'), stage=$('stage')
const names=new Map(), places=new Map(), cards=spec.subjects
const tidy=v=>v.toLowerCase().replace(/[^a-z]+/g,' ').trim()
const bare=v=>v.replace(/^(?:an?|the) /,'')
cards.forEach(([caption,kind,forms],i)=>forms.forEach(f=>names.set(f.slice(2),i)))
spec.places.forEach(([caption,forms],i)=>forms.forEach(f=>places.set(f,i)))
function valid(text) {
 const w=bare(text).split(' ')
 for(let j=w.length;j>0;--j){
   const i=names.get(w.slice(0,j).join(' '))
   if(i!==undefined&&(j===w.length||places.has(w.slice(j).join(' '))))return i
 }
 return -1
}
// Mirrors lexical slots only for the explanatory text under the editor.
// The complete sentence goes into the font even if this panel has no match.
const words=spec.loose
const mapping=new Map((words?.combine||[]).map(([n,a,c,h])=>[[n,a,c].join(','),h]))
const maxWords=words?Object.keys(words.lex).reduce((n,k)=>Math.max(n,k.split(' ').length),1):0
const filler=new Set('a an the and then that this i me my its his her which want please see show make generate draw put give can you could would picture of on in it as with to is at through by from across under above along down up next during for there having do be over some like around near being looking look to between into by beside sitting using little with wearing'.split(' '))
function describe(text){
 let relation=-1,other=-1,objectHue=-1,right=false,quantity=1,implied=false
 const binding=words.binding
 const eligible=i=>i>=words.first&&i<words.first+words.count
 const terms=[]
 const t=text.split(' '), slots=[-1,-1,-1,-1,-1],used=[],ignored=[],approx=[]
 for(let j=0;j<t.length;){
    let term,v,k
    for(k=Math.min(maxWords,t.length-j);k;k--){
       term=t.slice(j,j+k).join(' ')
       if(Object.hasOwn(words.lex,term)){v=words.lex[term];break}
    }
    if(!v){if(!filler.has(t[j]))ignored.push(t[j]);j++;continue}
    terms.push([term,v]);j+=k
 }
 let after=null
 for(let j=terms.length-1;j>=0;--j){
    let v=terms[j][1]
    if(v[6]>=0&&!eligible(after?.[0]))v=terms[j][1]=[v[6],-1,-1,-1,-1]
    if(binding?.adjacent&&eligible(v[0])&&eligible(after?.[0])){
       terms.splice(j+1,0,['',[-1,-1,-1,-1,-1,0]])
       after=null
    }else after=v
 }
 for(const [term,v] of terms){
    if(v[7]>=2){if(quantity===1)quantity=v[7];continue}
    const old=slots.slice()
    const rel=(v[5]??-1)
    if(binding&&rel===words.relations.length)right=true
    if(right&&v[2]>=0&&objectHue<0)objectHue=v[2]
    if(rel>=0){if(relation<0)relation=rel}
    else if(relation>=0&&other<0&&v[0]>=0)other=v[0]
    for(let i=0;i<slots.length;i++)if(slots[i]<0&&v[i]>=0&&!(right&&i===2))slots[i]=v[i]
    if(old.some((q,i)=>q!==slots[i])){
       used.push([term,v]);if(['approx','typo'].includes(words.tags[term]))approx.push(term)
    }else if(!filler.has(term)&&rel<0&&!(v[0]>=0&&other===v[0])&&!(right&&v[2]>=0))ignored.push(term)
 }
 const [n,a,c,l,w]=slots, mix=mapping.get([n,a,c].join(','))
 if(binding?.implicit&&eligible(n)&&relation===words.relations.length&&other<0&&binding.implicit[a]>=0){
    other=words.first+binding.implicit[a];implied=true
 }
 if(binding?.amounts&&eligible(n)&&quantity===2&&a<0&&relation<0){other=n;relation=0}
 const relationName=eligible(n)&&eligible(other)&&relation>=0?words.relations[relation]:null
 const noun=n-words.first
 const pose=eligible(n)&&a>=0?(words.groups?words.bodyTable[words.groups[noun]][a]:words.motion[a]):-1
 const role=eligible(n)&&eligible(other)&&a>=0&&binding&&relation===words.relations.length&&!binding.keep[a].includes(other-words.first)?binding.poses[binding.group[noun]][a]:-1
 const vehicle=binding?.vehicles&&a===binding.ride?binding.vehicles[other-words.first]:undefined
 const driven=eligible(n)&&vehicle!==undefined?words.bodyTable[words.groups[noun]][vehicle]:pose
 const subjectId=role>=0?role:relationName?relationName.index:driven
 const attached=subjectId>=0
 const id=attached?subjectId:(mix??(n>=0?n:words.empty))
 const [actor,act,ink,home]=spec.semantic[id]
 const world=w<0?home:w
 const location=l<0?world:words.relamp[l][world]
 const [setting,light]=spec.settings[location]
 const hue=words.colors[c]
 const matched=attached||actor!=='scene'||w>=0||a>=0||l>=0
 if(!matched)return {matched:false,summary:'No subject, action or setting recognized. Try one concrete noun or search below.'}
 if(vehicle!==undefined&&objectHue>=0)ignored.push('vehicle color')
 if(a>=0&&(!relationName&&act!==words.actions[vehicle??a]||actor==='scene'&&!attached))ignored.push(words.actions[a])
 if(!attached&&c>=0&&mix!==undefined&&hue!==ink)ignored.push(hue)
 const tint=c>=0&&(mix===undefined||attached)&&words.colorsEnabled&&(actor!=='scene'||attached)?hue+' ':''
 const label=i=>bare(cards[i][0])
 const action=role>=0?act:({cycling:'riding a bicycle',riding:'riding a motorcycle',driving:'driving a car'})[act]||act
 const obj=(quantity>1?quantity+' × ':'')+(objectHue>=0?words.colors[objectHue]+' ':'')+(other>=0?label(other):'')+(implied?' (default)':'')
 if(quantity>1&&role<0&&!(quantity===2&&a<0&&other===n))ignored.push('count')
 const subject=attached?tint+label(n)+' '+(role>=0?action+' '+obj:relationName?relationName.name+' '+label(other):action):actor==='scene'?'Background':tint+label(id)
 if(attached&&!relationName&&!spec.anatomy.includes(noun))approx.push('generic pose')
 if(relationName&&c>=0)approx.push('shared color')
 if(!attached&&relation>=0&&other>=0&&!eligible(n))ignored.push(label(other))
 if(l>=0&&words.lights[l]!==light)ignored.push(words.lights[l])
 const extra=approx.length?' · Approximate matches — '+approx.slice(0,4).join(', '):''
 const missing=ignored.length?' · No separate effect — '+Array.from(new Set(ignored)).slice(0,9).join(', '):''
 return {matched:true,summary:subject+' · '+setting+' · '+light+extra+missing}
}
function tape(s){
 const digits='ABCDEFGHIJKLMNOPQRSTUVWXYZ234567'
 let x=s^0xa5366b4d,out=''
 for(let i=0;i<(2*(spec.sites||1536)+5);++i){x^=x<<13;x^=x>>>17;x^=x<<5;if(i>=4)out+=digits[i===4?s&31:x>>>27]}
 return out
}
function tell(text,bad=false){$('hint').textContent=text;$('hint').classList.toggle('bad',bad)}
const total=spec.steps||8
let timer=null, mode=false, promptNow=tidy(input.value),seedNow=+seed.value
const step=v=>{stage.value=v;$('step').textContent=v+' / '+total;$('art').style.setProperty('--play',v)}
function stop(){clearInterval(timer);timer=null;$('replay').textContent='▶ Replay'}
function reveal(literal){
 mode=literal;$('art').classList.toggle('plain',mode)
 $('toggle').setAttribute('aria-pressed',String(mode));$('toggle').textContent=mode?'Use font':'Show text'
 $('status').textContent='Seed '+seedNow+' · '+node.length.toLocaleString()+' characters'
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
const cancelPreview=bindLivePreview([input,seed],()=>generate(true),stop,
 live=>tell(live?'Updating preview…':'Live preview is off. Press Enter or Generate to apply edits.'),275)
function generate(preview=false){
 cancelPreview()
 const p=tidy(input.value),s=seed.value.trim(),id=valid(p)
 if(!p){tell('Type a subject or a place.',true);return}
 if(!words&&id===-1){tell('Unsupported wording. The previous image is still shown. Pick a phrase from the index.',true);return}
 if(!/^\d{1,7}$/.test(s)){tell('Choose a seed from 0 to 9,999,999.',true);return}
 if(preview===true&&words){
   const info=describe(p)
   if(!info.matched){tell(info.summary+' The previous image is still shown.',true);return}
 }
 stop();promptNow=p;seedNow=Number(s)
 const nextLine=p+'|'+tape(seedNow)+'.'
 if(node.data!==nextLine)node.data=nextLine
 $('sentence').textContent=p;step(total);reveal(false)
 if(words){const q=describe(p);tell(q.summary,!q.matched);$('screen').classList.toggle('unmatched',!q.matched);return}
 tell(cards[id][1]==='actions'?'Character action · Try another seed for a new pose.':'Single subject or place · Seeds change the surroundings and local details.')
}
const pick=(p,s=seed.value)=>{input.value=p;seed.value=s;generate()}
$('run').onclick=()=>generate()
input.onkeydown=e=>{if(e.key==='Enter'&&!e.isComposing){e.preventDefault();generate()}}
seed.onkeydown=e=>{if(e.key==='Enter'&&!e.isComposing)generate()}
$('next').onclick=()=>{seed.value=(+seed.value+1)%10000000;generate()}
$('toggle').onclick=()=>reveal(!mode)
$('copy').onclick=async()=>{
 try{await navigator.clipboard.writeText(node.data);$('copy').textContent='Copied';setTimeout(()=>$('copy').textContent='Copy',1100)}
 catch{reveal(true);const sel=window.getSelection();sel.selectAllChildren($('art'));tell('The full input is selected. Copy it with your keyboard.')}
}
$('replay').onclick=()=>{
 if(timer){stop();return}
 reveal(false);step(0);$('replay').textContent='Ⅱ Pause'
 timer=setInterval(()=>{step(+stage.value+1);if(+stage.value>=total)stop()},230)
}
stage.oninput=()=>{stop();reveal(false);step(+stage.value)}
function button(s,action,title){
 const b=document.createElement('button');b.textContent=s;b.onclick=action;b.title=title||s;return b
}
const titles=spec.titles||['Piano','Drive','Fish','Red panda','Whale','Guitar','Rocket','Butterfly','Penguin','Ride','Wings','Duck']
spec.examples.forEach(([p,s],j)=>$('examples').append(button(titles[j]||p,()=>pick(p,s),p)))
const hidden=new Set(spec.privateKeys||[])
const visibleCards=cards.filter((c,i)=>!hidden.has(i))
const group=$('group'), place=$('place'), search=$('search'),list=$('list')
for(const k of [...new Set(cards.map(c=>c[1]))].sort())group.add(new Option(k[0].toUpperCase()+k.slice(1),k))
spec.places.forEach(([p],i)=>place.add(new Option(p,p)))
let active=visibleCards
let verb=''
function chooseVerb(v){
 verb=v
 for(const el of $('verbs').children)el.classList.toggle('active',el.dataset.action===v)
 update()
}
if(words?.binding){
 const set=$('compose')
 set.hidden=false
 const who=$('who'),doing=$('doing'),thing=$('thing')
 const list=cards.slice(words.first,words.first+words.count).map((v,i)=>({name:bare(v[0]),id:i})).sort((a,b)=>a.name.localeCompare(b.name))
 const art=s=>(/^[aeiou]/i.test(s)?'an ':'a ')+s
 for(const s of list){
    who.add(new Option(s.name,s.name));thing.add(new Option(s.name,s.name))
 }
 for(const a of words.binding.actions)doing.add(new Option(a,a))
 who.value='wizard';doing.value='eating';thing.value='blackberry'
 function phrase(){
    const item=thing.value
    const s=art(who.value)+' '+doing.value+' '+(item==='orange'?'an orange':art(item))
    pick(s+(place.value?' '+place.value:''))
 }
 $('composeRun').onclick=phrase
 for(const el of [who,thing,doing])el.onchange=phrase
}
if(spec.motions){
 for(const a of ['',...spec.motions]){
   const b=button(a||'Any action',()=>chooseVerb(a))
   b.dataset.action=a;$('verbs').append(b)
 }
}
function select(c){
 const act=verb==='cycling'?'riding a bicycle':verb==='riding'?'riding a motorcycle':verb==='driving'?'driving a car':verb
 pick(c[0]+(act?' '+act:'')+(place.value?' '+place.value:''))
 if(innerWidth<861)$('screen').scrollIntoView({block:'center'})
}
function update(){
 const q=tidy(search.value)
 active=visibleCards.filter(([p,k,f])=>(!verb||!['actions','places'].includes(k))&&(!group.value||group.value===k)&&(!q||f.some(v=>v.includes(q))))
 $('count').textContent=active.length.toLocaleString()+' entries'
 list.replaceChildren()
 const frag=document.createDocumentFragment()
 for(const c of active){
    const title=bare(c[0]),v=c[2].find(s=>s.includes(q))
    frag.append(button(q&&!c[0].includes(q)&&v?title+' · '+bare(v):title,()=>select(c),c[2].slice(0,9).join(' / ')))
 }
 if(!active.length)frag.append('No matching entries. Try a shorter spelling or another category.')
 list.append(frag);list.scrollTop=0
}
group.onchange=search.oninput=update
$('surprise').onclick=()=>{const pool=active.length?active:visibleCards;select(pool[Math.floor(Math.random()*pool.length)])}
$('all').onclick=()=>{search.focus();$('index').scrollIntoView({block:'center'})}
update();generate()
