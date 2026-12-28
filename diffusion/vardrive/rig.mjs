import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P} from './surface.mjs'
import {splitFor} from './plan.mjs'
import assert from 'node:assert/strict'
const tones={blue:[N,A,C,I],green:[N,L,G,Y],golden:[B,O,Y,F],purple:[S,V,U,P],rose:[B,R,P,F]}
const finishes=[[B,R,O,Y],[N,A,C,I],[S,V,U,P],[B,O,Y,F]]
const light={daylight:[F,I,C,N],sunset:[Y,O,P,B],moonlight:[I,U,V,N],dawn:[P,Y,U,V]}
// Wheel centers, tire radii, steering and windshield hard points.
// y coordinates follow the shared floor, x goes from front to rear.
const models={
 //          axles  radii  hub   screen top   screen foot  chair back    door
 roadster: [19,75,8.5,9,36,29,  28,20,        20,36,       63,27,         37],
 fin:      [20,73,8,8,  36,29,  29,19,        22,35,       64,27,         36],
 buggy:    [17,77,11,12,37,28,  26,18,        21,34,       64,26,         37],
 tourer:   [18,75,9,9,  37,28,  25,16,        24,35,       64,25,         36],
 racer:    [17,77,9,11, 37,30,  27,24,        20,36,       63,27,         38],
 landau:   [21,73,9,9,  36,28,  27,16,        22,33,       64,26,         36]
}
const builds={
 // Torso width, neck height, jaw center, near eye, far eye, collar height
 brook: [7.5,13,-2,-10,  1,-5,   -8,-5, 2],
 dune:  [9,12,-2,-10,  -1,-4,   -9,-3, 1],
 willow:[6,14,-2,-10,   2,-5,   -7,-5, 2],
 spade: [8.5,12,-1,-10, 1,-4,   -8,-3, 1],
 moss:  [9,13,-1,-10,   1,-4,   -9,-4, 2],
 cinder:[7,14,-3,-9,    0,-4,   -8,-4, 1]
}
export function rig(r){
 assert.equal(r.split,splitFor(r.toad,r.car))
 const [fx,rx,rf,rr,wheelX,wheelY,sx,sy,baseX,baseY,seatX,seatY,doorY]=models[r.car]
 const [width,neckH,hx,hy,ex,ey,tx,ty,collar]=builds[r.toad]
 const dx=r.cx-55,dy=r.cy-41,ground=r.floor-59,adj=dy-ground
 const hub=[wheelX+dx+r.reach,wheelY+dy+r.bounce]
 const farGrip=[hub[0]-5.5,hub[1]-r.steering],nearGrip=[hub[0]+5.5,hub[1]+r.steering]
 const hip=[r.cx,r.cy],neck=[r.cx+r.lean,r.cy-neckH+.5*r.bounce]
 const head=[neck[0]+hx-.5*r.pitch,neck[1]+hy+r.pitch]
 const nearShoulder=[neck[0]+width-2,neck[1]+collar],farShoulder=[neck[0]-width+2,neck[1]+collar]
 const nearElbow=[nearShoulder[0]-2+r.reach/2,neck[1]+6+r.steering*.5]
 const farElbow=[(farShoulder[0]+hub[0])*.5,neck[1]+5-r.steering*.5]
 const nearKnee=[r.cx-12,r.cy-1],farKnee=[r.cx-16,r.cy-1]
 const nearFoot=[r.cx-11,r.cy+6],farFoot=[r.cx-17,r.cy+5]
 const a={hip,neck,face:head,eye:[head[0]+ex,head[1]+ey],farEye:[head[0]+tx,head[1]+ty],
   nearShoulder,farShoulder,nearElbow,farElbow,nearGrip,farGrip,nearKnee,farKnee,nearFoot,farFoot,
   wheelHub:hub,handlebar:hub,seat:[seatX+dx,seatY+ground+2],door:[r.cx,doorY+ground],
   windshield:[sx+dx,sy+ground],windshieldFoot:[baseX+dx,baseY+ground],
   frontAxle:[fx+dx,r.floor-rf],rearAxle:[rx+dx,r.floor-rr],frontContact:[fx+dx,r.floor],rearContact:[rx+dx,r.floor]}
 const anchors=r.facing==='left'?a:Object.fromEntries(Object.entries(a).map(([key,[x,y]])=>[key,[95-x,y]]))
 const [rim,glint,bounceLight,shade]=light[r.light]
 return {...r,anchors,a,fx,rx,rf,rr,width,dx,dy,ground,sx,sy,baseX,baseY,seatX,seatY,doorY,
   ink:tones[r.color],paintInk:finishes[r.paint],rim,glint,bounceLight,shade}
}
