import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P} from '../designstudy/ink.mjs'
import {portrait as traveler} from '../scenestudy/portraits.mjs'
import {portrait as companion} from '../caststudy/portraits.mjs'
import {id} from './split.mjs'
function iris(e,b,x,y,r=2.8){
 e.oval(F,x,y,r,r+.3)
 e.e(b.eyeColor,x-.45,y+.1,r-.35,r-.15);e.e(K,x-.9,y+.55,r-1.05,r-.6)
 e.d(F,x-1,y-1);e.d(F,x,y-1);e.d(b.glint,x+1,y+1)
 e.mark('eye',x-1,y)
}
function panda(s,b,x,y){
 const g=s.brush(id.fur,x,y),e=s.brush(id.eye,x,y)
 const [deep,base,lit,hi]=b.ink,k=b.kind,round=k===0,mountain=k===2
 for(const [cx,cy,a] of [[-8,round?-8:mountain?-8:-7,round?3.4:3.9],[mountain?9:7,mountain?-7:round?-8:-9,mountain?4.3:3.7]]){
   g.oval(F,cx,cy,a,a+.5);g.e(B,cx,cy+.4,a-1,a-.6);g.e(K,cx+.2,cy+.6,a-1.6,a-1.2);g.d(P,cx-1,cy)
 }
 g.oval(deep,-1,0,12,9)
 g.e(base,-2,-1,11,8);g.e(lit,-4,-4,7,4)
 if(round)g.e(base,4,0,7.3,7.8)
 else if(mountain)g.fill(base,0,-6,6,-7,11,-3,10,-1,14,1,12,2,15,5,10,6,11,8,3,9,-5,8)
 else g.fill(base,0,-6,5,-7,10,-3,11,0,13,3,10,3,12,6,8,6,8,8,1,9,-5,8)
 g.p(deep,2,0,8,-2,11,2,7,3,10,5,5,7,2,6)
 g.l(hi,1,-10,-6,-6,-8,-3,-8,1,-6)
 // Paired tear tracks, broad milk-white cheek and eyebrow patches.
 g.p(F,-12,-1,-9,-4,-7,-2,-8,1,-9,5,-12,3)
 g.p(deep,-11,-1,-9,-2,-8,0,-10,4)
 g.e(K,-10,0,1.5,1.7);g.d(F,-11,-1)
 g.p(F,-3,-2,1,-4,5,-3,5,0,9,1,7,3,11,4,6,7,0,7,-5,6)
 g.p(mountain?N:B,-5,-1,-1,-2,3,0,4,4,1,5,-2,3,-4,2)
 g.l(F,2,-5,-4,-2,-5,1,-4);g.e(F,-7,4,5.2,2.9)
 g.e(F,-2,5,4.7,2.7);g.l(I,1,-9,6,-5,7,-1,7)
 g.l(B,1,-9,3,-8,4,-6,5,-4,4)
 g.e(K,-10,2,2.4,1.4);g.d(I,-11,1)
 g.l(F,1,2,5,9,4);g.l(F,1,1,6,8,7)
 if(round){g.e(F,5,3,3.8,3.2);g.p(F,0,5,4,1,6,3,4,6)}
 if(mountain){g.p(F,2,4,9,0,12,2,9,3,13,5,7,7,2,8);g.l(I,1,5,5,10,4)}
 iris(e,b,-2,0,mountain?2.5:2.8)
 if(!round){g.l(hi,1,-9,-6,-3,-7,2,-5);g.p(base,-3,-6,1,-10,2,-8,5,-9,3,-5)}
 if(k===1){g.l(lit,2,-1,-8,1,-11,4,-12);g.p(base,2,-8,5,-10,8,-10,5,-7)}
 if(mountain){g.l(I,2,7,-4,9,-2,10,0);g.d(I,6,-5);g.l(K,1,-6,-4,-2,-3,1,-4)}
}
function wizard(s,b,x,y){
 const g=s.brush(id.head,x,y),e=s.brush(id.eye,x,y),h=s.brush(id.hat,x,y),t=s.brush(id.beard,x,y)
 const [deep,base,lit,hi]=b.ink,w=b.kind
 g.oval(B,-1,0,9,8.6);g.e(w===1?B:O,-4,0,7.3,7)
 g.oval(O,7,1,3,3.5);g.l(B,1,7,0,9,1,7,2)
 g.e(Y,-7,-1,4.4,4.2)
 const beard=w===1?N:w===2?V:I
 t.fill(beard,-8,3,-2,4,3,1,4,-3,8,-4,10,1,8,2,11,5,7,6,8,9,3,8,1,12,-1,10,-5,w===0?16:13,-6,11,-10,13,-9,9,-12,8,-10,5)
 t.p(w===1?A:w===2?U:F,-8,4,-5,6,0,5,4,2,3,7,-1,8,-4,12,-4,9,-8,11,-7,8,-10,7)
 t.l(F,1,-8,6,-6,7,-4,7);t.l(beard,1,1,6,-2,9,-3,12)
 g.oval(O,-9,2,3.3,2.1);g.e(Y,-10,1,2.5,1.5)
 t.l(B,1,-9,5,-6,5);t.e(F,-4,3,3.1,1.4)
 iris(e,b,-4,-.4,w===1?2.1:2.5)
 if(w===0){e.l(Y,1,-7,-1,-6,-3,-2,-3,0,-1,0,2,-2,3,-6,2,-7,-1);e.l(Y,1,0,-1,5,-2)}
 e.l(F,2,-8,-4,-5,-5,-2,-4)
 if(w===0){
   h.fill(deep,-10,-6,-7,-11,0,-17,7,-18,12,-14,9,-14,7,-11,10,-7)
   h.p(base,-8,-7,-4,-12,1,-16,7,-17,5,-12,8,-6)
   h.l(lit,1,-8,-9,-4,-13,1,-16,6,-17);h.sparkle(Y,1,-12,1);h.d(F,-4,-10)
   h.l(Y,1,11,-14,12,-11);h.oval(Y,12,-10,1.3)
 }else if(w===1){
   h.fill(deep,-10,-6,-8,-12,-4,-14,4,-14,8,-11,10,-6)
   h.p(base,-8,-7,-7,-11,-3,-13,4,-13,7,-7);h.l(lit,1,-6,-12,3,-13)
   h.stroke(G,1,6,-8,11,-15,14,-16);h.p(L,7,-11,8,-16,13,-17,12,-14)
   h.l(G,1,7,-10,12,-16)
 }else{
   h.fill(deep,-9,-6,-12,-16,-5,-11,0,-18,4,-11,12,-17,9,-7)
   h.p(base,-7,-7,-10,-13,-4,-10,0,-15,4,-9,10,-14,7,-6)
   h.sparkle(F,0,-13,1);h.l(Y,1,-10,-15,-6,-11,-3,-11,0,-17)
 }
 h.stroke(B,2,-9,-8,3,-9,8,-8);h.l(Y,1,-8,-8,4,-9)
 const m=w===1?15:12
 h.fill(base,-m,-5,-8,-7,7,-8,m,-6,m-1,-4,4,-5,-5,-5,-m,-3)
 h.l(lit,1,-m,-5,-6,-7,6,-8,m-1,-6);h.oval(Y,5,-8,2.1);h.e(C,5,-8,1.2);h.d(F,4,-9)
}
export function portrait(s,b){
 const x=b.hx,y=b.hy
 const a={...b,cx:0,cy:0}
 if(['fox','toad','robot'].includes(b.actor))traveler(s,a)
 else if(['cat','rabbit'].includes(b.actor)){
  const proxy={brush(_n,dx,dy){
   const out=s.brush(id.fur,dx,dy),e=s.brush(id.eye,dx,dy)
   const mark=out.mark
   out.mark=(k,u,v)=>{mark(k,u,v);if(k==='eye')e.d(F,u,v-1)}
   return out
  }}
  companion(proxy,a)
  const [ex,ey]=s.anchors.eye,eyes=s.brush(id.eye)
  eyes.d(K,ex,ey);eyes.d(F,ex,ey-1)
 }else if(b.actor==='red panda')panda(s,b,x,y)
 else wizard(s,b,x,y)
}
