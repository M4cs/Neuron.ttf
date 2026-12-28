import fs from 'node:fs'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {palette} from '../designstudy/split.mjs'
export {palette}
const file=k=>new URL(k,import.meta.url)
const raw=fs.readFileSync(file('plan.json'),'utf8').replace(/\r\n/g,'\n')
export const digest=x=>createHash('sha256').update(x).digest('hex')
export const plan=JSON.parse(raw),id=Object.fromEntries(plan.parts.map((k,i)=>[k,i]))
export const roles=plan.parts.map((k,i)=>i===0?0:i<id.frontTire?1:i<id.accent?2:3)
export const designs=[...plan.designs.train,...plan.designs.test],actions=Object.keys(plan.actions)
export function splitFor(design,gesture){
 assert(designs.includes(design)&&Number.isInteger(gesture)&&gesture>=0&&gesture<8)
 const a=plan.designs.test.includes(design),b=plan.poses.test.includes(gesture)
 return a?b?'test_both':'test_design':b?'test_pose':'train'
}
export function* examples(){
 let i=0
 for(const action of actions)for(const design of designs)for(let gesture=0;gesture<8;gesture++)for(const color of plan.colors){
  const split=splitFor(design,gesture),pose=plan.actions[action][gesture]
  yield {id:i++,vehicle:plan.props[action][designs.indexOf(design)],action,verb:action,design,costume:design,object:plan.objects[action],pose,gesture,color,split,
    radius:plan.radius,facing:'left',source:'varmotor/'+design+'/'+action+'/'+gesture}
 }
}
const hash=createHash('sha256'),counts={}
for(const r of examples()){hash.update(JSON.stringify(r)+'\n');counts[r.split]=(counts[r.split]??0)+1}
assert.deepEqual(counts,plan.counts)
export const freeze={plan:digest(raw),selection:hash.digest('hex'),counts,palette,roles}
if(process.argv.includes('--freeze-motor')&&!fs.existsSync(file('freeze.json')))fs.writeFileSync(file('freeze.json'),JSON.stringify(freeze,null,2)+'\n',{flag:'wx'})
assert.deepEqual(freeze,JSON.parse(fs.readFileSync(file('freeze.json'))))
if(process.argv.includes('--freeze-motor'))console.log(freeze.selection,counts)
