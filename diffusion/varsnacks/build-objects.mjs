import fs from 'node:fs'
import assert from 'node:assert/strict'
import {file,text,plan as base,sha} from './plan.mjs'
import {brush} from './ink.mjs'
const useExtra=process.argv.includes('--extras'),preview=process.argv.includes('--preview')
const name=useExtra?'extras':'props',folder=preview?'sample-'+name:'out-'+name
const {rows,plan,id,freeze}=await import('./select-'+name+'.mjs')
const recipes=(useExtra?['extras']:['bits','gear','drinks']).map(k=>k+'.mjs').filter(k=>!preview||fs.existsSync(file(k)))
const books={}
for(const k of recipes)Object.assign(books,await import('./'+k))
const key=q=>q.noun.replaceAll('-','_')
const items=rows.filter(q=>key(q) in books)
if(!preview)assert.equal(items.length,rows.length)
const sources=['plan.json','freeze.json','plan.mjs','ink.mjs',name+'.json','freeze-'+name+'.json','select-'+name+'.mjs',...recipes,'build-objects.mjs']
const slot=['flesh','spot','peel','pip','topping','crumb','crust','icing','lower','filling','stick','tail','cap']
const extra=plan.parts.slice(base.parts.length)
const from=Object.fromEntries(extra.map((key,i)=>[key,slot[i]]))
// Only the common body, leaf and stem tags and the 13 declared material slots are used here.
const part=base.parts.map((key,i)=>slot.includes(key)?id[extra[slot.indexOf(key)]]:i)
function render(q){
 const g=brush(q),raw=g.tag
 g.tag=key=>raw(from[key]??key)
 books[key(q)](g)
 const out=g.finish()
 out.parts=out.parts.map(k=>part[k])
 return out
}
const source=Object.fromEntries(sources.map(k=>[k,sha(text(k))]))
const pixels=[],parts=[],meta=[],seen=new Set()
for(const q of items){
 const {pixels:x,parts:y,bbox,anchors}=render(q)
 for(let i=0;i<x.length;i++)assert(x[i]<=16&&(x[i]===16)===(y[i]===0)&&y[i]<plan.parts.length,q.id)
 const [x0,y0,x1,y1]=bbox,w=x1-x0,h=y1-y0
 if(Math.max(w,h)<33||Math.max(w,h)>40)console.log('extent',q.noun,q.design,w,h)
 const shapeSHA=sha(x.map(a=>Number(a===16)))
 if(seen.has(shapeSHA))console.log('repeated silhouette',q.noun,q.design)
 seen.add(shapeSHA)
 pixels.push(x);parts.push(y)
 meta.push({...q,name:q.noun,bbox,anchors,shapeSHA,objectSHA:sha(x),partSHA:sha(y)})
}
assert.equal(new Set(meta.map(r=>r.objectSHA)).size,meta.length)
const files={'objects.u8':Buffer.concat(pixels),'parts.u8':Buffer.concat(parts),'objects.jsonl':Buffer.from(meta.map(r=>JSON.stringify(r)+'\n').join(''))}
const hashes=Object.fromEntries(Object.entries(files).map(([k,v])=>[k,sha(v)]))
files['manifest.json']=Buffer.from(JSON.stringify({preview,selection:freeze.selection,source,palette:base.palette,shape:[items.length,48,48],hashes},null,2)+'\n')
fs.mkdirSync(file(folder),{recursive:true})
for(const [k,v] of Object.entries(files)){
 const dst=file(folder+'/'+k)
 if(!preview&&fs.existsSync(dst))assert.equal(sha(fs.readFileSync(dst)),sha(v),k)
 else fs.writeFileSync(dst,v)
}
console.log(folder,items.length,'rows',seen.size,'unique masks',hashes['objects.u8'])
