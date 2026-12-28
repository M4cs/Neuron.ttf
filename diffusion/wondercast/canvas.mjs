import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P} from '../designstudy/ink.mjs'
import {plan,id} from './split.mjs'

// Balance subject appearance across both canvas contents at every pose.
// An explicit canvas value overrides this allocation for matched comparisons.
export function canvasFor(r){
 if(r.action!=='painting')return null
 const j=plan.actors[r.actor].colors.indexOf(r.color)
 const canvas=r.canvas??((j+r.gesture)%2?'landscape':'wizard')
 if(!['wizard','landscape','empty'].includes(canvas))throw new Error('Unknown canvas')
 return canvas
}
export function paint(s,b){
 if(b.canvas==='empty')return
 const g=s.brush(id.paint,...b.board)
 if(b.canvas==='wizard'){
  // A hand-painted portrait in a separate design language from the actor.
  g.r(I,4,4,27,27)
  g.p(C,4,23,12,16,23,11,27,9,27,27,4,27)
  g.sparkle(F,7,8);g.sparkle(F,24,17);g.d(Y,23,7)
  g.fill(V,6,26,8,22,14,20,20,20,24,23,25,26)
  g.l(U,1,8,25,10,22,12,22);g.l(Y,1,21,22,23,24,23,26)
  g.oval(B,15,16,6.1,5.1);g.e(O,14,16,5,4.4);g.e(Y,12,16,3,3)
  g.p(K,10,17,14,19,19,16,20,20,18,23,17,21,15,26,14,24,12,25,12,22,10,22)
  g.p(I,11,18,14,19,19,17,19,20,17,22,17,20,15,24,14,22,13,23,13,21,11,21)
  g.p(F,10,18,13,19,16,18,14,21,13,20,12,21)
  g.e(O,12,17,1.5,1);g.d(P,11,17);g.d(K,11,15);g.d(K,15,15)
  g.r(F,10,14,11,14)
  g.fill(S,7,13,10,11,13,7,17,5,22,6,20,9,18,8,20,12,23,13,21,14,16,13,9,14)
  g.p(V,8,13,11,11,14,7,17,6,21,6,20,8,17,7,19,11,22,13,16,12)
  g.l(U,1,12,10,15,7,17,7);g.l(Y,1,11,11,15,10,19,11)
  g.d(F,17,9);g.e(O,20,9,1);g.d(F,20,9)
 }else{
  g.r(U,4,4,27,27);g.r(P,4,8,27,16);g.r(O,4,12,27,16)
  g.e(F,19,11,4,4);g.r(Y,16,13,22,14)
  g.l(F,1,5,8,10,8);g.l(Y,1,7,9,12,9)
  g.p(V,4,18,10,10,16,17,17,16,22,11,27,16,27,19,4,19)
  g.p(S,4,18,10,10,8,16,13,14,15,19);g.p(I,8,13,10,10,12,13,10,12)
  g.p(N,14,19,21,13,22,11,24,14,26,16,27,16,27,20)
  g.r(A,4,19,27,27);g.r(C,4,19,27,20)
  for(const [x,y,z] of [[17,19,21],[16,21,20],[17,23,19],[18,25,20],[8,23,10],[5,25,8]])g.r(y%3?Y:I,x,y,z,y)
  for(const [x,y] of [[6,16],[9,18],[25,15]]){g.l(K,1,x,y,x,y+5);g.p(N,x-2,y+4,x,y,x+2,y+4)}
  g.p(S,4,24,7,23,11,25,15,26,15,27,4,27)
 }
}
