import fs from 'node:fs'
import assert from 'node:assert/strict'
import {plan as original,digest,id} from '../varcast/plan.mjs'
const file=name=>new URL(name,import.meta.url)
const source=fs.readFileSync(file('plan.json'),'utf8').replace(/\r\n/g,'\n')
export const plan=JSON.parse(source)
export {digest,id}
assert.deepEqual(original.bikes,plan.bikes)
assert.equal(JSON.parse(fs.readFileSync(file('../varcast/freeze.json'))).selection,plan.base)
assert.deepEqual(plan.reservedWorlds,['mountains'])
assert(plan.trainingWorlds.every(s=>!plan.reservedWorlds.includes(s)))
export const rabbits=[...plan.rabbits.train,...plan.rabbits.test],bikes=[...plan.bikes.train,...plan.bikes.test]
export function splitFor(rabbit,bike){
 assert(rabbits.includes(rabbit)&&bikes.includes(bike),'Unknown design')
 const r=plan.rabbits.test.includes(rabbit),v=plan.bikes.test.includes(bike)
 if(r&&v)return 'test_both'
 if(r)return 'test_rabbit'
 if(v)return 'test_bike'
 if(plan.heldPairs.some(([a,b])=>a===rabbit&&b===bike))return 'test_pair'
 return 'train'
}
export const groups=rabbits.flatMap(rabbit=>bikes.map(bike=>({rabbit,bike,actor:'rabbit',rabbitKey:'varhare/riders/'+rabbit,bikeKey:'varcast/bikes/'+bike,split:splitFor(rabbit,bike)})))
export const train=groups.filter(q=>q.split==='train')
assert.equal(train.length,12)
for(const r of plan.rabbits.train)assert.equal(train.filter(q=>q.rabbit===r).length,3)
for(const v of plan.bikes.train)assert.equal(train.filter(q=>q.bike===v).length,3)
const worlds=groups.flatMap(g=>[...plan.trainingWorlds,...plan.reservedWorlds].map(setting=>({
 rabbit:g.rabbit,bike:g.bike,setting,split:!plan.reservedWorlds.includes(setting)?g.split:g.split==='train'?'test_transfer':'transfer_'+g.split
})))
const lock={plan:digest(source),selection:digest(JSON.stringify([groups,worlds])),groups,worlds}
if(process.argv.includes('--freeze-varhare')&&!fs.existsSync(file('freeze.json')))fs.writeFileSync(file('freeze.json'),JSON.stringify(lock,null,2)+'\n')
assert.deepEqual(lock,JSON.parse(fs.readFileSync(file('freeze.json'))))
if(process.argv.includes('--freeze-varhare'))console.log(lock.selection)
