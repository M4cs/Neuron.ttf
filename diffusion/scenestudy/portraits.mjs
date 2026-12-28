import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P} from '../designstudy/ink.mjs'
import {id} from './split.mjs'
function pupil(e,b,x,y,scale=3.9) {
 e.oval(F,x,y,scale,scale+.4)
 e.e(b.eyeColor,x-1,y+.15,scale-.7,scale-.15)
 e.e(K,x-1,y+.55,scale-1.65,scale-.85)
 e.r(F,x-2,y-2,x-1,y-1);e.d(b.glint,x,y+1)
 e.mark('eye',x-1,y)
}
function fox(h,e,b) {
 const [dark,base,lit,hi]=b.ink,k=b.kind
 const fox=b.kind===0,desert=k===1,brush=k===2,cold=k===3
 const a=desert?16:fox?14:brush?12:10
 h.fill(dark,-10,-2,-12,-a+1,-7,-a+3,-1,-6)
 h.p(P,-10,-6,-10,-a+4,-6,-7);h.l(b.rim,1,-12,-a+2,-9,-a+3)
 h.fill(base,-3,-6,desert?7:5,-a,10,-a+1,8,-4,12,2,8,2,10,6,3,9,-7,8,-14,5,-15,2,-10,0,-8,-5)
 h.p(dark,2,-6,8,-a+2,6,-5,10,0,6,1,7,5,0,5)
 h.p(P,2,-6,7,-a+3,6,-6,4,-4)
 h.l(b.rim,1,0,-7,6,-a,9,-a+1)
 h.p(lit,-10,0,-8,-5,-3,-6,1,-4,-4,-3)
 if(brush){
   h.fill(base,2,-2,13,-5,10,-1,15,3,8,4,12,7,1,9,-2,4)
   h.l(lit,1,6,-2,11,-3,8,0)
 }else if(desert){
   h.fill(base,0,-5,3,-14,8,-16,10,-10,8,-2,5,0)
   h.p(P,2,-5,4,-13,7,-14,8,-10,7,-5,5,-3)
   h.l(b.rim,1,2,-11,4,-14,8,-16)
 }else if(cold){
   h.p(I,-8,-4,1,-6,7,-5,5,-2,10,1,1,1,-2,6,-10,5)
   h.l(F,2,-7,-5,-1,-6,4,-5)
 }
 h.p(cold?I:F,-14,2,-8,1,-5,3,1,1,6,1,3,4,8,4,1,8,-6,7,-12,5)
 h.p(hi,-13,4,-7,5,-1,4,-4,6,-9,6)
 h.l(K,1,-14,3,-12,5,-7,5,-4,4)
 h.e(K,-14,2,2.7,1.9);h.d(I,-15,1)
 h.l(dark,1,0,5,4,4);h.d(lit,2,2)
 pupil(e,b,-5,-1,3.1)
 e.l(K,1,-9,-4,-6,-5,-1,-4);e.l(b.rim,1,-7,-5,-5,-5)
 if(fox||brush){e.d(B,-9,3);e.d(B,-6,3)}
 if(desert)e.l(K,1,-1,4,6,5)
}
function toad(h,e,b) {
 const [dark,base,lit,hi]=b.ink,k=b.kind
 const broad=k===1,tall=k===2,crested=k===3
 h.oval(dark,-7,-6,5.4,5.8);h.e(I,-9,-7,3.3,4);h.e(K,-10,-7,2.2,3);h.d(F,-11,-8)
 h.oval(base,-1,1,broad?13:11,8.9)
 h.e(dark,4,2,5,6);h.e(base,-2,-1,10,7)
 h.e(hi,-2,5,broad?11.3:9.8,4.3);h.e(F,-4,5,7.5,3.5)
 h.p(lit,-12,0,-8,-4,-1,-4,5,0,-7,2)
 h.l(K,1,-12,2,-9,4,-5,4,0,3,5,1);h.e(dark,6,1,1.2)
 h.d(dark,-10,0);h.d(K,-7,-1);h.l(b.rim,1,-11,-1,-8,-3)
 const x=tall?0:-1,y=tall?-7:-5
 h.oval(dark,x,y,6.2,6.4);h.e(base,x-1,y,5.8,6.1);h.e(lit,x-1,y-2,5.3,3.5)
 h.l(b.rim,1,x-6,y-3,x-3,y-6,x,y-6,x+3,y-5)
 if(crested)h.fill(dark,-6,-8,-8,-14,-3,-12,0,-15,2,-11,7,-13,5,-6)
 if(broad){h.e(dark,9,2,2.7);h.e(hi,9,1,1.6);h.r(lit,6,-4,9,-3)}
 if(tall){
   h.l(I,1,2,5,8,1,7,-2);h.d(F,5,3)
   h.e(dark,8,-4,2);h.e(hi,8,-4,1)
   h.l(b.glint,1,6,6,9,4,10,2)
 }
 if(k===0||broad)for(const [i,j] of [[6,-2],[8,-1],[6,4],[3,4]])h.d(hi,i,j)
 pupil(e,b,x-1,y,4.3)
 if(broad)e.l(dark,2,x-6,y-4,x-2,y-3,x+3,y-4)
}
function robot(h,e,b) {
 const [dark,base,lit,hi]=b.ink,k=b.kind
 const lens=k===1,arc=k===2,beacon=k===3
 h.stroke(S,1,4,-5,7,-12,11,-12);h.oval(b.eyeColor,11,-12,1.6);h.d(F,10,-13)
 if (lens) {
   h.oval(dark,0,0,11.5,10);h.e(lit,-1,-1,10.3,8)
   h.r(base,-9,-6,8,-2);h.r(S,-10,1,8,4)
   h.oval(S,7,1,4.3,5.5);h.e(base,7,0,3.1,4.7);h.e(I,7,-1,2.3)
   h.l(hi,2,-6,-7,-2,-8,4,-7)
 }else if(arc){
   h.fill(dark,-10,-9,4,-9,10,-4,10,5,5,9,-8,9,-13,5,-13,-3)
   h.p(base,-10,-8,2,-8,7,-4,8,4,2,7,-9,6,-11,-5)
   h.r(lit,-9,-7,3,-5);h.r(hi,-7,-7,3,-7)
   h.r(S,0,1,6,5);h.r(Y,2,3,5,3);h.l(K,2,6,-5,9,-8,14,-8)
   h.l(lit,1,7,-6,12,-8)
 }else{
   h.fill(dark,-10,-5,-7,-9,5,-9,10,-4,10,5,5,8,-7,8,-11,5)
   h.p(base,-9,-5,-6,-8,4,-8,8,-4,8,2,3,7,-8,6)
   h.r(lit,-8,-6,5,-4);h.r(hi,-6,-8,5,-7);h.l(b.rim,1,-8,-7,-7,-8,1,-8)
   h.oval(S,7,2,4,5);h.e(lit,7,1,2.8,3.6);h.e(base,7,2,2.1);h.d(F,6,0)
   if(beacon){h.oval(S,-3,-10,4,3);h.e(Y,-3,-11,2.5,3);h.d(F,-4,-12)}
 }
 h.r(K,-7,5,0,6);h.l(b.rim,1,-6,5,-3,5);h.d(b.glint,0,5)
 if(lens||beacon) {
  e.oval(S,-6,0,7.1,6.7);e.e(lit,-6,-1,6,6);e.e(K,-7,0,5,5)
  e.e(b.eyeColor,-8,0,3.6,4);e.r(F,-10,-2,-8,0);e.d(I,-7,2);e.mark('eye',-8,0)
 }else{
  e.fill(K,-11,-3,1,-3,3,-1,2,3,-10,3,-12,1)
  e.r(N,-10,-2,0,2);e.r(K,-8,-1,0,2)
  for(const x of [-9,-3]){e.r(b.eyeColor,x,-1,x+2,1);e.r(F,x,-1,x+1,0)}
  e.l(I,1,-11,-3,-5,-3);e.d(C,1,1);e.mark('eye',-8,0)
 }
}
export function portrait(s,b){
 const x=b.cx+b.hx,y=b.cy+b.hy
 const h=s.brush(b.actor==='fox'?id.fur:b.actor==='robot'?id.metal:id.head,x,y),e=s.brush(id.eye,x,y)
 const p={fox,toad,robot}[b.actor]
 p(h,e,b)
}
