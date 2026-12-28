import fs from 'node:fs'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
const file=name=>new URL(name,import.meta.url)
export const digest=buf=>createHash('sha256').update(buf).digest('hex')
const source=fs.readFileSync(file('plan.json'),'utf8').replace(/\r\n/g,'\n')
export const plan=JSON.parse(source),id=Object.fromEntries(plan.parts.map((q,i)=>[q,i]))
export const actorParts=Object.values(id).filter(k=>k>0&&k<id.frontTire)
export const robots=[...plan.robots.train,...plan.robots.test],bikes=[...plan.bikes.train,...plan.bikes.test]
export function splitFor(robot,bike){
 assert(robots.includes(robot)&&bikes.includes(bike),'Unknown design')
 const r=plan.robots.test.includes(robot),v=plan.bikes.test.includes(bike)
 if(r&&v)return 'test_both'
 if(r)return 'test_robot'
 if(v)return 'test_bike'
 if(plan.heldPairs.some(([a,b])=>a===robot&&b===bike))return 'test_pair'
 return 'train'
}
export const groups=robots.flatMap(robot=>bikes.map(bike=>({robot,bike,robotKey:'varcast/robots/'+robot,bikeKey:'varcast/bikes/'+bike,split:splitFor(robot,bike)})))
export const train=groups.filter(q=>q.split==='train')
assert.equal(train.length,12)
for(const r of plan.robots.train)assert.equal(train.filter(q=>q.robot===r).length,3)
for(const v of plan.bikes.train)assert.equal(train.filter(q=>q.bike===v).length,3)
const lock={plan:digest(source),selection:digest(JSON.stringify(groups)),groups}
if(process.argv.includes('--freeze-varcast')&&!fs.existsSync(file('freeze.json')))fs.writeFileSync(file('freeze.json'),JSON.stringify(lock,null,2)+'\n')
assert.deepEqual(lock,JSON.parse(fs.readFileSync(file('freeze.json'))))
if(process.argv.includes('--freeze-varcast'))console.log(lock.selection)
