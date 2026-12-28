import assert from 'node:assert/strict'
import {splitFor,plan} from './plan.mjs'
import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P} from './surface.mjs'
const colors={blue:[N,A,C,I,O],red:[B,R,O,Y,C],golden:[B,O,Y,F,A],purple:[S,V,U,P,Y],green:[N,L,G,Y,C],silver:[S,N,I,F,R]}
// All positions are hand-blocked on the 96 × 64 stage. Endpoints are generated
// from the same joints as their equipment, before assigning the visible layers.
const boards={
 // Face, hip, deck center Y and rise over one half, foot Xs, elbows and hands.
 snowboarding:[
 [39,20,50,38,51,3,33,62,25,31,15,26,57,30,71,32],
 [44,24,55,42,53,-3,34,65,28,36,21,46,64,28,75,20],
 [40,18,50,34,46,7,35,61,25,24,19,15,49,39,42,43],
 [50,16,49,33,48,-6,33,60,31,19,24,10,65,19,73,9],
 [38,23,50,40,52,4,32,61,25,36,22,45,55,26,66,18],
 [47,18,52,36,52,0,34,64,30,28,19,32,63,32,73,40],
 [42,16,54,34,48,-8,34,62,26,22,16,18,63,33,67,41],
 [54,22,46,40,53,-3,32,64,36,33,27,26,69,29,76,21]],
 skateboarding:[
 [45,19,50,37,49,0,34,61,28,31,20,37,61,28,70,19],
 [40,17,51,34,45,6,33,62,24,24,16,17,60,24,68,14],
 [49,19,45,36,48,5,35,61,32,25,23,14,63,32,72,40],
 [38,21,47,39,49,-3,33,62,25,32,19,23,57,31,70,35],
 [49,18,56,37,48,-5,35,62,34,24,26,17,66,30,75,20],
 [43,24,52,41,51,0,33,63,29,35,26,44,58,37,65,43],
 [44,17,50,34,44,-7,33,61,29,19,25,10,61,25,69,16],
 [38,23,51,40,50,1,33,62,26,37,21,46,58,29,71,31]],
 surfing:[
 [40,21,50,39,52,2,31,65,25,32,14,26,58,28,72,33],
 [51,21,45,39,52,-4,32,64,32,22,24,14,68,35,78,41],
 [37,21,47,38,52,5,30,64,23,30,13,32,51,21,61,12],
 [43,17,50,36,49,8,34,62,27,22,20,12,62,32,73,31],
 [42,25,54,42,53,0,32,64,27,38,16,44,59,33,67,26],
 [50,17,52,36,52,0,33,63,33,26,19,29,66,25,77,26],
 [56,20,44,38,50,-6,31,64,37,29,27,21,70,26,78,16],
 [41,19,49,35,49,4,33,64,25,26,14,22,55,19,60,10]]
}
const floorPoses={
 // Face, hip, far knee and foot, near knee and foot, elbow to hand pairs.
 dancing:[
 [51,18,47,36,38,45,30,55,55,45,56,55,36,32,41,38,65,20,72,9],
 [41,19,50,36,45,45,44,55,62,40,73,33,26,23,19,14,58,27,70,24],
 [48,18,51,36,39,43,39,55,60,43,64,54,30,26,29,14,65,25,72,33],
 [53,18,48,36,36,38,25,32,54,45,55,55,37,25,29,18,69,24,74,15],
 [42,20,51,38,38,44,30,55,61,44,67,55,26,31,17,26,59,36,53,41],
 [48,20,45,37,36,45,27,55,53,46,63,51,32,31,32,20,64,32,58,41],
 [49,19,49,37,48,46,46,55,58,42,49,47,34,16,41,6,64,16,57,6],
 [48,18,51,36,37,40,37,52,56,46,60,55,32,30,23,23,62,20,66,10]],
 running:[
 [40,19,51,37,41,45,34,55,63,42,73,36,57,34,68,25,37,39,27,30],
 [43,17,51,35,37,37,26,45,62,43,73,49,60,30,69,39,36,36,27,25],
 [39,21,50,39,39,41,32,54,62,46,71,55,56,24,66,18,32,39,22,32],
 [46,18,52,37,51,46,56,55,41,39,47,49,36,36,26,26,64,32,58,40],
 [38,20,50,38,63,42,75,39,38,42,29,52,28,38,22,27,57,38,67,31],
 [41,18,51,36,63,44,75,48,37,38,27,44,29,30,22,21,59,37,70,29],
 [41,18,52,36,65,42,75,34,47,46,42,55,32,34,22,28,62,30,66,39],
 [44,19,53,37,44,42,53,49,62,44,68,55,60,27,68,19,35,36,27,26]],
 jumping:[
 [48,16,48,33,37,40,27,47,59,40,69,47,33,20,25,10,63,20,71,10],
 [44,16,50,33,36,36,24,39,65,38,77,43,27,26,17,20,60,26,73,26],
 [46,17,52,33,40,35,48,43,59,38,53,46,33,31,39,37,60,29,61,36],
 [44,17,54,34,42,38,29,38,46,42,34,44,30,30,22,35,45,34,36,37],
 [48,17,47,34,42,44,44,53,53,44,51,53,34,17,37,7,62,17,59,7],
 [42,17,51,34,40,38,34,49,62,43,73,37,28,27,21,17,59,32,68,24],
 [47,17,50,34,41,43,51,45,61,43,67,36,32,20,24,13,62,22,72,15],
 [46,17,53,34,66,37,73,29,40,38,29,48,27,27,17,23,58,23,64,12]]
}
const dozing=[
 [29,35,54,44,31,43,21,46,41,49,31,48],
 [35,37,59,44,24,47,17,43,44,48,32,48],
 [31,33,57,42,31,46,23,45,47,44,38,47],
 [31,36,55,45,28,45,18,49,40,50,28,49],
 [25,36,53,44,19,46,11,42,43,48,34,50],
 [34,34,58,43,22,45,16,39,46,48,38,45],
 [29,38,55,46,17,48,13,43,40,49,32,49],
 [32,35,57,43,25,47,16,44,47,47,35,46]]
const round=Math.round
export function deckY(b,x){return b.deck+Math.round((x-48)*b.rise/b.half)}
export function rig(r){
 const {action,gesture:j,design,color}=r
 assert.equal(splitFor(design,j),r.split)
 assert(colors[color]&&['left','right'].includes(r.facing))
 const [dark,base,lit,hi,accent]=colors[color]
 const b={...r,j,dark,base,lit,hi,accent,ride:!!boards[action],bike:action==='cycling',sleep:action==='sleeping'}
 const a={}
 let fx,fy,h,v,feX,feY,fgX,fgY,neX,neY,ngX,ngY
 if(boards[action]){
  let l,r0
  ;[fx,fy,h,v,b.deck,b.rise,l,r0,feX,feY,fgX,fgY,neX,neY,ngX,ngY]=boards[action][j]
  b.half={snowboarding:32,skateboarding:26,surfing:37}[action]
  for(const [s,x] of [['far',l],['near',r0]]){
    const y=deckY(b,x)
    a[s+'Foot']=[x,y-3]
    a[s+'Contact']=[x,y]
    const offset=s==='far'?-6:3
    a[s+'Knee']=[Math.round((h+x)/2)+offset,Math.round((v+y-3)/2)-2-(j%3)]
  }
  a.deckNose=[48-b.half,deckY(b,48-b.half)-2]
  a.deckTail=[48+b.half,deckY(b,48+b.half)-2]
  if(action==='skateboarding'){
   a.frontAxle=[32,deckY(b,32)+5];a.rearAxle=[64,deckY(b,64)+5]
  }
 }else if(floorPoses[action]){
   let x1,y1,x2,y2,x3,y3,x4,y4
   ;[fx,fy,h,v,x1,y1,x2,y2,x3,y3,x4,y4,feX,feY,fgX,fgY,neX,neY,ngX,ngY]=floorPoses[action][j]
   Object.assign(a,{farKnee:[x1,y1],farFoot:[x2,y2],nearKnee:[x3,y3],nearFoot:[x4,y4]})
 }else if(b.sleep){
   ;[fx,fy,h,v,feX,feY,fgX,fgY,neX,neY,ngX,ngY]=dozing[j]
   const end=[77,78,77,78,81,76,78,78][j]
   Object.assign(a,{farKnee:[h+10,v-3],farFoot:[end,43+j%3],nearKnee:[h+7,v+2],nearFoot:[end+1,49+j%2],
    pillow:[fx,fy+6],mattress:[48,55]})
 }else if(b.bike){
   const sway=[0,-2,-3,-1,1,3,2,1][j],lift=[0,1,2,0,1,2,1,0][j]
   fx=43+sway;fy=17+lift;h=55;v=31
   feX=34+sway;feY=31+lift;fgX=24;fgY=28
   neX=42+sway;neY=32+lift;ngX=32;ngY=29
   a.frontAxle=[23,46];a.rearAxle=[70,46];a.saddle=[55,34];a.crank=[49,48]
   a.frontContact=[23,59];a.rearContact=[70,59]
   for(const [i,s] of ['far','near'].entries()){
     const ang=(j+(i===0?4:0))*Math.PI/4
     const px=49+(i===0?-3:3)+round(6*Math.cos(ang)),py=48+round(6*Math.sin(ang))
     a[s+'Pedal']=[px,py];a[s+'Foot']=[px+1,py-3]
     a[s+'Knee']=[px-(i?4:6)+round(Math.sin(ang)*2),v+round((py-41)*.5)]
   }
 }else throw Error('Unknown action')
 const n=fy+9
 const m=fx+round((h-fx)*.2)
 a.face=[fx,fy];a.neck=[fx,n];a.hip=[h,v]
 a.farShoulder=[m-5,n+2];a.nearShoulder=[m+5,n+2]
 a.farElbow=[feX,feY];a.farGrip=[fgX,fgY]
 a.nearElbow=[neX,neY];a.nearGrip=[ngX,ngY]
 if(b.sleep){a.farShoulder=[fx+2,n-2];a.nearShoulder=[fx+6,n+2]}
 const anchors=Object.fromEntries(Object.entries(a).map(([k,[x,y]])=>[k,[r.facing==='right'?95-x:x,y]]))
 return {...b,a,anchors,fx,fy,h,v,m,n}
}
