import fs from 'node:fs'
import {parts} from '../varskeleton/index.mjs'
import {palette} from '../designstudy/split.mjs'
import {plan as mot} from '../varmotion/plan.mjs'
import {plan as car} from '../varmotor/plan.mjs'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
const file=k=>new URL(k,import.meta.url)
export const designs=['fox','raccoon','bear','cat','hare','dog','skunk']
const roles=parts.map((n,i)=>!i?0:(i<17||i>=parts.indexOf('tail'))?1:((i>=parts.indexOf('snow')&&i<=parts.indexOf('shadow'))||n==='accent')?3:2)
const actions={...mot.actions,driving:car.actions.driving,riding:car.actions.riding}
for(const k in actions)actions[k]=actions[k].slice(0,7)
actions.running=['extension','collection','strike','push off','reach','landing','recoil']
actions.jumping=['flying leap','tuck','bound','drop','rise','launch','landing']
actions.sleeping=['crescent','deep curl','recline','paws together','sprawl','nose tuck','snug']
export const plan={name:'Varfur',version:1,width:192,height:128,anchorSpace:[96,64],radius:11,transparent:16,facing:'left',
 poses:{train:[0,1,2,3,4,5],test:[6]},designs:{train:designs.slice(0,6),test:designs.slice(6)},
 colors:['white','black','brown','golden','red','blue','green','purple','pink','silver'],
 actions,objects:{...mot.objects,...car.objects,sleeping:'pillow'},parts,roles,palette,
 counts:{train:3600,test_pose:600,test_design:600,test_both:100}}
export const equipmentColor=k=>({white:'blue',black:'red',brown:'golden',pink:'purple'}[k]||k)
export function* examples(){
 let id=0
 for(const action of Object.keys(actions))for(const design of designs)for(let gesture=0;gesture<7;gesture++)for(const color of plan.colors){
  const held=plan.designs.test.includes(design),test=gesture===6
  const split=held?(test?'test_both':'test_design'):(test?'test_pose':'train')
  yield {id:id++,action,verb:action,design,costume:design,object:plan.objects[action],pose:actions[action][gesture],gesture,color,
   equipment:equipmentColor(color),split,radius:plan.radius,facing:'left',source:'varfur/'+design+'/'+action+'/'+gesture}
 }
}
const counts={},h=createHash('sha256'),raw=JSON.stringify(plan,null,2)+'\n'
for(const q of examples()){counts[q.split]=(counts[q.split]||0)+1;h.update(JSON.stringify(q)+'\n')}
assert.deepEqual(plan.counts,counts)
export const freeze={plan:createHash('sha256').update(raw).digest('hex'),selection:h.digest('hex'),counts}
if(process.argv.includes('--freeze-fur')){
 for(const [name,text] of [['plan.json',raw],['freeze.json',JSON.stringify(freeze,null,2)+'\n']])
   if(!fs.existsSync(file(name)))fs.writeFileSync(file(name),text,{flag:'wx'})
}
for(const [name,item] of [['plan.json',plan],['freeze.json',freeze]])assert.deepEqual(JSON.parse(fs.readFileSync(file(name))),item)
