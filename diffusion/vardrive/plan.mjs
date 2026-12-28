import fs from 'node:fs'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
const file=name=>new URL(name,import.meta.url)
export const digest=buf=>createHash('sha256').update(buf).digest('hex')
const source=fs.readFileSync(file('plan.json'),'utf8').replace(/\r\n/g,'\n')
export const plan=JSON.parse(source),id=Object.fromEntries(plan.parts.map((q,i)=>[q,i]))
export const toads=[...plan.toads.train,...plan.toads.test],cars=[...plan.cars.train,...plan.cars.test]
export function splitFor(toad,car){
 assert(toads.includes(toad)&&cars.includes(car),'Unknown design')
 const r=plan.toads.test.includes(toad),v=plan.cars.test.includes(car)
 if(r&&v)return 'test_both'
 if(r)return 'test_toad'
 if(v)return 'test_car'
 if(plan.heldPairs.some(([a,b])=>a===toad&&b===car))return 'test_pair'
 return 'train'
}
export const groups=toads.flatMap(toad=>cars.map(car=>({toad,car,actor:'toad',toadKey:'vardrive/toads/'+toad,carKey:'vardrive/cars/'+car,split:splitFor(toad,car)})))
export const train=groups.filter(q=>q.split==='train')
assert.equal(train.length,12)
for(const r of plan.toads.train)assert.equal(train.filter(q=>q.toad===r).length,3)
for(const v of plan.cars.train)assert.equal(train.filter(q=>q.car===v).length,3)
const worlds=groups.flatMap(g=>[...plan.trainingWorlds,...plan.reservedWorlds].map(setting=>({
 toad:g.toad,car:g.car,setting,split:!plan.reservedWorlds.includes(setting)?g.split:g.split==='train'?'test_transfer':'transfer_'+g.split
})))
export function sampleControls(seed){
 const {multiplier,offset,modulus}=plan.permutation
 let k=(seed*multiplier+offset)%modulus
 const v={}
 for(const [field,options] of Object.entries(plan.pose)){v[field]=options[k%options.length];k=Math.floor(k/options.length)}
 return v
}
export const poses=Array.from({length:216},(_,i)=>sampleControls(i))
assert.equal(new Set(poses.map(v=>JSON.stringify(v))).size,216)
const lock={plan:digest(source),selection:digest(JSON.stringify([groups,worlds,poses])),groups,worlds,poses}
if(process.argv.includes('--freeze-vardrive')&&!fs.existsSync(file('freeze.json')))fs.writeFileSync(file('freeze.json'),JSON.stringify(lock,null,2)+'\n')
assert.deepEqual(lock,JSON.parse(fs.readFileSync(file('freeze.json'))))
if(process.argv.includes('--freeze-vardrive'))console.log(lock.selection)
