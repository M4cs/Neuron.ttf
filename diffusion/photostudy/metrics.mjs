import fs from 'node:fs'
import assert from 'node:assert/strict'
import {digest,json,write} from './sources.mjs'
import {sourceImage,palette,W,H,N,lab} from './quantize.mjs'

const p=palette.map(q=>lab(...q)),src=json('out/rights.json').photos
const files=json('out/manifest.json').variants
const geo=json('out/annotations/geometry.json').views
const poses=json('out/annotations/teacher.json').records
const data={}
for(const meta of files){
 const {name,count}=meta
 const raw=fs.readFileSync('out/'+name+'/scenes.u8'),mask=fs.readFileSync('out/'+name+'/masks.u8')
 assert.equal(raw.length,N*count);assert.equal(mask.length,N*count)
 assert.equal(digest(raw),meta.sha256);assert.equal(digest(mask),meta.maskSha256)
 const rows=fs.readFileSync('out/'+name+'/rows.jsonl','utf8').trim().split(/\n/).map(x=>JSON.parse(x))
 data[name]=rows.map((r,i)=>({r,row:raw.subarray(i*N,i*N+N),mask:mask.subarray(i*N,i*N+N)}))
}
const mean=arr=>arr.reduce((a,b)=>a+b,0)/arr.length
const round=x=>Math.round(x*10000)/10000
const d=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1])
const pixel=(bounds,t)=>[(t[0]-bounds.left)*W/bounds.width,(t[1]-bounds.top)*H/bounds.height]
function reference(crop){
 const out=[]
 for(let y=0;y<H;y++)for(let x=0;x<W;x++){
   const sum=[0,0,0]
   for(let j=0;j<4;j++)for(let i=0;i<4;i++){
     const q=((4*y+j)*W*4+4*x+i)*3
     for(let c=0;c<3;c++)sum[c]+=crop[q+c]
   }
   out.push(lab(...sum.map(v=>Math.round(v/16))))
 }
 return out
}
function colorError(a,b){return Math.hypot(a[0]-b[0],a[1]-b[1],a[2]-b[2])}
function analyze(row,ref,teacher){
 let single=0,err=0,bd=0,colorChange=0,edges=0
 const t=fs.readFileSync(teacher.mask)
 assert.equal(digest(t),teacher.maskDigest)
 for(let i=0;i<N;i++){
   const x=i%W,y=i/W|0
   err+=colorError(p[row[i]],ref[i])
   if(x>0&&x<W-1&&y>0&&y<H-1){
     const ns=[i-1,i+1,i-W,i+W]
     if(ns.every(j=>row[i]!==row[j]))single++
     if(ns.some(j=>(t[i]>=128)!==(t[j]>=128))){
       bd++
       if(ns.some(j=>colorError(p[row[i]],p[row[j]])>=15))colorChange++
     }
     if(ns.some(j=>colorError(p[row[i]],p[row[j]])>=15))edges++
   }
 }
 return {deltaE76:round(err/N),distinct:new Set(row).size,singletons:single,
         singletonRate:round(single/((W-2)*(H-2))),strongEdgeRate:round(edges/((W-2)*(H-2))),
         personBoundary:bd,contrastOnBoundary:round(colorChange/bd)}
}
const groups=[]
function joints(view,teacher,rights){
 const [l,r,t,b]=rights.personBox,scale=Math.max((r-l)*teacher.width,(b-t)*teacher.height)
 const joints=[],tips=[]
 for(const side of ['near','far'])for(const limb of ['Arm','Leg']){
   const index=side+limb,list=view.rig[index],near=side==='near'
   const ids=limb==='Arm'?[11,13,15,19]:[23,25,27,31]
   const names=limb==='Arm'?['shoulder','elbow','wrist','index vs grip']:['hip','knee','ankle','toe vs pedal']
   for(let i=0;i<4;i++){
     const m=ids[i]+Number((view.rig.dir===1)===near),q=teacher.landmarks[m],target=list[i],dist=d(target,q)/scale
     const record={id:view.id,point:index+'.'+i,part:names[i],occluded:view.rig.occluded.includes(index+'.'+i),
                   teacher:m,visibility:q[3],errorRelative:round(dist),errorSourcePx:round(d(target,q)),within10:dist<=.10}
     ;(i<3?joints:tips).push(record)
   }
 }
 const wheels=view.wheelComparisons
 return {id:view.id,confidence:round(teacher.confidence),normalizerPx:round(scale),joints,tips,wheels}
}
function visible(mask,bounds,rig){
 const tests=[]
 for(let q of ['nearArm','farArm','nearLeg','farLeg']){
   const [u,v]=pixel(bounds,rig[q][3])
   let found=false,body=0,bike=0,best=Infinity
   for(let y=Math.max(1,Math.floor(v)-6);y<Math.min(H-1,v+6);y++)for(let x=Math.max(1,Math.floor(u)-6);x<Math.min(W-1,u+6);x++){
     const k=y*W+x,dist=Math.hypot(x+.5-u,y+.5-v)
     if(mask[k]===1&&[k-1,k+1,k-W,k+W].some(j=>mask[j]===2))best=Math.min(best,dist)
     if(dist>4)continue
     if(mask[k]===1)body++
     if(mask[k]===2)bike++
   }
   tests.push({part:q,occluded:rig.occluded.includes(q+'.3'),contact:best<=4,closestBoundary:best===Infinity?null:round(best),bodyCells:body,bikeCells:bike})
 }
 return tests
}
const variants=[]
for(let i=0;i<src.length;i++){
 const s=src[i],view=geo[i],teacher=poses[i]
 assert.equal(view.id,s.slug);assert.equal(view.id,teacher.slug)
 const {crop,bounds}=await sourceImage(s)
 const ref=reference(crop)
 groups.push(joints(view,teacher,s))
 for(const [name,rows] of Object.entries(data)){
   for(const {r,row,mask} of rows.filter(x=>x.r.source===s.openID)){
     variants.push({id:view.id,name,actor:r.actor,...analyze(row,ref,teacher),
       support:['semantic','transfer'].includes(name)?visible(mask,bounds,view.rig):[]})
   }
 }
}
function tally(list,key){return {count:list.length,hits:list.filter(item=>item[key]).length}}
const jointsAll=groups.flatMap(x=>x.joints),jointsSeen=jointsAll.filter(x=>!x.occluded)
const tipsAll=groups.flatMap(x=>x.tips),tipsSeen=tipsAll.filter(x=>!x.occluded)
const wheelAll=groups.flatMap(x=>x.wheels),wheelUse=wheelAll.filter(x=>x.accepted)
const byPart=Object.fromEntries([...new Set(jointsSeen.map(x=>x.part))].map(q=>[q,tally(jointsSeen.filter(x=>x.part===q),'within10')]))
const byName=Object.fromEntries(Object.keys(data).map(q=>{
 const rows=variants.filter(x=>x.name===q)
 const summary=Object.fromEntries(['deltaE76','singletonRate','strongEdgeRate','contrastOnBoundary','distinct'].map(k=>[k,round(mean(rows.map(v=>v[k])))]))
 const support=rows.flatMap(x=>x.support)
 if(support.length)summary.support=tally(support.filter(x=>!x.occluded),'contact')
 return [q,summary]
}))
const summary={byName,pose:{PCK10:tally(jointsSeen,'within10'),byPart,
 highVisibility:tally(jointsSeen.filter(x=>x.visibility>=.8),'within10'),
 bySource:Object.fromEntries(groups.map(g=>[g.id,tally(g.joints.filter(q=>!q.occluded),'within10')])),
 hiddenExcluded:jointsAll.length-jointsSeen.length,tipProxy10:tally(tipsSeen,'within10')},
 wheels:{attempted:wheelAll.length,matched:wheelUse.length,total:src.length*2,meanEllipseIoU:round(mean(wheelUse.map(q=>q.ellipseIoU)))}}
const notes=[
 'Descriptive diagnostic on four hand-selected photographs. Repeated bodies sharing a rig are not independent.',
 'Delta E 76 uses the rounded box-filtered RGB source. Singletons differ from all four orthogonal neighbors, excluding the border.',
 'Contrast on boundary counts teacher-mask boundary cells with a four-neighbor Lab distance of at least 15. The strong edge rate is the image-wide baseline. This is not a segmentation score.',
 'Visible joint PCK10 tests a distance of 10% of the longer side of the person box. Manual landmarks were estimated after inspecting teacher outputs. This is a consistency check, not blind validation.',
 'Fingertip and toe distance to grip and pedal are imperfect proxies for contact. Articulated body masks score visible adjacency within four cells of an authored support. These checks detect rasterization losses, not inferred contact.',
 'Wheel candidates must have centers within 60% of the smaller measured ellipse radius. One polo background bike mask failed and is excluded. Ellipses include interiors, visible wheel masks may exclude occlusions.'
]
write('out/metrics.json',{summary,notes,groups,variants})
console.log(JSON.stringify(summary,null,2))
