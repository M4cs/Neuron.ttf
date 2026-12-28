/* Compare teacher-only rider pose and a contact-constrained pass on the same bicycle.
   Bike and crop are measured in both conditions. These are offline diagnostics. */
import fs from 'node:fs'
import {json,write} from './sources.mjs'
import {render} from './pose.mjs'
import {N,W,H,save,metadata} from './quantize.mjs'

const measure=json('out/annotations/geometry.json').views
const poses=json('out/annotations/teacher.json').records
const sources=json('out/rights.json').photos
const d=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1])
const round=t=>Math.round(t*1e4)/1e4
const mix=(a,b,t)=>[a[0]*(1-t)+b[0]*t,a[1]*(1-t)+b[1]*t]
const plus=(a,x,y)=>[a[0]+x,a[1]+y]
const add=(a,b)=>plus(a,b[0],b[1])
const delta=(a,b)=>plus(a,-b[0],-b[1])
function controls(v,t){
 const list=t.landmarks,direction=v.rig.dir
 const from=i=>list[i].slice(0,2)
 const base=structuredClone(v.rig)
 for(const side of ['near','far'])for(const limb of ['Arm','Leg']){
   const arm=limb==='Arm',near=side==='near'
   const offset=Number((direction===1)===near)
   const ids=(arm?[11,13,15,19]:[23,25,27,31]).map(i=>i+offset)
   base[side+limb]=ids.map(from)
 }
 base.hip=mix(base.nearLeg[0],base.farLeg[0],.5)
 base.neck=mix(base.nearArm[0],base.farArm[0],.5)
 base.head=mix(from(7),from(8),.5)
 const adjusted=structuredClone(base)
 // Determine the contribution of authored supports. Do not read any
 // hand-annotated rider landmarks or derive lengths from the target.
 for(const side of ['near','far'])for(const limb of ['Arm','Leg']){
   const id=side+limb,body=adjusted[id],target=v.rig[id][3]
   const correction=delta(target,body[3])
   body[2]=add(body[2],correction)
   body[1]=add(body[1],mix([0,0],correction,.45))
   body[3]=target
 }
 if(v.rig.seatContact){
   const base=plus(v.rig.seat,direction*20,-32)
   adjusted.hip=base
   for(const id of ['nearLeg','farLeg'])adjusted[id][0]=base
 }
 return {teacher:base,anchored:adjusted}
}
const variants={teacher:[],anchored:[]},diagnostic=[]
for(const [i,v] of measure.entries()){
 const t=poses[i],source=sources[i]
 const c=controls(v,t)
 const [l,r,u,b]=source.personBox,scale=Math.max((r-l)*v.width,(b-u)*v.height)
 const joints=[]
 for(const id of ['nearArm','nearLeg','farArm','farLeg'])for(let j=0;j<3;j++){
   if(v.rig.occluded.includes(id+'.'+j))continue
   const err=key=>round(d(c[key][id][j],v.rig[id][j])/scale)
   joints.push({name:id+'.'+j,teacher:err('teacher'),anchored:err('anchored')})
 }
 diagnostic.push({source:v.id,joints,rigs:c})
 const shade=Buffer.alloc(N,12)
 shade.fill(8,90*W)
 for(const [mode,pose] of Object.entries(c)){
    // Keep the entire bicycle layer fixed at measured locations.
    const {pixels:row,owners:mask}=render(pose,v.bounds,shade,'fox',v.rig)
    variants[mode].push({r:metadata(source,i,v.bounds,mode,'fox'),row,mask})
 }
}
const j=diagnostic.flatMap(q=>q.joints)
const summary={}
for(const [k,rows] of Object.entries(variants)){
 const run=save('diagnostic/'+k,rows.map(x=>x.r),rows.map(x=>x.row),rows.map(x=>x.mask))
 const hits=j.filter(x=>x[k]<=.1).length
 const avg=round(j.reduce((sum,x)=>sum+x[k],0)/j.length)
 summary[k]={hits,n:j.length,meanError:avg,...run}
}
console.log(summary)
write('out/diagnostic/test.json',{summary,notes:[
 'Bicycle geometry, camera, silhouette widths and wardrobe are authored in both runs. The diagnostic background is neutral.',
 'The teacher run replaces rider joints with detections. Its hand and foot position proxies use the index finger and toe respectively.',
 'The anchored run translates wrists and ankles to manually measured grips and pedals, blends that translation into elbows and knees and attaches hips to a measured saddle when seated.',
 'Joint agreement excludes hands and foot tips. The anchors are human data, not model predictions. No model weights were trained.'
],diagnostic})
