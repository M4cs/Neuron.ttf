import assert from 'node:assert/strict'
import {rig as machine} from '../varcast/rig.mjs'
import {rig as coupe} from '../vardrive/rig.mjs'
import {splitFor as bikeSplit} from '../varcast/plan.mjs'
import {splitFor as carSplit} from '../vardrive/plan.mjs'
import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P} from './surface.mjs'
import {splitFor,designs,plan} from './plan.mjs'
const colors={blue:[N,A,C,I,O],red:[B,R,O,Y,C],golden:[B,O,Y,F,A],purple:[S,V,U,P,Y],green:[N,L,G,Y,C],silver:[S,N,I,F,R]}
// Head, arm placement, steering, seat shift and knee advance. No face drawing.
const rider=[
 [45,17, 0, 0, 0,0],[41,20,-1, 2,-1,1],[50,16, 1,-1, 1,2],[43,18, 2, 1, 0,-2],
 [48,18,-1,-2, 1,0],[42,16, 1, 2,-2,-1],[40,19,0, 1,-1,2],[49,17,-2, 0, 0,-2]]
const driver=[
 [51,18,0,0,0],[46,20,-1,-2,0],[55,16,1,0,-1],[49,17,1,-2,1],
 [52,19,-1,2,-1],[47,18,0,1,1],[53,17,2,2,1],[45,21,-1,-1,0]]
export function rig(r){
 const {action,design,gesture:j,color}=r
 assert.equal(r.split,splitFor(design,j))
 const d=designs.indexOf(design),motor=action==='riding',vehicle=plan.props[action][d]
 const [dark,base,lit,hi,accent]=colors[color]
 const [fx0,fy0,reach,bend,shift,knee]=(motor?rider:driver)[j]
 const opt={light:'daylight',paint:[0,1,3,2][d],facing:'left',color:'blue',lean:-5,pitch:0,reach}
 // The old rig supplies only frame hard points. Replace all human/robot addresses.
 const prop=motor?machine({...opt,robot:'relay',bike:vehicle,split:bikeSplit('relay',vehicle),cx:52,cy:38,floor:59,bend,gesture:'neutral'})
 :coupe({...opt,toad:'brook',car:vehicle,split:carSplit('brook',vehicle),cx:55,cy:41,floor:59,steering:bend,bounce:shift})
 const {eye,farEye,...a}=prop.a
 const fx=fx0+(motor?[0,-1,2,0][d]:0),fy=fy0+(motor?[0,0,1,0][d]:0)
 const h=motor?prop.sx+shift:55,v=motor?prop.sy-1:41,n=fy+9,m=fx+Math.round((h-fx)*.2)
 Object.assign(a,{face:[fx,fy],hip:[h,v],neck:[fx,n],nearShoulder:[m+5,n+2],farShoulder:[m-5,n+2]})
 if(motor){
   a.nearKnee=[h+(vehicle==='cruiser'?-15:-10)+knee,v+1+(j%2)]
   a.farKnee=[h-16+knee,v+2]
   a.saddle=a.seat
 }else{
   a.nearFoot=[43,47];a.farFoot=[38,46];a.nearKnee=[43,41];a.farKnee=[39,40]
 }
 a.nearElbow=[Math.round((m+5)*.68+a.nearGrip[0]*.32)+2+(j%2),Math.min(motor?36:34,Math.max(n+4,a.nearGrip[1]+3)+j%3)]
 a.farElbow=[Math.round((m-5)*.5+a.farGrip[0]*.5)-1,Math.min(34,Math.max(n+2,a.farGrip[1]+1)+j%3)]
 prop.a=a
 const anchors=Object.fromEntries(Object.entries(a).map(([k,[x,y]])=>[k,[r.facing==='right'?95-x:x,y]]))
 return {...r,prop,a,anchors,fx,fy,h,v,m,n,j,dark,base,lit,hi,accent,bike:motor,ride:false,sleep:false,motor,car:!motor}
}
