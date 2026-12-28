import {surface} from './surface.mjs'
import {rig} from './rig.mjs'
import {tail,body,collar,leg,limb,shoe,hand} from './costume.mjs'
import {backdrop,board,bicycle,pedal,bindings,quilt,handle,sleepMask} from './equipment.mjs'
export function draw(row){
 const b=rig(row),low=surface(),high=surface()
 backdrop(low,b);tail(low,b)
 if(b.ride)board(low,b)
 if(b.bike)bicycle(low,b)
 for(const side of ['far','near']){
  if(b.bike)pedal(low,b,side)
  leg(low,b,side);shoe(low,b,side)
 }
 if(b.ride)bindings(low,b)
 limb(low,b,'far')
 body(low,b)
 hand(low,b,'far')
 if(b.sleep){quilt(high,b);sleepMask(high,b)}
 collar(high,b)
 limb(high,b,'near')
 if(b.bike)handle(high,b)
 hand(high,b,'near')
 if(row.facing==='right'){low.reflect();high.reflect()}
 return {back:low.idx,front:high.idx,backParts:low.parts,frontParts:high.parts,anchors:b.anchors}
}
