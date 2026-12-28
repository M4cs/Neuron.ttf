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
  const labels=words.filter(w=>Object.hasOwn(SPEC.words,w));
  const mods=words.filter(w=>Object.hasOwn(SPEC.modifiers,w));
  if(!labels.length){
    status('Choose a rose, daisy, dandelion, sunflower or tulip. The previous image is still on screen.',true);return false;
  }
  const other=words.filter(w=>!['a','an','the','of','and','at','with','in','by','over','on','against','to','under','up','from'].includes(w) && !labels.includes(w)&&!mods.includes(w)).concat(labels.slice(1),mods.slice(1));
  let message=other.length?'Reads “'+[labels[0],...mods.slice(0,1)].join('” and “')+'”. Skips '+other.join(', ')+'.':
    'Try rose, daisy, dandelion, sunflower or tulip.'+(mods.length?' “'+mods[0]+'” biases the scene.':' Add “sky” or “field” to steer the scene.');
  status(message);return true;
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
const source=document.styleSheets[0].cssRules[0].style.getPropertyValue('src');
const fontURL=source.match(/data:font\/ttf;base64,[A-Za-z0-9+/=]+/)[0];
$('ttf').href=fontURL;
document.fonts.load('512px Neuron').then(fonts=>{
  $('status').textContent=fonts.length?'Running offline':'Font unavailable';
}).catch(()=>{$('status').textContent='Font unavailable';status('The font could not load. Try desktop Chrome or Firefox.',true)});
if(textNode.data===current[0]+'|'+tape(current[1])+'.')explain(current[0]);
else status('The stored example differs from the seed generator.',true);
})();
