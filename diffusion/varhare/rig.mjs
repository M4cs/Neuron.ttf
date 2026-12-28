import {rig as engineering} from '../varcast/rig.mjs'
import {splitFor as chassisGroup} from '../varcast/plan.mjs'
import {splitFor,plan} from './plan.mjs'
import assert from 'node:assert/strict'
const anatomy={
 // chest width, neck rise, head offset, muzzle, pupil, near ear, far ear
 courier:  [5,0,0,0,-10,-4, -1,11,-14,-3,-15],
 willow:   [6,1,1,0,-11,-4,  0,14,  8,-11,4],
 angora:   [7,1,1,1,-11,-4, -1,15,-12,-2,-14],
 jack:     [4,-1,-1,0,-13,-5,-1,23,-12,10,-15],
 snowshoe: [7,0,1,1,-10,-3, -1,10,-13,-5,-12],
 patch:    [5,0,0,1,-11,-4,  0,18,-4,-2,-15]
}
export function rig(r){
 assert.equal(r.actor,'rabbit')
 assert.equal(splitFor(r.rabbit,r.bike),r.split)
 assert(plan.colors.includes(r.color))
 const b=engineering({...r,robot:'relay',split:chassisGroup('relay',r.bike)})
 delete b.robot;b.split=r.split
 const [wide,rise,offset,down,muzzle,eye,ey,tx,ty,ux,uy]=anatomy[r.rabbit]
 const a=b.a
 const x=Math.max(37+b.dx,a.face[0]+offset),y=Math.max(17+b.dy,a.face[1]+down)
 a.face=[x,y];a.eye=[x+eye,y+ey];a.nose=[x+muzzle,y+2]
 const tilt=r.pitch+Math.round(r.reach*.5)
 const safe={angora:4.75,jack:4.25,courier:3.25,snowshoe:4.25}[r.rabbit]??2.5
 const nearY=y+ty+Math.round(tilt*.6),farY=y+uy+r.pitch
 a.nearEar=[x+tx+(b.tucked?2:0)+Math.max(0,Math.round(safe-nearY)),Math.max(safe,nearY)]
 a.farEar=[x+ux+(b.tucked?2:0)+Math.max(0,Math.round(safe-farY)),Math.max(safe,farY)]
 const neck=[Math.round((x+a.neck[0])*0.5)+1,a.neck[1]+rise]
 a.neck=neck
 const sy=neck[1]+1
 a.nearShoulder=[neck[0]+wide,sy]
 a.farShoulder=[neck[0]-wide+1,sy]
 a.nearElbow=[Math.round((a.nearShoulder[0]*2+a.nearGrip[0])/3)+1+r.bend,
   Math.min(b.sy,Math.max(sy,a.nearGrip[1])+3+r.bend)]
 a.farElbow=[Math.round((a.farShoulder[0]+a.farGrip[0])*.5)-1,Math.max(sy,a.farGrip[1])+2+Math.round(r.bend*.5)]
 a.nearKnee=[a.nearKnee[0]-(r.rabbit==='jack'?2:r.rabbit==='willow'?-1:0),a.nearKnee[1]+2]
 a.tail=[a.hip[0]+8,a.hip[1]-3-(r.rabbit==='angora'?2:0)]
 b.anchors=b.facing==='left'?a:Object.fromEntries(Object.entries(a).map(([k,[x,y]])=>[k,[95-x,y]]))
 b.wide=wide
 return b
}
