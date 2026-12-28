import fs from 'node:fs'
import assert from 'node:assert/strict'
import {fileURLToPath} from 'node:url'
import {createHash} from 'node:crypto'
import {draw} from './render.mjs'
import {plan,examples,freeze} from './plan.mjs'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const check=process.argv.includes('--check'),preview=process.argv.includes('--preview')
const out=check?'out2x':preview?'pending':'candidate'
if(!check){
 if(!preview)assert(!fs.existsSync('out2x'),'Use --check to verify the frozen layers')
 fs.mkdirSync(out,{recursive:true})
}
const keys=['back','front','backParts','frontParts']
const files=Object.fromEntries([...keys.map(k=>k+'.u8'),'rows.jsonl'].map(k=>[k,{fd:check?null:fs.openSync(out+'/'+k,'w'),h:createHash('sha256')}]))
const append=(k,b)=>{
 const f=files[k]
 f.h.update(b)
 if(!check)assert.equal(fs.writeSync(f.fd,b),Buffer.byteLength(b))
}
let n=0
const seen=new Map(),duplicates=[],border={},variantMasks=new Set()
for(const row of examples()){
 const m=draw(row)
 const id=n++
 assert.equal(row.id,id)
 assert(m.anchors.face.every(k=>k%2===0&&Number.isInteger(k)))
 assert(m.anchors.face[0]>=24&&m.anchors.face[1]>=16)
 assert.deepEqual(m.anchors.neck,[m.anchors.face[0],m.anchors.face[1]+9])
 const hash=createHash('sha256')
 for(const key of keys){
   assert.equal(m[key].length,24576)
   append(key+'.u8',m[key])
   if(!key.endsWith('Parts'))hash.update(m[key])
 }
 const stamp=hash.digest('hex')
 if(seen.has(stamp))duplicates.push([seen.get(stamp),id])
 seen.set(stamp,id)
 variantMasks.add(createHash('sha256').update(m.backParts).update(m.frontParts).digest('hex'))
 for(const plane of ['back','front']){
  const idx=m[plane],parts=m[plane+'Parts']
  for(let i=0;i<24576;i++){
   if(idx[i]>16||parts[i]>=plan.parts.length||((idx[i]===16)!==(parts[i]===0)))throw Error('Mask error '+row.id+' '+i)
   if(parts[i]&&(i<192||i>=127*192||i%192===0||i%192===191)){
    const label=[row.action,row.gesture,row.design,plane,plan.parts[parts[i]]].join('/')
    border[label]=(border[label]||0)+1
   }
  }
 }
 append('rows.jsonl',Buffer.from(JSON.stringify({...row,anchors:m.anchors,face:m.anchors.face,neck:m.anchors.neck})+'\n'))
 if(n%700===0)console.log('Complete through',n,row.action)
}
const hashes={}
for(const [k,f] of Object.entries(files)){
 if(!check)fs.closeSync(f.fd)
 const actual=createHash('sha256').update(fs.readFileSync(out+'/'+k)).digest('hex')
 hashes[k]=f.h.digest('hex')
 assert.equal(actual,hashes[k])
}
const m={...freeze,shape:[n,128,192],palette:plan.palette,roles:plan.roles,parts:plan.parts,splits:plan.counts,unique:seen.size,uniquePartPairs:variantMasks.size,border,hashes}
console.log('Unique',seen.size,'labels',variantMasks.size,'duplicates',duplicates.slice(0,5),'bounds',JSON.stringify(border).slice(0,350))
if(!preview){assert.equal(seen.size,n);assert.deepEqual(border,{})}
if(check)assert.deepEqual(m,JSON.parse(fs.readFileSync(out+'/manifest.json')))
else fs.writeFileSync(out+'/manifest.json',JSON.stringify(m,null,2)+'\n')
if(!check&&!preview)fs.renameSync(out,'out2x')
