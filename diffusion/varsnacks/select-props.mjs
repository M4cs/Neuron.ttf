import fs from 'node:fs'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
export const file=name=>new URL(name,import.meta.url)
export const text=name=>fs.readFileSync(file(name),'utf8').replace(/\r\n/g,'\n')
export const sha=bytes=>createHash('sha256').update(bytes).digest('hex')
export const plan=JSON.parse(text('props.json'))
export const id=Object.fromEntries(plan.parts.map((q,i)=>[q,i]))
export const rows=plan.groups.flatMap((g,i)=>g.layouts.map((u,j)=>({
 id:(i+plan.start)*4+j,object:i+plan.start,noun:g.noun,legacyId:g.legacyId,sourceId:g.sourceId,design:u.name,layout:j,
 prompt:g.prompt,aliases:g.aliases,source:u.source,split:u.split,
 center:plan.center
})))
assert.equal(new Set(rows.map(r=>r.source)).size,120)
assert.equal(new Set(rows.map(r=>r.legacyId)).size,30)
const lock={plan:sha(text('props.json')),selection:sha(JSON.stringify(rows)),counts:{train:90,test_design:30}}
if(process.argv.includes('--freeze-props')&&!fs.existsSync(file('freeze-props.json'))){
 const names=text('../legacyteacher/approved.jsonl').trim().split('\n').map(s=>JSON.parse(s))
 const prior=text('../legacyteacher/provenance.jsonl').trim().split('\n').map(s=>JSON.parse(s))
 const lex=JSON.parse(text('../latent/detail/vardata/nouns/lexicon.json'))
 for(const q of rows){
   for(const src of [names,prior,lex]){
    assert.equal(src[q.legacyId].name,q.noun)
    assert.equal(src[q.legacyId].sourceId,q.sourceId)
   }
   assert.equal(q.layout===3?'test_design':'train',q.split)
   for(const s of names[q.legacyId].spellings)assert(q.aliases.includes(s))
 }
 fs.writeFileSync(file('freeze-props.json'),JSON.stringify(lock,null,2)+'\n',{flag:'wx'})
}
assert.deepEqual(lock,JSON.parse(text('freeze-props.json')))
export const freeze=lock
if(process.argv.includes('--freeze-props'))console.log(lock)
