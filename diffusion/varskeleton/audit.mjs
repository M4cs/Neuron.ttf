import fs from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
import {draw,rig,layers,parts,order} from './index.mjs'
import {draw as original} from '../varmotion/render.mjs'
import * as kit from '../varmotion/costume.mjs'
const disk=k=>new URL(k,import.meta.url),m=JSON.parse(fs.readFileSync(disk('layers.json')))
const hash=createHash('sha256'),counts={},body=new Set(['torso','collar','hood','cape','scarf','farArm','nearArm','farHand','nearHand','farLeg','nearLeg','farFoot','nearFoot','belt','trim','seam'])
let matches=0,active=0
for(const r of m.rows){
 const q=rig(r),a=layers(r)
 assert.deepEqual(q.a,r.anchors)
 assert.deepEqual(q.a.neck,[q.fx,q.fy+9])
 assert.equal(r.split,q.split)
 counts[r.split]=(counts[r.split]||0)+1
 if(r.action!=='riding'&&r.action!=='driving'){
    const o=original({...r,facing:'left'}),d=draw(r,kit)
    for(const k of ['back','front','backParts','frontParts','anchors'])assert.deepEqual(d[k],o[k])
    matches++
 }
 for(const k of ['back','front','backParts','frontParts'])hash.update(a[k])
 for(const k of order){
   const p=a[k].parts,c=a[k].idx
   for(const k of new Set(p)){
     if(parts[k]==='trim'&&r.vehicle)continue
     assert(!body.has(parts[k]),parts[k])
   }
   for(let i=0;i<p.length;i++){
    if((c[i]===16)!==(p[i]===0)||c[i]>16||p[i]>=parts.length)throw Error('Plane index failure')
    if(p[i])active++
   }
 }
}
assert.equal(matches,1536)
assert.deepEqual(counts,{train:1080,test_pose:360,test_design:360,test_both:120})
const report={rows:m.rows.length,counts,active,unchangedMotion:matches,sha:hash.digest('hex')}
const output=JSON.stringify(report,null,2)+'\n'
if(process.argv.includes('--check'))assert.equal(output,fs.readFileSync(disk('js.json'),'utf8').replace(/\r\n/g,'\n'))
else fs.writeFileSync(disk('js.json'),output)
console.log(report)
