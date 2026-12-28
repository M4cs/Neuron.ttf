import {surface} from './surface.mjs'
import {rig} from './rig.mjs'
import {rear,controls,saddle,peg} from './chassis.mjs'
import * as rider from './robots.mjs'
export function compose(s,b,art=rider){
 art.leg(s,b,'far')
 rear(s,b)
 art.back(s,b)
 art.arm(s,b,'far')
 art.torso(s,b)
 saddle(s,b)
 art.leg(s,b,'near')
 peg(s,b)
 art.face(s,b)
 art.arm(s,b,'near')
 controls(s,b)
 art.hands(s,b)
 if(b.facing==='right')s.reflect()
 return {idx:s.idx,parts:s.parts,anchors:b.anchors}
}
export function draw(record){return compose(surface(),rig(record))}
