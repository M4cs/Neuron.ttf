// Two decoded resolutions, one immutable text contract. Only the vocabulary
// and UI seed expander reach the editor. Both proof pages have no script.
import fs from 'node:fs'
import path from 'node:path'
import {fileURLToPath} from 'node:url'
import {execFileSync} from 'node:child_process'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
import {icon} from '../latentweb/icons.mjs'
import {lineFor,makeTape} from '../latentweb/tape.mjs'
import {brand} from '../web/brand.mjs'
import {phraseIndex} from './syntax.mjs'
import {controls} from './controls.mjs'
import {contactSheet} from './letter.mjs'

const root=fileURLToPath(new URL('.',import.meta.url))
process.chdir(root)
const args=Object.fromEntries(process.argv.slice(2).map(arg=>{
 const [key,...parts]=arg.split('=')
 assert(['--pair','--out','--seed','--start','--home','--lab','--prepared'].includes(key),'Unknown argument '+key)
 return [key.slice(2),parts.length?parts.join('='):true]
}))
const pair=args.pair||'overland'
assert(/^[a-zA-Z0-9_-]+$/.test(pair))
const out=path.resolve(args.out||'overland')
assert(out.startsWith(root)&&path.relative(root,out),'Output directory must be inside overweb')
const site=path.join(out,'site')
const read=file=>fs.readFileSync(file,'utf8').replace(/^\uFEFF/,'').replaceAll('\r\n','\n')
const json=file=>JSON.parse(read(file))
const write=(file,data)=>fs.writeFileSync(path.join(out,file),data)
const digest=data=>createHash('sha256').update(data).digest('hex')
const escape=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
const inject=(s,table)=>s.replace(/@@([A-Z]+)@@/g,(_,k)=>{assert(Object.hasOwn(table,k),'Missing '+k);return table[k]})
const template=json('../latent/detail/'+pair+'/Latent.json')
const grammar=template.composition
const plan=json('../scenestudy/plan.json')
const index=phraseIndex(grammar)
assert.equal(plan.expected.train,1728)
assert.deepEqual(grammar.actions,plan.actions)
assert.deepEqual(grammar.routing,{climates:9,slots:10,worlds:3})
assert.equal(grammar.subjects.length,36)
assert.equal(grammar.settings.length,36)
assert.equal(index.prefixes.size*(index.suffixes.size+1),3675600)
for(const [name,actor] of Object.entries(plan.actors))assert.deepEqual(index.colors(name),actor.colors)
const cases=template.prompts.map(prompt=>{
 const match=index.parse(prompt)
 assert(match,prompt)
 const {actor,action,color}=match.subject,{setting,view,light}=match.place
 return {prompt,actor,action,color,setting,view,light,heldAction:plan.held[actor]===action}
})
const first=args.start||cases[0].prompt,seed=Number(args.seed??0)
const opening=index.parse(first)
assert(opening,'Opening prompt is unsupported')
const line=lineFor(first,seed,true)
const ui=controls(grammar,escape,opening,plan.held)
assert.equal(ui.count,1296)
const sizes=[192,96],models={}
const edition={name:'Overland',dateUTC:'2026-12-28',conditions:9216,contextClasses:81,drawChars:32,quantiles:8,boundaryRows:831}
for(const width of sizes){
 const folder='../latent/detail/'+pair+(width===96?'96':'')
 const m=json(folder+'/Latent.json')
 const sampler=json(folder+'/sampler.json')
 const prior=json(folder+'/prior.json')
 assert.equal(m.R,edition.conditions)
 assert.equal(sampler.levels,edition.quantiles)
 assert.deepEqual(sampler.shape,[edition.conditions,edition.contextClasses,edition.drawChars])
 assert.equal(prior.boundaryRows,edition.boundaryRows)
 assert.equal(digest(fs.readFileSync(folder+'/route.u16')),prior.route)
 for(const [key,expected] of Object.entries({width,height:width*2/3,block:width/48,w:48,h:32,T:8,N:1536,Q:32,K:12288,
    alphabet:'ABCDEFGHIJKLMNOPQRSTUVWXYZ234567',structural:true,paired:true,independent:false})){
    assert.equal(m[key],expected,'Unexpected '+key)
 }
 assert.deepEqual(m.composition,grammar)
 assert.deepEqual(m.prompts,cases.map(x=>x.prompt))
 if(!args.prepared)execFileSync(process.env.PYTHON||'python',['pack.py',folder,out,String(width)],{stdio:'inherit'})
 const t=json(path.join(out,'transport-'+width+'.json'))
 const raw='Neuron-Overland-'+width+'.ttf',web='Neuron-Overland-'+width+'.woff2'
 assert.equal(t.bytes,m.bytes)
 assert.equal(digest(fs.readFileSync(folder+'/Latent.ttf')),t.source,'Model changed')
 assert.equal(digest(fs.readFileSync(path.join(site,raw))),t.source)
 assert.equal(digest(fs.readFileSync(path.join(site,web))),t.woff2)
 models[width]={...t,raw,web,size:(t.webBytes/1e6).toFixed(1)}
}
assert.equal(models[96].tables.GSUB,models[192].tables.GSUB,'Use matching native inference programs')
const data=file=>'data:font/woff2;base64,'+fs.readFileSync(file).toString('base64')
const face=(name,url,extra='')=>'@font-face{font-family:'+name+';src:url("'+url+'") format("woff2");'+extra+'}\n'
const fonts=face('Grotesk',data('../web/grotesk.woff2'),'font-weight:300 700;font-display:swap')+
 face('Plex',data('../web/mono.woff2'),'font-weight:400 700;font-display:swap')
const labels=['Fox at the wheel','Blue toad','Midnight ride','Sea fishing','Lonely robot','Purple fox']
const featured=cases.slice(0,6)
assert.equal(featured.length,labels.length)
const choices=featured.map(({prompt},i)=>'<button class="example" data-prompt="'+escape(prompt)+'" title="'+escape(prompt)+'" aria-label="'+escape(prompt)+'" aria-pressed="'+(index.parse(prompt).key===opening.key)+'"><span>'+labels[i]+'</span>[icon:arrow]</button>').join('')
const sceneGuide=cases.map(s=>'<section class="entry" data-kind="scene" data-canonical="'+escape(s.prompt)+'"><button class="canonical" data-phrase="'+escape(s.prompt)+'">'+escape(s.prompt)+(s.heldAction?'<span class="heldTag">Held-out pair</span>':'')+' [icon:arrow]</button></section>').join('')
const proofGuide=cases.map(s=>'<p><b>'+escape(s.prompt)+'</b>'+(s.heldAction?' · Held-out pair':'')+'</p>').join('')
const code=file=>read(file).replaceAll('export function','function')
const typed=code('../latentweb/tape.mjs')+'\n'+code('syntax.mjs')+'\nconst grammar=phraseIndex('+JSON.stringify(grammar).replaceAll('<','\\u003c')+'),held='+JSON.stringify(plan.held)+'\n'+read('ui.js')
const base=inject(read('../latentweb/style.css'),{WIDTH:'var(--columns)',HEIGHT:'var(--rows)'})+'\n'+read('../latentweb/compose.css')+'\n'+read('over.css')
const proofCSS=read('../latentweb/proof.css')+'\n'+Array.from({length:9},(_,i)=>'.proofpane:has(#s'+i+':checked) #art{--pass:'+i+'}').join('\n')
const mark=brand.replace('aria-hidden="true"','xmlns="http://www.w3.org/2000/svg"').replace('currentColor','#ff5829')
function page(proof,offline){
 const proofPath=offline?'Neuron-Overland-proof.html':'proof.html'
 const labPath=offline?'Neuron-Overland.html':'./'
 const panel=proof?'proof':'editor'
 const steps=Array.from({length:9},(_,n)=>{
    const label='Step '+n+' of 8'+(n===0?', fully masked':n===8?', complete':'')
    return proof?'<label class="step"><input type="radio" name="step" id="s'+n+'" value="'+n+'" aria-label="'+label+'"'+(n===8?' checked':'')+'>'+n+'</label>':
    '<button class="step" data-step="'+n+'" aria-pressed="'+(n===8)+'" aria-label="'+label+'" title="'+label+'">'+n+'</button>'
 }).join('')
 const buttons=(n,type)=>Array.from({length:n},(_,v)=>{
    const label=type==='pose'?String(v):'ABC'[v]
    const on=type==='pose'?v===(seed&31)%10:v===Math.floor((seed&31)/10)%3
    const tip=type==='pose'?'Pose '+label:'Backdrop '+label
    return '<button class="variant" type="button" data-'+type+'="'+v+'" aria-label="'+tip+'" title="'+tip+'" aria-pressed="'+on+'">'+label+'</button>'
 }).join('')
 const fields={POSES:buttons(10,'pose'),LANDSCAPES:buttons(3,'landscape'),PROOFPATH:proofPath,OPENING:escape(first),SEED:seed,STEPS:steps,LINE:escape(line),SIZE:models[192].size,
    LIMIT:160,READOUT:'Pick a scene or mix the controls below.',MIX:ui.panel,BROWSE:'Prompt guide',CHOICES:choices,GRAMMAR:ui.proof,LIST:proofGuide}

 const downloads=sizes.map(w=>{
    const name=models[w].raw
    return '<a class="btn dark '+(w===192?'high':'low')+'File" href="'+name+'" download="'+name+'" title="Download '+w+' × '+w*2/3+' TrueType font, '+(models[w].bytes/1e6).toFixed(1)+' MB">[icon:download] <span><span class="desk">Download </span>.ttf</span></a>'
 }).join('')
 const values={
    BODY:panel+(offline?' offline':''),TITLE:proof?' · Script-free proof':'',CSP:proof?"'none'":"'unsafe-inline'",
    LETTER:offline?'Neuron-Overland-letters.html':'letters.html',
    ICON:'data:image/svg+xml,'+encodeURIComponent(mark),MARK:brand,
    SUBTITLE:proof?'A script-free font player.':'A road trip inside a font.',
    PRELOAD:offline?'':'<link rel="preload" href="'+models[192].web+'" as="font" type="font/woff2" crossorigin>',
    FONTS:fonts+sizes.map(w=>face('Overland'+w,offline?data(path.join(site,models[w].web)):models[w].web,'font-display:block')).join(''),
    HIGH:models[192].size,LOW:models[96].size,CSS:base+(proof?'\n'+proofCSS:''),
    HOME:offline?'https://glyphs.maxbridgland.com/':escape(args.home||'../../'),
    LAB:offline?'':'<a class="lab" href="'+escape(args.lab||'../')+'">Neuron lab</a>',
    OTHER:proof?'<a class="btn outline" href="'+labPath+'">[icon:back] Editor</a>':'<a class="btn outline" href="'+proofPath+'">[icon:script] <span><span class="desk">Script-free proof</span><span class="short">Proof</span></span></a>',
    DOWNLOAD:offline?'':downloads,
    WORK:inject(read(panel+'.html'),fields),
    CLIENT:proof?'This page uses only HTML, CSS and the two fonts.':'JavaScript handles controls, checks the wording and expands your seed. The font performs inference.',
    EXTRAS:proof?'':inject(read('../latentweb/extras.html'),{BROWSE:'Prompt guide',HELP:'Choose a scene, or combine a character with a place. Try the alternate wording beneath each entry.',GUIDETABS:ui.tabs,RESULTS:sceneGuide+ui.guide,SCRIPT:typed})
 }
 const html=inject(read('frame.html'),values).replace(/\[icon:([a-z]+)\]/g,(_,k)=>icon(k))
 assert.equal(html.split('<pre ').length,2)
 assert.equal(html.split(line).length,2)
 assert(!/<(?:img|canvas|video|iframe)\b/i.test(html))
 if(proof)assert(!/<script\b/i.test(html))
 assert(!/@@[A-Z]+@@/.test(html),'Missing template slot')
 return html
}
for(const proof of [false,true]){
 write('site/'+(proof?'proof':'index')+'.html',page(proof,false))
 write('Neuron-Overland'+(proof?'-proof':'')+'.html',page(proof,true))
}
write('site/licenses.txt',read('../web/licenses.txt'))
write('licenses.txt',read('../web/licenses.txt'))
for(const offline of [false,true]){
 const sheet=contactSheet({title:'One letter. Twelve scenes. · Neuron.ttf Overland',opening:first,source:line,
  editor:offline?'Neuron-Overland.html':'./',proof:offline?'Neuron-Overland-proof.html':'proof.html',
  icon:'data:image/svg+xml,'+encodeURIComponent(mark),brand,css:read('letter.css'),escape,
  fonts:fonts+face('Overland192',offline?data(path.join(site,models[192].web)):models[192].web,'font-display:block')})
 assert.equal(sheet.split('<pre ').length,13)
 assert(!/<(?:script|img|canvas|video|iframe)\b/i.test(sheet))
 write(offline?'Neuron-Overland-letters.html':'site/letters.html',sheet)
}
write('build.json',JSON.stringify({edition,pair,first,seed,lineDigest:digest(line),cases,held:plan.held,colors:Object.fromEntries(Object.keys(plan.actors).map(a=>[a,index.colors(a)])),
 combinations:ui.count,spellings:index.prefixes.size*(index.suffixes.size+1),models,
 seeds:[0,1,9,10,20,29,30,31,32,5218,999999999].map(value=>({value,digest:digest(makeTape(value,true))}))},null,2)+'\n')
console.log(pair,ui.count,'combinations, identical GSUB, editor and proof in',out)
