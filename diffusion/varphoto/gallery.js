'use strict';
(()=>{
const $=id=>document.getElementById(id);
const screen=$('art'), input=$('prompt'), seed=$('seed'), stage=$('stage'), hint=$('hint');
const examples=[...document.querySelectorAll('.example')];
const textNode=screen.firstChild;
let timer=null, current=SPEC.examples[0], undoMessage=0;
const clean=str=>str.toLowerCase().replace(/[^a-z]+/g,' ').trim();
function tape(value){
  let x=(value^0xa5366b4d)>>>0, s='';
  for(let i=0;i<2*SPEC.sites+SPEC.prefix+4;i++){
    x^=x<<13; x^=x>>>17; x^=x<<5;
    if(i>=4)s+=SPEC.alphabet[i===4?value&31:x>>>27];
  }
  return s;
}
function status(msg,bad=false){hint.textContent=msg;hint.classList.toggle('error',bad)}
function explain(phrase){
  const words=phrase.split(' ');
  // Diagnostic only. The actual lookup and routing happen within GSUB.
  const tokens=[], skipped=[];
  for(const w of words){
    if(Object.hasOwn(SPEC.words,w))tokens.push({role:0,id:SPEC.words[w],w});
    else if(Object.hasOwn(SPEC.modifiers,w))tokens.push({role:1,id:SPEC.modifiers[w],w});
    else if(!['a','an','the','of','and','at','with','in','by','over','on','against','to','under','up','from','above','through','near','beside'].includes(w))skipped.push(w);
  }
  for(let i=0;i<tokens.length-1;i++){
    const name=SPEC.names.find(([a,b])=>tokens[i].role===1&&tokens[i+1].role===0&&tokens[i].id===SPEC.modifiers[a]&&tokens[i+1].id===SPEC.words[b]);
    if(name)tokens.splice(i,2,{role:0,id:name[2],w:name[0]+' '+name[1]});
  }
  for(let i=tokens.length-1;i>0;i--){
    const place=SPEC.locations.find(([a])=>a===tokens[i].id);
    if(place && !tokens[i].role && !tokens[i-1].role){tokens[i].role=1;tokens[i].id=place[1]}
  }
  const noun=tokens.find(t=>!t.role), cue=tokens.find(t=>t.role);
  if(!noun){status('No known subject. Choose Browse subjects to see all '+SPEC.classes.length+'. Your last image is still on screen.',true);return false}
  for(const t of tokens)if(t!==noun && t!==cue)skipped.push(t.w);
  let msg='Subject · '+SPEC.classes[noun.id].replace(/^an? /,'');
  if(cue){
    const key=SPEC.settings[cue.id];
    if(SPEC.available[SPEC.labels[noun.id]].includes(key))msg+='    /    Cue · '+key;
    else skipped.push(cue.w);
  }else if(!skipped.length)msg+='    /    Change the seed to explore another scene.';
  if(skipped.length)msg+='    /    Skipped · '+skipped.join(', ');
  status(msg);return true;
}
function step(i){
  const n=Math.min(SPEC.steps,Math.max(0,i));
  stage.value=n; screen.style.setProperty('--play',String(n));
  $('step').textContent=String(n).padStart(2,'0')+' / '+SPEC.steps;
}
function pause(){
  clearTimeout(timer); timer=null; $('replay').textContent='▶ Replay';
}
function show(display){
  screen.classList.toggle('text',display);
  $('toggle').setAttribute('aria-pressed',String(display));
  $('toggle').textContent=display?'Show image':'Show text';
  $('info').textContent=display?textNode.length.toLocaleString('en-US')+' characters  ·  Same text node':meta;
  screen.scrollTop=0;screen.scrollLeft=0;
}
const meta=$('info').textContent;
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
const cancelPreview=bindLivePreview([input,seed],()=>generate(input.value,seed.value,true),pause,
  live=>status(live?'Updating preview…':'Live preview is off. Press Enter or Generate to apply edits.'),235);
function generate(phrase,value,preview=false){
  cancelPreview();
  if(String(value).trim()===''){status('Use a whole seed from 0 to 4294967295.',true);return}
  const p=clean(phrase), n=Number(value);
  if(!explain(p))return;
  if(!Number.isInteger(n)||n<0||n>4294967295){status('Use a whole seed from 0 to 4294967295.',true);return}
  pause(); current=[p,n];
  if(!preview){input.value=p; seed.value=n;}
  textNode.data=p+'|'+tape(n)+'.'; show(false);step(SPEC.steps);
  refresh(true);
  screen.setAttribute('aria-label',p+', seed '+n+'. Select Show text to read the input.');
  for(const [i,el] of examples.entries())el.setAttribute('aria-pressed',String(SPEC.examples[i][0]===p&&SPEC.examples[i][1]===n));
}
$('editor').addEventListener('submit',e=>{e.preventDefault();generate(input.value,seed.value)});
$('prev').onclick=()=>generate(input.value,(Number(seed.value)-1)>>>0);
$('next').onclick=()=>generate(input.value,(Number(seed.value)+1)>>>0);
for(const [i,el] of examples.entries())el.onclick=()=>{
  generate(...SPEC.examples[i]);
  if($('editor').getBoundingClientRect().top<0)$('editor').scrollIntoView({block:'start'});
};
$('toggle').onclick=()=>{pause();show(!screen.classList.contains('text'))};
stage.oninput=()=>{pause();show(false);step(+stage.value)};
$('replay').onclick=()=>{
  if(timer!==null){pause();return}
  show(false);$('replay').textContent='Ⅱ Pause';
  let i=+stage.value===SPEC.steps?0:+stage.value;
  function tick(){step(i); if(i++<SPEC.steps)timer=setTimeout(tick,185);else pause()}
  tick();
};
$('copy').onclick=async()=>{
  clearTimeout(undoMessage);
  try{
    await navigator.clipboard.writeText(textNode.data);
    $('copy').textContent='Copied ✓';
  }catch(e){
    pause();show(true);
    const sel=getSelection(),range=document.createRange();range.selectNodeContents(screen);sel.removeAllRanges();sel.addRange(range);
    $('copy').textContent='Text selected · press Ctrl+C';
  }
  undoMessage=setTimeout(()=>$('copy').textContent='Copy full text',3600);
};
const original=$('original'), alternate=$('alternate'), inspect=$('inspect'), report=$('report');
function refresh(sync=false){
  if(!inspect.open)return;
  if(sync){
    $('line').value=textNode.data;
    alternate.value=(Number(current[1])+1)>>>0;
    report.textContent='';
  }
  original.textContent=current[1]===null?'Pasted line':'Seed '+current[1];
  const val=Number(alternate.value);
  $('left').textContent=textNode.data;
  $('right').textContent=alternate.value!=='' && Number.isInteger(val)&&val>=0&&val<=4294967295?current[0]+'|'+tape(val)+'.':'';
}
inspect.ontoggle=()=>refresh(true);
alternate.oninput=()=>refresh(false);
$('reload').onclick=()=>refresh(true);
$('apply').onclick=()=>{
  cancelPreview();
  const full=$('line').value.trim(), parts=full.split('|'), phrase=parts[0];
  const raw=parts.length===2?parts[1].slice(0,-1):'';
  if(phrase.length>128||clean(phrase)!==phrase||!full.endsWith('.')||raw.length!==2*SPEC.sites+SPEC.prefix||[...raw].some(c=>!SPEC.alphabet.includes(c))){
    report.textContent='Paste one complete line with the original symbols and its final period.';return;
  }
  if(!explain(phrase)){report.textContent='That line has no recognized subject.';return}
  pause(); textNode.data=full;
  current=[phrase,null];input.value=phrase;seed.value=0;
  screen.setAttribute('aria-label',phrase+' with pasted noise. Select Show text to read this input.');
  examples.forEach(el=>el.setAttribute('aria-pressed','false'));
  show(false);step(SPEC.steps);refresh(false);
  report.textContent='Using your entire line. Editing the prompt or seed replaces this noise.';
  status('Loaded a custom line. The next preview uses the seed shown.');
};
$('browse').onclick=()=>{
  const box=$('words');box.hidden=!box.hidden;
  $('browse').setAttribute('aria-expanded',String(!box.hidden));
  $('browse').textContent=box.hidden?'Browse subjects ↓':'Hide subjects ↑';
};
for(const b of $('words').querySelectorAll('[data-word]'))b.onclick=()=>{
  $('browse').click();generate(SPEC.classes[Number(b.dataset.word)],seed.value);
};
const source=document.styleSheets[0].cssRules[0].style.getPropertyValue('src');
const fontURL=source.match(/data:font\/ttf;base64,[A-Za-z0-9+/=]+/)[0];
$('ttf').href=fontURL;
document.fonts.load('512px Neuron').then(fonts=>{
  $('status').textContent=fonts.length?'Running offline':'Font unavailable';
}).catch(()=>{$('status').textContent='Font unavailable';status('The font could not load. Try desktop Chrome or Firefox.',true)});
if(textNode.data===current[0]+'|'+tape(current[1])+'.')explain(current[0]);
else status('The stored example differs from the seed generator.',true);
})();
