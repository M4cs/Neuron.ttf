import assert from 'node:assert/strict'
import {rig as motion} from '../varmotion/rig.mjs'
import {rig as motor} from '../varmotor/rig.mjs'
import {plan as v,splitFor,designs} from '../varmotion/plan.mjs'
import {plan as c} from '../varmotor/plan.mjs'
import {backdrop,board,bicycle,pedal,bindings,quilt,handle,sleepMask} from '../varmotion/equipment.mjs'
import {frame,cushion,footrest,grips,door} from '../varmotor/equipment.mjs'

export const actions=Object.keys({...v.actions,...c.actions})
export const colors=v.colors
export {designs}
export const parts=Array.from(new Set([...v.parts,...c.parts,'tail','fur','feather','nearWing','farWing','paw','chest','belly','nearPaw','farPaw']))
export const id=Object.fromEntries(parts.map((name,i)=>[name,i]))
const mot=new Set(Object.keys(c.actions))
export function rig(row={}){
 const {action='cycling',design='ridge',gesture=0,color='blue',facing='left'}=row
 assert(actions.includes(action)&&colors.includes(color)&&['left','right'].includes(facing))
 const select=mot.has(action),plan=select?c:v
 const q={action,design,gesture,color,facing,split:splitFor(design,gesture),radius:11,pose:plan.actions[action][gesture],object:plan.objects[action]}
 if(select)q.vehicle=c.props[action][designs.indexOf(design)]
 return (select?motor:motion)(q)
}
export const order=['background','frame','seat','binding','cover','controls','door']
export function draw(row={},art={},allocate=surface){
 const b=rig(row),low=allocate(),high=allocate(),veh=mot.has(b.action)
 const run=(name,s,side)=>art[name]?.(s,b,side)
 if(!veh)backdrop(low,b)
 run('tail',low)
 if(veh){
   run('leg',low,'far');run('shoe',low,'far')
   frame(low,b);run('limb',low,'far')
   run('body',low);cushion(low,b)
   run('leg',low,'near');run('shoe',low,'near');footrest(low,b)
 }else{
   if(b.ride)board(low,b)
   if(b.bike)bicycle(low,b)
   for(const side of ['far','near']){
     if(b.bike)pedal(low,b,side)
     run('leg',low,side);run('shoe',low,side)
   }
   if(b.ride)bindings(low,b)
   run('limb',low,'far');run('body',low);run('hand',low,'far')
 }
 if(b.sleep){quilt(high,b);if(art.mask!==false)sleepMask(high,b)}
 run('collar',high);run('limb',high,'near')
 if(veh){grips(high,b);run('hand',high,'far')}
 else if(b.bike)handle(high,b)
 run('hand',high,'near')
 if(veh)door(high,b)
 if(b.facing==='right'){low.reflect();high.reflect()}
 return {back:low.idx,front:high.idx,backParts:low.parts,frontParts:high.parts,anchors:b.anchors}
}
export function layers(row={}){
 const b=rig(row),veh=mot.has(b.action),p=Object.fromEntries(order.map(k=>[k,surface()]))
 if(veh){
  frame(p.frame,b);cushion(p.seat,b);footrest(p.binding,b);grips(p.controls,b);door(p.door,b)
 }else{
  backdrop(p.background,b)
  if(b.ride){board(p.frame,b);bindings(p.binding,b)}
  if(b.bike){bicycle(p.frame,b);for(const side of ['far','near'])pedal(p.seat,b,side);handle(p.controls,b)}
  if(b.sleep){quilt(p.cover,b);sleepMask(p.controls,b)}
 }
 if(b.facing==='right')for(const s of Object.values(p))s.reflect()
 return {...draw(row),...p}
}
import {surface} from './surface.mjs'
export {surface}
