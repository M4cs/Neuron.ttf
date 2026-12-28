import fs from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
import {palette} from '../designstudy/split.mjs'
export {palette}
const file=name=>new URL(name,import.meta.url)
export const sha=buf=>createHash('sha256').update(buf).digest('hex')
const src=fs.readFileSync(file('plan.json'),'utf8').replace(/\r\n/g,'\n')
export const plan=JSON.parse(src), id=Object.fromEntries(plan.parts.map((name,i)=>[name,i]))
export const roles=Buffer.from(plan.parts.map((_,i)=>i===0?0:i<=18||i>=33?1:i===30||i===31?3:2))
const groups=[]
for(const [actor,meta] of Object.entries(plan.actors))for(const design of [...meta.train,...meta.test])for(const action of plan.actions){
 const held=meta.held.includes(action),external=meta.test.includes(design)
 const split=held?(external?'test_both':'test_action'):(external?'test_design':'train')
 groups.push({actor,subject:actor,design,source:'wondercast/'+actor+'/'+design,action,verb:action,object:plan.objects[action],split})
}
function mix(z) {
 z=Math.imul(z^(z>>>16),0x7feb352d);z=Math.imul(z^(z>>>15),0x846ca68b)
 return (z^(z>>>16))>>>0
}
export function* examples(){
 let i=0
 for(const g of groups)for(let variant=0;variant<plan.variants;variant++)for(const color of plan.actors[g.actor].colors){
  const split=g.split==='train'&&plan.calibration.includes(variant)?'calibration':g.split
  const facing=variant<8?'left':'right'
  const pose=plan.poses[g.action],prompt='a '+(g.actor==='red panda'&&color==='red'?'':color+' ')+g.actor+' '+pose
  yield {...g,id:i++,seed:mix(plan.seed+(variant%8)),split,variant,facing,gesture:variant%8,color,pose,view:'profile',prompt,caption:prompt}
 }
}
const counts={},hash=createHash('sha256')
for(const q of examples()){
 counts[q.split]=(counts[q.split]||0)+1
 hash.update(JSON.stringify(q)+'\n')
}
assert.deepEqual(counts,plan.expected)
export const freeze={plan:sha(src),groups,counts,selection:hash.digest('hex'),parts:plan.parts,roles:[...roles],palette,transparent:16}
if(process.argv.includes('--freeze')&&!fs.existsSync(file('freeze.json')))fs.writeFileSync(file('freeze.json'),JSON.stringify(freeze,null,2)+'\n')
assert.deepEqual(JSON.parse(fs.readFileSync(file('freeze.json'))),freeze)
if(process.argv.includes('--freeze'))console.log(counts,freeze.selection)
