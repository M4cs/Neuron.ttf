import fs from 'node:fs'
import assert from 'node:assert/strict'
import {fileURLToPath} from 'node:url'
import {createHash} from 'node:crypto'
import {draw} from './render.mjs'
import {plan,examples,freeze,roles,palette} from './plan.mjs'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const preview=process.argv.includes('--preview'),check=process.argv.includes('--check')
const out=check?'out2x':preview?'rough':'pending'
if(!preview&&!check)assert(!fs.existsSync('out2x'),'Use --check on a completed build.')
if(!check)fs.mkdirSync(out,{recursive:true})
const keys=['back','front','backParts','frontParts']
const entries=[...keys.map(k=>k+'.u8'),'rows.jsonl']
const files=Object.fromEntries(entries.map(k=>[k,{fd:check?null:fs.openSync(out+'/'+k,'w'),hash:createHash('sha256')}]))
const add=(k,x)=>{
 files[k].hash.update(x)
 if(!check)assert.equal(fs.writeSync(files[k].fd,x),Buffer.byteLength(x))
}
const border={},hashSet=new Set()
let n=0
for(const q of examples()){
 const m=draw(q)
 assert.equal(q.id,n++)
 const row={...q,anchors:m.anchors,face:m.anchors.face,neck:m.anchors.neck}
 const digest=createHash('sha256')
 for(const key of keys){add(key+'.u8',m[key]);if(!key.endsWith('Parts'))digest.update(m[key])}
 hashSet.add(digest.digest('hex'))
 for(const tag of ['back','front']){
  const parts=m[tag+'Parts'],col=m[tag]
  for(let i=0;i<parts.length;i++){
    if(parts[i]>=plan.parts.length||col[i]>16||((parts[i]===0)!==(col[i]===16)))throw Error(q.id+' invalid '+tag+' label')
    if(parts[i]&&((i%192===0||i%192===191)||i<192||i>=127*192)){
     const name=[q.action,q.gesture,tag,plan.parts[parts[i]]].join(' ')
     border[name]=(border[name]||0)+1
    }
  }
 }
 add('rows.jsonl',JSON.stringify(row)+'\n')
}
const hashes={}
for(const [k,v] of Object.entries(files)){
 if(!check)fs.closeSync(v.fd)
 hashes[k]=v.hash.digest('hex')
 const actual=createHash('sha256').update(fs.readFileSync(out+'/'+k)).digest('hex')
 assert.equal(actual,hashes[k])
}
const meta={selection:freeze.selection,shape:[n,128,192],palette,roles,parts:plan.parts,splits:plan.counts,unique:hashSet.size,border,hashes}
console.log('Distinct',hashSet.size,'rows',n,'border',border)
if(!preview){assert.equal(hashSet.size,n);assert.deepEqual(border,{})}
if(check)assert.deepEqual(meta,JSON.parse(fs.readFileSync(out+'/manifest.json')))
else fs.writeFileSync(out+'/manifest.json',JSON.stringify(meta,null,2)+'\n')
if(!preview&&!check)fs.renameSync(out,'out2x')
