// Evaluation-only geometry check. No backdrop or composite is a training array.
import fs from 'node:fs'
import {fileURLToPath} from 'node:url'
import {plane} from '../detailstudy/draw.mjs'
import {world} from '../scenestudy/world.mjs'
import {panel} from '../caststudy/sheet.mjs'
import {draw} from './render.mjs'
import {train,id,digest,plan} from './plan.mjs'
import assert from 'node:assert/strict'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const proof=panel(3,4,4,5),records=[]
const cases=[
 ['courier','dart','purple',1,'city','sunset',-8,0,0,-2,'upright'],
 ['willow','scrambler','rose',3,'sea cliffs','daylight',-6,-2,2,0,'tucked'],
 ['angora','cruiser','silver',0,'cherry grove','moonlight',-4,2,2,0,'upright'],
 ['jack','scooter','golden',2,'city','daylight',-10,2,-2,2,'tucked']
]
for(const [i,[rabbit,bike,color,paint,setting,light,lean,bend,reach,pitch,gesture]] of cases.entries()){
 const q=train.find(r=>r.rabbit===rabbit&&r.bike===bike)
 assert(q&&plan.trainingWorlds.includes(setting))
 const meta={...q,actor:'rabbit',view:'profile',facing:'left',cx:52,cy:38,floor:60,color,paint,light,lean,bend,reach,pitch,gesture}
 const a=draw(meta),r={meta,controls:a.anchors,source:digest(a.idx),parts:digest(a.parts),worlds:[]}
 for(const [j,place] of [setting,'mountains'].entries()){
  const bg=plane()
  world(bg,{seed:4321+3*i,sun:[12+3*i,12,6],horizon:34,light,setting:place,cx:52,cy:38,horizonLine:60,bike:true,rim:8})
  let ink=0,same=0
  for(let k=0;k<a.idx.length;k++){
    if(a.idx[k]===16)continue
    ink++;if(a.idx[k]===bg.pixels[k])same++
    bg.pixels[k]=a.idx[k]
  }
  proof.add(i*3+j,{img:bg.pixels},2)
  r.worlds.push({setting:place,role:j?'held reference':'familiar reference',ink,coincident:same,visible:1-same/ink,digest:digest(bg.pixels)})
 }
 const img=Buffer.alloc(a.parts.length,1)
 for(const [j,p] of a.parts.entries()){
   if(!p)continue
   img[j]=p<15?10:2
   if([id.farHand,id.nearHand,id.nearFoot].includes(p))img[j]=6
   if([id.farGrip,id.nearGrip,id.footpeg,id.seat].includes(p))img[j]=8
   if(p===id.eye)img[j]=14
   if(p===id.antenna)img[j]=11
 }
 proof.add(i*3+2,{img},2)
 records.push(r)
}
proof.save('road-context')
fs.writeFileSync('pilot/road-context.json',JSON.stringify(records,null,2)+'\n')
