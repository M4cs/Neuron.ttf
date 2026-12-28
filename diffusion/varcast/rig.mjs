import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P} from '../designstudy/ink.mjs'
import {splitFor} from './plan.mjs'
import assert from 'node:assert/strict'
const tones={silver:[S,N,I,F],blue:[N,A,C,I],red:[B,R,O,Y],bronze:[S,B,O,Y],purple:[S,V,U,P],golden:[B,O,Y,F],green:[N,L,G,Y],rose:[B,R,P,F]}
const finishes=[[B,R,O,Y],[N,A,C,I],[S,V,U,P],[B,O,Y,F]]
// Coordinates specify the engineering hard points of each chassis. The wheel
// radii fix both axle heights against the same road. A different steering
// triangle, seat rail, and foot position force a different riding posture.
const frames={
 //   front rear radii       seat    steering  peg    neck offset
 dart:       [18,75,10.5,11,55,35,30,28,54,48,-3],
 scrambler:  [18,74,12,11,51,34,27,23,49,46,0],
 cruiser:    [14,73,9,12,54,39,28,22,39,49,2],
 scooter:    [21,73,8,8,54,36,28,24,39,49,1],
 tourer:     [18,72,11,10,53,34,28,24,47,47,-1],
 orbit:      [20,74,13,13,54,35,30,29,54,47,-3]
}
const bodies={
 // shoulder offset, thickness, neck height, face eye offset
 relay:[5,7,11,-6,0],lens:[5,6,12,-6,0],foundry:[7,9,10,-6,-1],
 kestrel:[4,6,11,-7,-1],survey:[5,6,12,-8,0],kettle:[6,8,9,-6,0]
}
const clamp=(x,a,b)=>Math.max(a,Math.min(x,b)),round=Math.round
export function rig(r){
 assert.equal(splitFor(r.robot,r.bike),r.split)
 let [fx,rx,rf,rr,sx,sy,barX,barY,pegX,pegY,dive]=frames[r.bike]
 const [width,radius,torso,ex,ey]=bodies[r.robot]
 const dx=r.cx-52,dy=r.cy-38,below=r.floor-60
 fx+=dx;rx+=dx;sx+=dx;sy+=dy;barX+=dx;barY+=dy;pegX+=dx;pegY+=dy
 const tucked=Number(r.gesture==='tucked'),roll=round((r.lean+7)*.45)
 const center=[sx+roll,sy-1]
 const neck=[center[0]+r.lean+dive-2*tucked,center[1]-torso+3*tucked]
 const head=[clamp(neck[0]-1-round(r.pitch*.5),37+dx,57+dx),clamp(neck[1]-8+round(r.pitch*.7),14+dy,22+dy)]
 const shoulder=[Math.max(neck[0],head[0]+1),neck[1]+2]
 const hub=[barX+r.reach,barY+round(r.bend*.5)+2*tucked]
 const farGrip=[hub[0]-5,hub[1]-2],nearGrip=[hub[0]+5,hub[1]+2]
 const nearShoulder=[shoulder[0]+width,shoulder[1]],farShoulder=[shoulder[0]-width,shoulder[1]]
 const nearElbow=[round(nearShoulder[0]*.74+nearGrip[0]*.26)+1+r.bend,
    Math.min(sy,Math.max(nearGrip[1],nearShoulder[1])+4+r.bend)]
 const farElbow=[round(farShoulder[0]*.52+farGrip[0]*.48)-1,Math.max(farGrip[1],farShoulder[1])+1+round(r.bend*.5)]
 const nearKnee=[center[0]+(pegX-sx< -11?-15:-10)+r.bend,sy+(tucked?2:0)+round(r.pitch*.5)]
 const farKnee=[center[0]-16+r.bend,sy+1]
 const nearFoot=[pegX,pegY],farFoot=[Math.max(fx+13,pegX-10),pegY-2]
 const frontAxle=[fx,r.floor-rf],rearAxle=[rx,r.floor-rr]
 const anchors={hip:center,seat:[sx,sy],neck,face:head,eye:[head[0]+ex,head[1]+ey],
    nearShoulder,farShoulder,nearElbow,farElbow,nearGrip,farGrip,nearKnee,farKnee,nearFoot,farFoot,
    nearPeg:[pegX,pegY+2],farPeg:[farFoot[0],farFoot[1]+2],handlebar:hub,
    frontAxle,rearAxle,frontContact:[fx,r.floor],rearContact:[rx,r.floor]}
 const physical=r.facing==='left'?anchors:Object.fromEntries(Object.entries(anchors).map(([k,[x,y]])=>[k,[95-x,y]]))
 const rim=r.light==='sunset'?Y:r.light==='moonlight'?I:F
 const glint=r.light==='sunset'?O:r.light==='moonlight'?U:C
 return {...r,tucked,rf,rr,sx,sy,fx,rx,dx,dy,below,bodyRadius:radius,
      anchors:physical,a:anchors,ink:tones[r.color],paintInk:finishes[r.paint],
      rim,glint,lens:r.color==='blue'?Y:r.robot==='foundry'?O:C}
}
