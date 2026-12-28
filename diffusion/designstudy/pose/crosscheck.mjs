import {poseModel} from './infer.mjs'
import fs from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const root=new URL('../out/',import.meta.url)
const raw=name=>fs.readFileSync(new URL(name,root))
const digest=b=>createHash('sha256').update(b).digest('hex')
const report=JSON.parse(raw('pose/results.json'))
const data=raw('rows.jsonl'),masks=raw('masks.u8')
assert.equal(digest(data),report.protocol.sources['rows.jsonl'])
assert.equal(digest(masks),report.protocol.sources['masks.u8'])
const controls=data.toString().trim().split('\n').map(line=>{
 const {actor,action,gesture,facing}=JSON.parse(line)
 return {actor,action,gesture,facing}
})
const bin=new Uint8Array(6144)
let examples=0,landmarks=0
for(const [name,test] of Object.entries(report.tests)){
 const bytes=raw('pose/'+test.model.name),expected=raw('pose/'+test.coordinates.name)
 assert.equal(digest(bytes),test.model.sha256)
 assert.equal(digest(expected),test.coordinates.sha256)
 const model=poseModel(bytes)
 assert.equal(test.d,model.features)
 assert.equal(test.hidden,model.hidden)
 let j=0
 for(const row of controls){
   if(model.needsMask){
    for(let t=0;t<bin.length;t++)bin[t]=masks[j*6144+t]===1?1:0
   }
   const predicted=model.predict(row,model.needsMask?bin:undefined)
   const points=Object.values(predicted)
   for(let k=0;k<9;k++){
    for(let c=0;c<2;c++){
     const fixed=k<points.length?points[k][c]*model.unit:-32768
     const wanted=expected.readInt16LE(2*(18*j+2*k+c))
     if(fixed!==wanted)throw Error('Row '+j+' ('+name+'), point '+k+' axis '+c+' got '+fixed+' expected '+wanted)
    }
   }
   j++
   landmarks+=points.length
 }
 assert.equal(expected.length,j*36)
 examples+=j
 console.log(name,bytes.length,'bytes,',j,'examples exact')
}
console.log('Integer parity for',landmarks,'landmarks across',examples,'model/sample pairs')
