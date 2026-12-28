// Test-only source panels. These contain authored reference scenes.
import fs from 'node:fs'
import {fileURLToPath} from 'node:url'
import assert from 'node:assert/strict'
import {plan,roles,id,examples} from './split.mjs'
import {panel} from '../caststudy/sheet.mjs'
import {draw} from './render.mjs'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
fs.mkdirSync('pilot',{recursive:true})
const rows=Array.from(examples()),examplesUsed={designs:[],contact:[],pose:[]}
const designs=panel(4,3,4,5)
let n=0
for(const [actor,t] of Object.entries(plan.actors)){
 for(const design of [...t.train,...t.test]){
  const row=rows.find(r=>r.design===design&&r.action===plan.held[actor]&&r.setting===['mountains','cherry grove','city'][Math.floor(n/4)]&&r.light==='sunset'&&r.variant===n%4)
  designs.add(n++,draw(row,2),2);examplesUsed.designs.push(row.id)
 }
}
designs.save('designs')
const contact=panel(4,4,4,5),code=[0,7,9,5,3,11,1,9,6,7,11,12,13,10,8,14,11,3,15,1,12,5,9,6,4,7,13,8,15]
for(const [i,rowid] of [0,1296,2799,2190].entries()) {
 const stages={}
 const r=draw(rows[rowid],2,(name,t)=>{stages[name]=Buffer.from(t.seg)})
 const W=192,parts=Buffer.alloc(W*128),masks=Buffer.alloc(W*128),layers=Buffer.alloc(W*128)
 const prior=(f,k)=>roles[f[r.details.facing==='left'?k:k+W-1-2*(k%W)]]
 const hidden=stages.beforeDoor||stages.farLeg
 for(let k=0;k<parts.length;k++){
  parts[k]=code[r.parts[k]];masks[k]=[0,11,6,1][r.mask[k]]
  if(r.mask[k]===1||r.mask[k]===2)layers[k]=1
  if(r.parts[k]===id.hand&&prior(stages.gear,k)===2)layers[k]=11
  if(hidden&&r.mask[k]===2&&prior(hidden,k)===1)layers[k]=6
 }
 assert(layers.includes(11));if(hidden)assert(layers.includes(6))
 contact.add(4*i,r,2);contact.add(4*i+1,{img:parts},2)
 contact.add(4*i+2,{img:masks},2);contact.add(4*i+3,{img:layers},2)
 examplesUsed.contact.push(rowid)
}
contact.save('contact')
const lighting=panel(3,3,4,5)
for(const [j,base] of [0,2799,2190].entries())for(const [i,light] of plan.lights.entries()){
 const original=rows[base]
 lighting.add(3*j+i,draw({...original,light},2),2)
}
lighting.save('light')
const motion=panel(3,3,4,5)
for(const [j,base] of [0,2799,2190].entries())for(const [i,variant] of [0,4,8].entries()){
 const original=rows[base],r=rows.find(r=>r.design===original.design&&r.action===original.action&&r.setting===original.setting&&r.light===original.light&&r.variant===variant)
 motion.add(3*j+i,draw(r,2),2)
 examplesUsed.pose.push(r.id)
}
motion.save('motion')
fs.writeFileSync('pilot/proofs.json',JSON.stringify(examplesUsed,null,2)+'\n')
console.log(examplesUsed)
