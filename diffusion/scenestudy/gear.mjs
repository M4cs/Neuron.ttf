import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P,stream} from '../designstudy/ink.mjs'
import {id} from './split.mjs'
const part=(s,b,key)=>s.brush(id[key],b.cx,b.cy)
function tire(g,b,x,y,r,front) {
 const {e,l,d,oval,mark}=g
 const ry=r-(b.height===1?.6:0)
 oval(K,x,y,r,ry)
 e(S,x,y,r-1,ry-1)
 e(K,x,y+.5,r-1.9,ry-1.9)
 l(b.glint,1,x-r+1,y-2,x-r+3,y-5,x-2,y-r+1)
 const n=r-3
 e(N,x,y,n,ry-3)
 e(b.rim,x,y,n-.6,ry-3.6)
 e(S,x,y,n-1.5,ry-4.5)
 for(let j=0;j<6;j++){
   const a=j*Math.PI/3+b.pitch*.11
   l(j<3?C:I,1,x,y,x+Math.round((n-1)*Math.cos(a)),y+Math.round((n-1)*Math.sin(a)))
 }
 e(K,x,y,2);e(O,x,y,1);d(F,x-1,y-1)
 mark(front?'frontAxle':'rearAxle',x,y)
}
export function rear(s,b) {
 if(b.fish)return
 const p=part(s,b,'paint'),a=part(s,b,'seat'),g=part(s,b,'glass'),m=part(s,b,'chrome')
 const [dark,base,light]=b.metal
 if(b.car){
  p.fill(dark,-38,1,-30,-4,-21,-6,-4,-6,9,-7,14,-11,24,-12,29,-5,34,3,25,8,-37,8)
  a.fill(S,-25,-4,-5,-5,6,-5,10,-14,16,-15,17,-5,26,-4,22,3,-23,4)
  a.fill(B,5,4,6,-16,9,-18,13,-17,12,1,9,4)
  a.l(O,2,7,-16,10,-16,11,-14,10,-1);a.oval(B,10,-18,4,2.3);a.d(P,7,-19)
  g.fill(N,-31,-4,-26,-17,-23,-17,-29,-4)
  g.p(C,-29,-7,-26,-15,-25,-15,-27,-8)
  g.l(I,1,-31,-5,-26,-17,-23,-17);g.d(F,-25,-16)
  m.stroke(S,2,-23,-3,-18,-8,-10,-9);m.l(b.rim,1,-23,-5,-17,-9,-13,-9)
  a.mark('seat',8,-7)
 }else{
  const t=part(s,b,'wheels')
  tire(t,b,-25,12,10,true);tire(t,b,22,12,10,false)
  m.stroke(S,3,-25,12,-17,-8);m.l(I,1,-26,10,-18,-9)
  m.stroke(S,4,22,12,-4,11,-13,-3,12,-1,22,12)
  m.l(C,1,22,12,8,4,3,10)
  p.stroke(base,3,-36,9,-31,3,-24,1,-18,3,-15,7)
  p.l(b.rim,1,-35,7,-31,2,-25,0,-18,2)
  p.fill(base,10,-1,22,-4,32,-2,30,2,19,3,12,1)
  p.l(b.rim,1,11,-2,22,-5,32,-3)
  a.fill(S,-8,0,4,-2,9,-5,19,-4,19,-1,10,2,-6,3)
  a.l(B,2,-6,-1,4,-3,9,-5,17,-4);a.l(O,1,6,-4,10,-5,17,-5);a.mark('seat',2,1)
  m.stroke(S,3,-2,12,9,15,28,12);m.l(I,1,6,15,28,12)
  m.oval(S,-6,6,6,5);m.e(N,-6,6,4);m.e(C,-6,6,2);m.e(K,-6,6,1)
  m.stroke(S,2,-15,10,-9,10);m.l(I,1,-15,9,-9,9)
  for(let j=0;j<4;j++)m.l(j===0?F:I,1,-13,2+j*2,-8,3+j*2)
  const lamp=part(s,b,'lamp')
  lamp.oval(S,-22,-5,4,3.5);lamp.e(Y,-24,-5,2.5,3);lamp.e(F,-25,-6,1.6,2)
  lamp.r(R,29,-2,32,-1);lamp.d(F,30,-2)
 }
}
export function controls(s,b){
 const g=part(s,b,'controls'),m=part(s,b,'chrome'),p=part(s,b,'paint')
 const [u,v]=b.hands[0],[w,z]=b.hands[1]
 if (b.car) {
   const [x,y]=b.hub
   g.stroke(S,2,x,y,x-5,-3)
   g.stroke(S,1,x-5,y,x-4,y-4,x-1,y-5,x+3,y-5,x+5,y-2,x+5,y+2,x+3,y+5,x-3,y+5,x-5,y+2,x-5,y)
   g.l(I,1,x-5,y-1,x-4,y-4,x-1,y-5,x+3,y-5)
   g.l(K,2,u,v,x,y,w,z);g.l(K,2,x,y,x,y+4)
   g.oval(O,x,y,1.4);g.d(F,x-1,y);g.mark('wheelHub',x,y)
 }else if(b.bike){
   const [dark,base,light]=b.metal
   p.fill(base,-18,-4,-13,-8,-8,-8,-2,-5,-3,-1,-10,1,-16,0)
   p.p(light,-16,-5,-13,-7,-8,-7,-4,-5,-10,-4)
   p.l(b.rim,1,-14,-8,-9,-8,-6,-7);p.l(dark,2,-16,-2,-11,-2,-5,-4)
   p.l(I,1,-12,-4,-10,-5,-8,-4)
   g.stroke(S,2,-18,-5,-18,-10,u,v);g.stroke(N,2,u,v,w,z)
   g.l(I,1,u,v-1,w,z-1);g.oval(O,-18+b.reach,-10+b.height+b.bounce,1.4)
   g.l(S,2,u,v,u-3,v-4);g.oval(N,u-3,v-5,2.3,1.5);g.d(I,u-4,v-6)
   g.mark('handlebar',-18+b.reach,-10+b.height+b.bounce)
   m.stroke(S,2,-7,12,1,12);m.l(I,1,-7,11,0,11)
 }else{
   const [x,y]=b.rod,[tx,ty]=b.float,rod=part(s,b,'rod'),line=part(s,b,'line')
   rod.stroke(B,2,w+4,z+2,u,v,u-8,v-6)
   rod.l(K,2,u-2,v-1,x+8,y,x,y)
   rod.l(b.rim,1,u-1,v-2,x+8,y-1,x,y-1)
   rod.l(O,1,w+4,z+1,u,v-1)
   rod.oval(N,w-4,z+1,2.7);rod.e(I,w-4,z+1,1.7);rod.d(S,w-4,z+1)
   // A braided handle wide enough for both hands to wrap around.
   for(const [i,j] of b.hands)rod.e(B,i,j,2,2)
   line.l(b.light==='daylight'?N:F,1,x,y,tx,ty)
   line.r(b.rim,tx-5,ty+1,tx+5,ty+1);line.r(I,tx-7,ty+3,tx-4,ty+3)
   line.oval(R,tx,ty-1,1.5,2.2);line.d(F,tx,ty-2)
   line.d(I,x,y);line.mark('rodTip',x,y);line.mark('float',tx,ty)
 }
}
export function bodywork(s,b){
 const g=part(s,b,'door'),t=part(s,b,'wheels'),c=part(s,b,'chrome'),l=part(s,b,'lamp')
 const [dark,base,light,hi]=b.metal
 const front=b.height===-1?-45:-43
 g.fill(dark,front,9,front-1,3,front+3,-1,-31,-4,-14,-4,-5,-3,10,-4,17,-8,29,-7,34,-4,33,7,27,10,-40,11)
 g.p(base,front,6,front+1,2,front+5,0,-30,-3,-15,-3,-6,-2,12,-3,18,-7,28,-6,32,-4,32,4,27,7,-39,8)
 g.p(light,front+4,1,-31,-3,-13,-3,10,-3,19,-7,28,-6,32,-4,17,-4,11,-1,-27,-1)
 g.p(dark,-37,6,-23,5,-14,6,1,5,32,1,32,6,29,8,-38,9)
 g.l(b.rim,1,front+4,0,-32,-4,-18,-4,-12,-3,10,-4,18,-8,29,-7)
 g.l(K,1,-15,-3,-14,4,-10,7,6,7,9,4,12,-4);g.l(light,1,-11,6,5,6,8,4)
 g.l(hi,1,-11,0,-1,0);g.mark('door',0,4)
 c.r(K,2,0,8,1);c.r(I,2,0,6,0);c.d(F,2,0)
 c.l(K,2,-31,-4,-32,-7);c.oval(base,-33,-6,2.4,1.6);c.d(F,-34,-7)
 c.stroke(S,2,front,8,30,8);c.l(I,1,front,7,-36,7);c.l(C,1,-18,9,10,9)
 c.r(K,front,4,front+5,6);c.r(N,front,5,front+3,5)
 c.r(S,front-1,7,front+6,8);c.r(I,front-1,7,front+5,7)
 l.oval(Y,front+4,1,2.4,1.4);l.r(F,front+3,0,front+5,1)
 l.r(B,29,-5,33,-1);l.r(R,30,-5,33,-4);l.d(P,31,-5)
 if (b.light==='moonlight') l.p(I,front+1,1,front-5,0,front-6,3)
 tire(t,b,-28,10,7.45,true);tire(t,b,21,10,7.45,false)
}
