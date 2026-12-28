import {surface} from './surface.mjs'
import {rig} from './rig.mjs'
import {chassis,car} from './vehicle.mjs'
import {driver} from './driver.mjs'
export function draw(row,occlusion=false){
 const s=surface(),q=rig(row)
 chassis(s,q)
 driver(s,q)
 const before=occlusion?Buffer.from(s.parts):null
 car(s,q)
 if(q.facing==='right')s.reflect()
 return {idx:s.idx,parts:s.parts,anchors:q.anchors,before}
}
