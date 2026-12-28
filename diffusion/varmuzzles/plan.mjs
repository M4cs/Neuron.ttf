import fs from 'node:fs'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
export const file=name=>new URL(name,import.meta.url)
export const text=name=>fs.readFileSync(file(name),'utf8').replace(/\r\n/g,'\n')
export const sha=bytes=>createHash('sha256').update(bytes).digest('hex')
export const plan=JSON.parse(text('plan.json'))
export const id=Object.fromEntries(plan.parts.map((q,i)=>[q,i]))
export const rows=plan.groups.flatMap((g,i)=>g.layouts.map((u,j)=>({
 id:i*4+j,species:i,noun:g.noun,legacyId:g.legacyId,sourceId:g.sourceId,design:u.name,layout:j,
 furDesign:g.furDesign,furColor:u.furColor,source:u.source,split:u.split,
 radius:11,face:plan.face,neck:plan.neck,facing:'left'
})))
assert.equal(new Set(rows.map(r=>r.source)).size,56)
assert.equal(new Set(rows.map(r=>r.legacyId)).size,14)
const lock={plan:sha(text('plan.json')),selection:sha(JSON.stringify(rows)),counts:{train:42,test_design:14}}
if(process.argv.includes('--freeze-muzzles')&&!fs.existsSync(file('freeze.json'))){
 const names=text('../legacyteacher/approved.jsonl').trim().split('\n').map(s=>JSON.parse(s))
 const prior=text('../legacyteacher/provenance.jsonl').trim().split('\n').map(s=>JSON.parse(s))
 const lex=JSON.parse(text('../latent/detail/vardata/nouns/lexicon.json'))
 const actors=Object.keys(JSON.parse(text('../wondercast/plan.json')).actors)
 const extra=JSON.parse(text('../varbodies/landmarks.json')).faces.map(k=>k.noun)
 for(const q of rows){
   for(const src of [names,prior,lex]){
    assert.equal(src[q.legacyId].name,q.noun)
    assert.equal(src[q.legacyId].sourceId,q.sourceId)
   }
   assert.equal(q.layout===3?'test_design':'train',q.split)
   assert(!actors.includes(q.noun)&&!extra.includes(q.noun))
 }
 fs.writeFileSync(file('freeze.json'),JSON.stringify(lock,null,2)+'\n',{flag:'wx'})
}
assert.deepEqual(lock,JSON.parse(text('freeze.json')))
export const freeze=lock
if(process.argv.includes('--freeze-muzzles'))console.log(lock)
