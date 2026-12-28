import fs from 'node:fs'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
const file=name=>new URL(name,import.meta.url)
const source=fs.readFileSync(file('plan.json'),'utf8').replace(/\r\n/g,'\n')
export const digest=b=>createHash('sha256').update(b).digest('hex')
export const plan=JSON.parse(source),id=Object.fromEntries(plan.parts.map((q,i)=>[q,i]))
assert.equal(JSON.parse(fs.readFileSync(file('../varcast/freeze.json'))).selection,plan.base)
assert(plan.trainingWorlds.every(k=>!plan.reservedWorlds.includes(k)))
export const cats=[...plan.cats.train,...plan.cats.test],instruments=[...plan.instruments.train,...plan.instruments.test]
export function splitFor(cat,instrument){
 assert(cats.includes(cat)&&instruments.includes(instrument),'Unknown design')
 const a=plan.cats.test.includes(cat),b=plan.instruments.test.includes(instrument)
 if(a&&b)return 'test_both'
 if(a)return 'test_cat'
 if(b)return 'test_instrument'
 return plan.heldPairs.some(([x,y])=>x===cat&&y===instrument)?'test_pair':'train'
}
export const groups=cats.flatMap(cat=>instruments.map(instrument=>({cat,instrument,actor:'cat',catKey:'varkeys/cats/'+cat,instrumentKey:'varkeys/instruments/'+instrument,split:splitFor(cat,instrument)})))
export const train=groups.filter(q=>q.split==='train')
assert.equal(train.length,12)
for(const a of plan.cats.train)assert.equal(train.filter(g=>g.cat===a).length,3)
for(const b of plan.instruments.train)assert.equal(train.filter(g=>g.instrument===b).length,3)
const worlds=groups.flatMap(g=>[...plan.trainingWorlds,...plan.reservedWorlds].map(setting=>({
 cat:g.cat,instrument:g.instrument,setting,split:!plan.reservedWorlds.includes(setting)?g.split:g.split==='train'?'test_transfer':'transfer_'+g.split
})))
const lock={plan:digest(source),selection:digest(JSON.stringify([groups,worlds])),groups,worlds}
if(process.argv.includes('--freeze-varkeys')&&!fs.existsSync(file('freeze.json')))fs.writeFileSync(file('freeze.json'),JSON.stringify(lock,null,2)+'\n')
assert.deepEqual(lock,JSON.parse(fs.readFileSync(file('freeze.json'))))
if(process.argv.includes('--freeze-varkeys'))console.log(lock.selection)
