import fs from 'node:fs'
import assert from 'node:assert/strict'
import {plan,freeze,id,file,sha,text,rows} from './plan.mjs'
import {brush} from './ink.mjs'
import * as farm from './pasture.mjs'
import * as animals from './companions.mjs'
import * as equine from './hoof.mjs'
import * as tough from './herd.mjs'
const set={...farm,...animals,...equine,...tough}
const folder=process.argv.includes('--preview')?'rough':'out2x'
const hashes={},files={},sources=['plan.json','freeze.json','plan.mjs','ink.mjs','pasture.mjs','companions.mjs','hoof.mjs','herd.mjs','build.mjs']
const source=Object.fromEntries(sources.map(k=>[k,sha(text(k))]))
for(const sleeping of [false,true]){
 const name=sleeping?'sleep':'awake',heads=[],parts=[],meta=[],masks=new Set()
 for(const r of rows){
   const q={...r,sleeping},g=brush(q)
   set[q.noun](g)
   const {pixels:a,parts:b,anchors}=g.finish()
   for(let i=0;i<a.length;i++){
     if(a[i]>16||(a[i]===16)!==(b[i]===0)||b[i]>=plan.parts.length)throw Error([q.id,i])
   }
   assert(a[66*192+96]!==16)
   for(const key of ['nearEye','farEye']){
    const [x,y]=anchors[key]
    assert.equal(y,24);assert.equal(b[48*192+Math.round(x*2)],id.eye,[q.id,q.noun,key,sleeping])
   }
   masks.add(sha(a.map(x=>+(x===16))))
   heads.push(a);parts.push(b)
   meta.push({...q,name:q.noun,prompt:q.noun,anchors,headSHA:sha(a),partSHA:sha(b)})
 }
 assert.equal(new Set(meta.map(r=>r.headSHA)).size,56)
 files[name+'Heads.u8']=Buffer.concat(heads)
 files[name+'Parts.u8']=Buffer.concat(parts)
 files[name+'.jsonl']=Buffer.from(meta.map(r=>JSON.stringify(r)+'\n').join(''))
 console.log(name,'masks',masks.size,sha(files[name+'Heads.u8']))
}
for(const [name,bytes] of Object.entries(files))hashes[name]=sha(bytes)
files['manifest.json']=Buffer.from(JSON.stringify({selection:freeze.selection,source,split:freeze.counts,shape:[56,128,192],palette:plan.palette,hashes},null,2)+'\n')
fs.mkdirSync(file(folder),{recursive:true})
for(const [name,bytes] of Object.entries(files)){
 const dst=file(folder+'/'+name)
 if(folder==='out2x'&&fs.existsSync(dst))assert.deepEqual(sha(fs.readFileSync(dst)),sha(bytes),name)
 else fs.writeFileSync(dst,bytes)
}
