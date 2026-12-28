// Static lab assembly. Model metadata is read once here. The site serves no data API.
import fs from 'node:fs'
import path from 'node:path'
import assert from 'node:assert/strict'
import {fileURLToPath} from 'node:url'
import {execFileSync} from 'node:child_process'
import {createHash} from 'node:crypto'
import {brand} from '../web/brand.mjs'
import {icon} from './icons.mjs'
import {lineFor,makeTape} from './tape.mjs'
import {phraseIndex} from './syntax.mjs'
import {controls} from './controls.mjs'
const root=fileURLToPath(new URL('.',import.meta.url))
process.chdir(root)
const args=Object.fromEntries(process.argv.slice(2).map(s=>{
 if(!s.startsWith('--'))throw Error('Use --model=../latent/design/fit/joint')
 const [k,...v]=s.slice(2).split('=')
 return [k,v.length?v.join('='):true]
}))
const input=path.resolve(args.model||'../latent/design/fit/joint')
const out=path.resolve(args.out||'out')
assert(out.startsWith(root)&&path.relative(root,out),'Output must be within latentweb.')
const site=path.join(out,'site')
const one=(name,data)=>fs.writeFileSync(path.join(out,name),data)
const read=(name)=>fs.readFileSync(name,'utf8').replace(/^\uFEFF/,'').replaceAll('\r\n','\n')
const digest=data=>createHash('sha256').update(data).digest('hex')
const escape=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
const inject=(s,parts)=>s.replace(/@@([A-Z]+)@@/g,(_,k)=>{assert(Object.hasOwn(parts,k),'Missing template value '+k);return parts[k]})
const ff=(name,url,format='woff2',details='')=>'@font-face{font-family:'+name+';src:url("'+url+'") format("'+format+'");'+details+'}\n'
const dataurl=(name,mime='font/woff2')=>'data:'+mime+';base64,'+fs.readFileSync(name).toString('base64')
const fonts=ff('Grotesk',dataurl('../web/grotesk.woff2'),'woff2','font-weight:300 700;font-display:swap')+
 ff('Plex',dataurl('../web/mono.woff2'),'woff2','font-weight:400 700;font-display:swap')
const m=JSON.parse(read(path.join(input,'Latent.json')))
// The seed, PLAY and grammar contracts are shared. Only the decoder's
// block size changes, so a shared prompt and tape work at either resolution.
assert([2,4].includes(m.block),'Expected a 2 × 2 or 4 × 4 latent decoder')
for(const [name,value] of Object.entries({width:48*m.block,height:32*m.block,w:48,h:32,N:1536,T:8,Q:32,alphabet:'ABCDEFGHIJKLMNOPQRSTUVWXYZ234567'})){
 assert.equal(m[name],value,'Unsupported '+name)
}
const geometry={width:m.width,height:m.height,block:m.block}
const style=inject(read('style.css'),{WIDTH:m.width,HEIGHT:m.height})+(m.block===4?'\n'+read('detail.css'):'')
const block=m.block+' × '+m.block
const decoder=m.context
 ? 'The font combines each of '+m.K.toLocaleString('en-US')+' latent codes with clues from nearby tiles. A learned decision tree selects one of '+(m.codes-1).toLocaleString('en-US')+' entries for each '+block+' pixel block. Details can change as nearby tiles appear.'
 : 'Each glyph draws one of '+m.K.toLocaleString('en-US')+' learned '+block+' pixel blocks.'
assert(!m.independent,'This lab describes the neighbor-conditioned sampler.')
const prompts=m.prompts,aliases=m.aliases||{},structural=!!m.structural
assert(prompts.length>0&&new Set(prompts).size===prompts.length)
const index=phraseIndex(m.composition)
const widgets=controls(m.composition,escape)
const browse=index?'Prompt guide':'All prompts'
const forms=new Map()
const grammar=prompts.map(prompt=>{
 const also=Object.keys(aliases).filter(k=>aliases[k]===prompt&&k!==prompt)
 for(const phrase of [prompt,...also]){
  assert(/^[a-z]+( [a-z]+)*$/.test(phrase),'Unsupported grammar spelling '+phrase)
  for(const v of [phrase,phrase.replace(/^a /,''),phrase.replace(/^a /,'the ')]){
   if(forms.has(v))assert.equal(forms.get(v),prompt,'Ambiguous variant '+v)
   forms.set(v,prompt)
  }
 }
 return {prompt,also}
})
if(index){
 // The composed grammar has precedence over legacy alias-to-scene hints.
 for(const phrase of forms.keys()){
   const match=index.parse(phrase)
   assert(match,'Missing composition for '+phrase)
   forms.set(phrase,match.canonical)
 }
}else for(const ref of Object.values(aliases))assert(prompts.includes(ref),'Unknown alias target')
const highlights=[
 ['a lonely robot fishing beneath a cherry blossom tree at sunset','Robot at sunset'],
 ['a purple winged fox','Purple winged fox'],
 ['a robot reading beside a pine forest lake at dawn','Lakeside reading'],
 ['a fox playing guitar in a quiet harbor at sunset','Harbor concert'],
 ['a toad flying over a city canal in the moonlight','Moonlit flight'],
]
const study=args.study==='joint'
if(args.study&&!study)throw Error('Unknown study. Omit --study or choose --study=joint.')
if(study)for(const [phrase]of highlights)assert(prompts.includes(phrase),'Missing study prompt '+phrase)
const held=study?highlights.slice(1).map(([p])=>p):[]
const choices=highlights.filter(([p])=>prompts.includes(p))
if(choices.length<5)for(const i of [9,4,0,7,10,3,1,2,5,6,8,11,...prompts.keys()]){
 const p=prompts[i]
 if(!p||choices.some(([q])=>q===p))continue
 choices.push([p,p.at(0).toUpperCase()+p.slice(1)])
 if(choices.length>=5)break
}
const first=args.start||choices[0][0]
assert(index?index.parse(first):forms.has(first),'Choose a recognized opening phrase')
const seed=Number(args.seed??(structural?0:5218))
const line=lineFor(first,seed,structural)
const raw='Neuron-Latent.ttf',web='Neuron-Latent.woff2'
if(!args.prepared)execFileSync(process.env.PYTHON||'python',['pack.py',input,out],{stdio:'inherit'})
const transport=JSON.parse(read(path.join(out,'transport.json')))
assert.equal(digest(fs.readFileSync(path.join(input,'Latent.ttf'))),transport.source,'Rebuild the web font')
assert.equal(digest(fs.readFileSync(path.join(site,raw))),transport.source)
assert.equal(digest(fs.readFileSync(path.join(site,web))),transport.woff2)
assert.equal(transport.bytes,m.bytes,'TTF and metadata differ')
const size=(m.bytes/1e6).toFixed(1)
const home=escape(args.home||'../../'),lab=escape(args.lab||'../')
const opening=escape(first)
const introText=index?widgets.count.toLocaleString('en-US')+' combinations. Edit the words or mix below.':prompts.length+' prompts. Use the list for exact wording.'
const terms=prompts.length+' prompts'+(Object.keys(aliases).length?' and '+Object.keys(aliases).length+' alternate phrasings':'')
const dict=grammar.map(({prompt:p,also})=>
 '<section class="entry" data-kind="scene" data-canonical="'+escape(p)+'"'+(held.includes(p)?' data-held':'')+'>'+
 '<button class="canonical" data-phrase="'+escape(p)+'">'+escape(p)+' [icon:arrow]</button>'+
 (!index&&also.length?'<div class="aliases">'+also.map(a=>'<button data-phrase="'+escape(a)+'">'+escape(a)+'</button>').join('')+'</div>':'')+'</section>'
).join('')
const examples=choices.map(([p,label],i)=>
  '<button class="example" data-prompt="'+escape(p)+'" aria-label="'+escape(p)+'" title="'+escape(p)+'" aria-pressed="'+(forms.get(first)===p)+'">'+
  '<small>0'+(i+1)+'</small><span>'+escape(label)+'</span>[icon:arrow]</button>').join('')
const proofForms=grammar.map(({prompt:p,also})=>
 '<p><b>'+escape(p)+'</b>'+(!index&&also.length?'<br>'+also.map(escape).join(' · '):'')+'</p>').join('')
const studyText=study?'<details><summary>Which combinations were held out? [icon:plus]</summary>'+
 '<div class="answer"><p>No purple flying fox was used to fit the model or its block dictionary. The training set also excluded the robot reading at a pine lake, the fox playing guitar in a harbor and the toad flying over a canal.</p>'+
 '<p>The model saw those three activities with the same characters in other places. The prompts are still explicitly programmed. Look for misplaced props, or a different animal in the right pose.</p></div></details>':''
const uiData=JSON.stringify(m.composition||null).replaceAll('<','\\u003c')
const typed=read('tape.mjs').replaceAll('export function','function')+'\n'+read('syntax.mjs').replaceAll('export function','function')+
 '\nconst grammar=phraseIndex('+uiData+'), studyActive='+String(study)+'\n'+read('ui.js')
function page(proof,offline=false){
 const proofPath=offline?'Neuron-Latent-proof.html':'proof.html'
 const other=offline&&proof?'':proof?'<a class="btn outline" href="./">[icon:back] Live editor</a>':'<a class="btn outline" href="'+proofPath+'">[icon:script] <span><span class="desk">Script-free proof</span><span class="short">Proof</span></span></a>'
 const doc=proof?'proof':'editor'
 const body=read(doc+'.html').replace('href="proof.html"','href="'+proofPath+'"')
 const steps=Array.from({length:9},(_,n)=>{
  const label='Step '+n+' of 8'+(n===0?', fully masked':n===8?', complete':'')
  return proof?'<label class="step"><input type="radio" name="step" id="s'+n+'" value="'+n+'" aria-label="'+label+'"'+(n===8?' checked':'')+'>'+n+'</label>':
  '<button class="step" data-step="'+n+'" aria-pressed="'+(n===8)+'" aria-label="'+label+'" title="'+label+'">'+n+'</button>'
 }).join('')
 const base={OPENING:opening,BROWSE:browse,MIX:widgets.panel,GRAMMAR:widgets.proof,READOUT:escape(introText),SIZE:proof?size:(transport.webBytes/1e6).toFixed(1),LIMIT:Math.max(160,...[...forms.keys()].map(p=>p.length)),STEPS:steps,CHOICES:examples,LIST:proofForms,LINE:escape(line),SEED:seed}
 const page=inject(read('frame.html'),{
  TITLE:'Neuron.ttf Latent'+(proof?' · Script-free proof':''),
  CSP:proof?"'none'":"'unsafe-inline'",
  ICON:'data:image/svg+xml,'+encodeURIComponent(brand.replace('aria-hidden="true"','xmlns="http://www.w3.org/2000/svg"').replace('currentColor','#ff5829')),
  PRELOAD:offline?'':'<link rel="preload" as="font" type="font/woff2" href="'+web+'" crossorigin>',
  FONTS:fonts+ff('Latent',offline?dataurl(path.join(site,web)):web,'woff2','font-display:block'),
  CSS:style+(index?'\n'+read('compose.css'):'')+(proof?'\n'+read('proof.css')+'\n'+Array.from({length:9},(_,i)=>'.proofpane:has(#s'+i+':checked) #art{--pass:'+i+'}').join('\n'):offline?'\n#share{display:none}#copy{width:100%}':''),
  GEOMETRY:m.width+' × '+m.height,DECODER:decoder,
  BODY:doc+(index?' composed':''),STRUCTURAL:structural,MARK:brand,
  HOME:offline?'https://glyphs.maxbridgland.com/':home,
  LAB:offline?'':'<a class="lab" href="'+lab+'">Neuron lab</a>',
  OTHER:other,DOWNLOAD:offline?'':'<a class="btn dark" href="'+raw+'" download="'+raw+'" title="Download the original '+size+' MB TrueType font">[icon:download] <span><span class="desk">Download </span>.ttf</span></a>',
  SUBTITLE:proof?'Script-free proof':'One line of text draws this scene.',SIZE:size,
  WORK:inject(body,base),
  WORDS:(index?'Choose a character and action, then add a place and light if you like. The font combines '+index.subjects.length+' subject phrases with '+index.settings.length+' settings.':'The font recognizes '+terms+'.')+' Use lowercase words with single spaces. You can drop the initial “a” or use “the”.',
  DRAW:index?'The font reads the character and setting separately. A random character after the prompt helps choose how to combine them. Change the seed to vary the scene.':'After the phrase comes a string of random characters. The font reads the first one to pick a layout for that prompt. Change the seed to vary the scene.',
  MASKS:'This is categorical diffusion. All 1,536 tiles start masked. At each step, the font samples codes for newly visible tiles using the layout and neighbors from earlier steps.',
  TAPE:structural?'The first character comes from the seed modulo 32. Adding 32 repeats the layout choice.':'The first character supplies the layout draw.',
  CLIENT:proof?'This page contains no script. CSS changes the font’s PLAY axis.':'JavaScript handles the controls, checks spelling and creates the random string. Moving the playhead changes the font’s PLAY axis.',
  STUDY:studyText,
  EXTRAS:proof?'':inject(read('extras.html'),{RESULTS:dict+widgets.guide,SCRIPT:typed,BROWSE:browse,GUIDETABS:widgets.tabs,
    HELP:index?'Start with a featured scene or browse phrases to combine.':'Choose a phrase. Alternate wordings appear underneath.'})
 }).replace(/\[icon:([a-z]+)\]/g,(_,name)=>icon(name))
 assert.equal(page.split('<pre ').length,2)
 if(proof)assert(!/<script\b/i.test(page))
 assert(!/<(?:img|canvas|video|iframe)\b/i.test(page))
 return page
}
one('site/index.html',page(false))
one('site/proof.html',page(true))
one('Neuron-Latent-lab.html',page(false,true))
one('Neuron-Latent-proof.html',page(true,true))
const seeds=[0,1,5218,999999999].map(s=>({seed:s,sha256:digest(makeTape(s,structural))}))
one('build.json',JSON.stringify({source:transport.source,web:transport.woff2,first,seed,structural,study,held,...geometry,
 composition:!!index,combinations:widgets.count,promptCount:prompts.length,aliases:Object.keys(aliases).length,forms:[...forms.entries()],seeds,lineDigest:digest(line),k:m.K},null,2)+'\n')
console.log('Editor, CSS proof and raw font in',site,'with',index?index.prefixes.size*(index.suffixes.size+1):forms.size,'accepted forms. Opening seed',seed)
