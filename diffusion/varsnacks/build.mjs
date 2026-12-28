import fs from 'node:fs'
import assert from 'node:assert/strict'
import {file,text,rows,plan,sha,freeze} from './plan.mjs'
import {render,ready,sources as recipes} from './render.mjs'
const pilot=process.argv.includes('--pilot'),folder=pilot?'rough':'out'
const items=pilot?rows.filter(ready):rows
const sources=['plan.json','freeze.json','plan.mjs','ink.mjs','render.mjs',...recipes,'build.mjs']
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
files['manifest.json']=Buffer.from(JSON.stringify({pilot,selection:freeze.selection,source,palette:plan.palette,shape:[items.length,48,48],hashes},null,2)+'\n')
fs.mkdirSync(file(folder),{recursive:true})
for(const [k,v] of Object.entries(files)){
 const dst=file(folder+'/'+k)
 if(!pilot&&fs.existsSync(dst))assert.equal(sha(fs.readFileSync(dst)),sha(v),k)
 else fs.writeFileSync(dst,v)
}
console.log(folder,items.length,'rows',seen.size,'unique masks',hashes['objects.u8'])
