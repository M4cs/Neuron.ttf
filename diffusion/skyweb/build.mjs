import fs from 'node:fs'
import path from 'node:path'
import assert from 'node:assert/strict'
import {icon} from '../latentweb/icons.mjs'
import {brand} from '../web/brand.mjs'
import {args,data,read,write,model,name,initial,line,site,out} from './model.mjs'
const escape=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
const inject=(s,table)=>s.replace(/@@([A-Z]+)@@/g,(_,k)=>{assert(Object.hasOwn(table,k),'Missing '+k);return table[k]})
const uri=file=>'data:font/woff2;base64,'+fs.readFileSync(file).toString('base64')
const face=(name,url,extra='')=>'@font-face{font-family:'+name+';src:url("'+url+'") format("woff2");'+extra+'}\n'
const fonts=face('Grotesk',uri('../web/grotesk.woff2'),'font-weight:300 700;font-display:swap')+
 face('Plex',uri('../web/mono.woff2'),'font-weight:400 700;font-display:swap')
const {phrases,prompts,axes,transport}=data
const first=initial.prompt
const pick=phrases[prompts.indexOf(first)]
const count=prompts.length
const stem='Neuron-'+name.replaceAll(' ','-')
const mainCSS=inject(read('../latentweb/style.css'),{WIDTH:'192',HEIGHT:'128'}).replace('/1 Latent;','/1 Sky;')+'\n'+read('sky.css')
const toggles=Array.from({length:17},(_,i)=>'.proofpane:has(#s'+i+':checked) #art{--pass:'+i+'}').join('\n')
const proofCSS=read('../latentweb/proof.css')+'\n'+toggles
const guide=prompts.map(s=>'<section class="entry"><button class="canonical" data-phrase="'+escape(s)+'">'+escape(s)+' [icon:arrow]</button></section>').join('')
const list=prompts.map(s=>'<p>'+escape(s)+'</p>').join('')
const client=read('tape.mjs').replaceAll('export function','function')+'\nconst vocabulary='+JSON.stringify(phrases).replaceAll('<','\\u003c')+'\n'+read('ui.js')
const cap=s=>s[0].toUpperCase()+s.slice(1)
const controls=axes.map((a,i)=>{
 const label=['Framing','Place','Light'][i]
 const id='pick-'+i
 return '<label for="'+id+'">'+label+'<span><select id="'+id+'" data-choice="'+i+'">'+
  a.map(s=>'<option value="'+escape(s)+'"'+(s===pick[i]?' selected':'')+'>'+escape(cap(s))+'</option>').join('')+
  '</select>[icon:down]</span></label>'
}).join('')
const lockIcon='<svg viewBox="0 0 24 24" stroke="currentColor" fill="none" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="5" y="10" width="14" height="11" rx="2"/><path d="M12 14v3"/><path class="closed" d="M8 10V7a4 4 0 0 1 8 0v3"/><path class="open" d="M8 10V7a4 4 0 0 1 8 0"/></svg>'
const seeds=['layout','coarse','fine'].map((key,i)=>{
 const title=i?cap(key)+' seed':'Layout'
 const input=i?'<input id="'+key+'" type="text" inputmode="numeric" maxlength="9" value="0" pattern="[0-9]{1,9}" aria-describedby="readout" enterkeyhint="go">':
   '<span class="layout"><select id="layout">'+Array.from('ABCDEFGH',(v,j)=>'<option value="'+j+'">'+v+'</option>').join('')+'</select>[icon:down]</span>'
 return '<div class="option"><label for="'+key+'">'+title+'</label><div class="value">'+input+
  '<button type="button" class="shuffle" data-shuffle="'+key+'" title="Change '+title.toLowerCase()+'" aria-label="Change '+title.toLowerCase()+'">[icon:shuffle]</button></div>'+
  '<button type="button" class="lock" data-lock="'+key+'" aria-pressed="false" aria-label="Lock '+title.toLowerCase()+'" title="Lock '+title.toLowerCase()+'">'+lockIcon+'</button></div>'
}).join('')
const exampleWords=['flying by the cherry pond at sunset','fishing by the pine lake in moonlight','playing guitar by the harbor in daylight','flying by the canal at dawn']
const exampleNames=['Cherry sunset','Pine moonlight','Harbor daylight','Canal dawn']
const samples=exampleWords.every(s=>prompts.includes(s))?exampleWords.map((p,i)=>[p,exampleNames[i]]):
 Array.from({length:4},(_,j)=>{const i=Math.floor(j*prompts.length/4);return [prompts[i],cap(phrases[i][1])+' · '+phrases[i][2]]})
const choices=samples.map(([p,label])=>'<button class="example" data-prompt="'+escape(p)+'" title="'+escape(p)+'" aria-label="'+escape(p)+'" aria-pressed="'+(p===first)+'"><span>'+escape(label)+'</span>[icon:arrow]</button>').join('')
const mark=brand.replace('aria-hidden="true"','xmlns="http://www.w3.org/2000/svg"').replace('currentColor','#ff5829')
const raw='Neuron-Sky.ttf',web='Neuron-Sky.woff2'
const imgSize=(transport.webBytes/1e6).toFixed(1),rawSize=(transport.bytes/1e6).toFixed(1)
function page(proof,offline){
 const proofPath=offline?stem+'-proof.html':'proof.html'
 const labPath=offline?stem+'.html':'./'
 const panel=proof?'proof':'editor'
 const steps=[['Coarse',0,8],['Fine',9,16]].map(([label,lo,hi])=>{
  const items=Array.from({length:hi+1-lo},(_,i)=>{
   const n=i+lo,description='Step '+n+' of 16, '+(n===0?'all hidden':n===8?'coarse preview':n===16?'final scene':label.toLowerCase())
   return proof?'<label class="step" title="'+description+'"><input type="radio" name="step" id="s'+n+'" value="'+n+'" aria-label="'+description+'"'+(n===16?' checked':'')+'>'+n+'</label>':
    '<button class="step" data-step="'+n+'" aria-pressed="'+(n===16)+'" aria-label="'+description+'" title="'+description+'">'+n+'</button>'
  }).join('')
  return '<div class="band"><span>'+label+'</span><div class="steps">'+items+'</div></div>'
 }).join('')
 const fields={PROOFPATH:proofPath,OPENING:escape(first),STEPS:'<div class="bands" role="'+(proof?'radiogroup':'group')+'" aria-label="Reverse step">'+steps+'</div>',
    LINE:escape(line),SIZE:imgSize,MIX:controls,SEEDS:seeds,CHOICES:choices,LIST:list,NAME:name,COUNT:count}
 const values={
    BODY:panel+(offline?' offline':''),TITLE:proof?' · Script-free proof':'',CSP:proof?"'none'":"'unsafe-inline'",
    ICON:'data:image/svg+xml,'+encodeURIComponent(mark),MARK:brand,NAME:name,COUNT:count,
    SUBTITLE:proof?'A script-free font player.':'Two stages of diffusion inside a font.',
    PRELOAD:offline?'':'<link rel="preload" href="'+web+'" as="font" type="font/woff2" crossorigin>',
    FONTS:fonts+face('Sky',offline?uri(path.join(site,web)):web,'font-display:block'),
    CSS:mainCSS+(proof?'\n'+proofCSS:''),
    HOME:offline?'https://glyphs.maxbridgland.com/':escape(args.home||'../../'),
    LAB:offline?'':'<a class="lab" href="'+escape(args.lab||'../')+'">Neuron lab</a>',
    OTHER:proof?'<a class="btn outline" href="'+labPath+'">[icon:back] Editor</a>':'<a class="btn outline" href="'+proofPath+'">[icon:script] <span><span class="desk">Script-free proof</span><span class="short">Proof</span></span></a>',
    DOWNLOAD:offline?'':'<a class="btn dark" href="'+raw+'" download="'+stem+'.ttf" title="Download TrueType font, '+rawSize+' MB">[icon:download] <span><span class="desk">Download </span>.ttf</span></a>',
    WORK:inject(read(panel+'.html'),fields),
    CLIENT:proof?'This page uses only HTML, CSS and fonts.':'JavaScript handles the controls, checks the wording and expands the seeds into text. The font performs inference.',
    EXTRAS:proof?'':inject(read('../latentweb/extras.html').replace('Search by subject or setting','Search by framing, place or light'),{
      BROWSE:'Caption guide',HELP:'Choose any of '+count+' captions. The action selects a framing for the scenery. All views are backgrounds.',GUIDETABS:'',RESULTS:guide,SCRIPT:client})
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
 write(stem+(proof?'-proof':'')+'.html',page(proof,true))
}
for(const prefix of ['','site/'])write(prefix+'licenses.txt',read('../web/licenses.txt'))
console.log(name,model,count,'captions and script-free proof in',out)
