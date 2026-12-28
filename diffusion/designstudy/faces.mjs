// Independent profile silhouettes for each of the five robot families.
import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P} from './ink.mjs'
function robot(g,b){
 const {r,e,p,d,l,oval,fill,mark}=g
 const [shadow,base,lit,bright]=b.ink
 const y=b.book?2:b.fish?1:0
 const glow=b.eye
 if(b.design==='riveter'){
   // Offset boiler, riveted brow and piston ear.
   l(K,3,6,-3,6,-9,8,-9);l(O,1,6,-5,6,-9,7,-9)
   oval(R,8,-9,1.7);d(Y,8,-10)
   fill(shadow,-9,-4,-6,-7,5,-7,10,-3,10,4,6,7,-6,7,-10,3)
   p(base,-8,-4,-5,-6,5,-6,8,-2,5,5,-6,5,-9,3)
   p(lit,-8,-4,-5,-6,3,-6,5,-4,-4,-4,-7,-2)
   l(bright,1,-6,-5,-1,-5);r(K,-10,-2,3,4);r(S,-9,-1,1,2)
   r(glow,-8,y-1,-7,y+1);r(glow,-3,y-1,-2,y+1)
   d(F,-8,y-1);d(F,-3,y-1)
   oval(shadow,7,1,3,4);e(lit,7,0,2.3,3);e(base,8,1,1.9,2.5);d(bright,6,-1)
   r(K,1,6,4,6);r(lit,-7,5,-4,5);mark('eye',-8,y)
 }else if(b.design==='lantern'){
   // Bell housing with one heavy optical assembly.
   r(K,-2,-10,3,-6);r(lit,-1,-9,2,-7)
   oval(shadow,0,0,9,8)
   e(base,-1,-1,8.6,6.9);e(lit,-2,-3,6,4.1)
   r(shadow,-9,-2,9,0);r(bright,-5,-6,-1,-6)
   oval(shadow,-5,y,6.5,6)
   e(lit,-6,y,5.7);e(K,-6,y,4.8);e(S,-5,y+1,3.7)
   e(glow,-7,y+.5,2.8);r(F,-9,y-1,-8,y)
   r(K,5,1,9,2);r(shadow,4,4,7,5);r(bright,5,-4,7,-4)
   mark('eye',-7,y)
 }else if(b.design==='spindle'){
   // A long lens beak, angled cheek hinge and split radio fins.
   fill(shadow,2,-3,9,-10,9,-5,7,1)
   l(lit,1,5,-5,8,-8)
   fill(base,-7,-4,-3,-7,5,-7,9,-2,8,5,2,6,-6,3,-12,5,-11,1)
   p(lit,-6,-4,-2,-6,4,-6,0,-4,-8,1,-10,2)
   p(K,-10,1,-5,-3,4,-3,1,2,-8,4)
   p(glow,-7,y,-4,y-2,1,y-2,-1,y,-7,y+1)
   r(F,-6,y,-4,y);r(bright,-2,-6,1,-6)
   p(shadow,-4,4,4,1,8,2,6,5,2,6)
   oval(S,6,-1,2.4);e(lit,6,-1,1.5);d(F,5,-2)
   r(K,-11,5,-7,5);mark('eye',-5,y)
 }else if(b.design==='courier'){
   // Square monitor with an offset antenna and lower keyboard.
   l(K,2,2,-7,5,-11);d(glow,5,-11)
   fill(shadow,-9,-6,-6,-8,6,-8,9,-5,9,6,6,8,-6,8,-9,5)
   r(base,-8,-6,6,6);r(lit,-8,-6,6,-5)
   r(bright,-6,-7,3,-7);r(K,-10,-4,3,4);r(S,-9,-3,2,3)
   p(K,-8,-2,1,-2,1,1,-2,2,-8,2)
   r(glow,-8,y-1,-7,y+1);r(glow,-4,y-1,-3,y+1)
   r(K,-12,-4,-9,3);r(lit,-12,-3,-10,1)
   r(shadow,3,-10,8,-7);r(bright,3,-10,7,-10)
   l(bright,1,-6,-7,6,-7,8,-5)
   r(K,5,-2,8,4);d(R,6,-1);r(bright,6,1,7,2)
   for(const x of [-6,-3,0])r(K,x,5,x,6)
   mark('eye',-7,y)
 }else{
   // Held-out astrolabe: crescent cowl, suspension axis and brass crown.
   l(S,3,-10,-1,-8,-7,-3,-10,5,-10,11,-5,12,1,8,6)
   l(Y,1,-10,-1,-8,-7,-3,-10,5,-10,11,-5,12,1,8,6)
   g.sparkle(F,4,-10)
   fill(shadow,-8,-2,-2,-8,4,-7,8,-1,7,4,2,9,-5,5)
   p(lit,-8,-2,-2,-8,2,-7,-3,3,-5,4)
   p(base,-5,3,4,-6,7,-1,1,6)
   oval(K,-3,y,4.2,4.3);e(glow,-4,y,2.5);d(F,-5,y-1)
   l(Y,2,1,-6,4,0,1,6);d(bright,7,0)
   mark('eye',-4,y)
 }
}
function fox(g,b){
 const {r,l,d,p,e,fill,mark}=g
 const [deep,body,light,high]=b.ink
 const earHeight=[-12,-14,-11,-9,-9][b.kind],tip=[6,8,9,5,5][b.kind]
 const tipY=Math.max(earHeight,-g.dy+1),extra=b.design==='fennec'
 const nose=b.design==='arctic'?-10:b.design==='silver'?-13:-12
 const chin=b.book?5:b.fish?3:b.fly?1:2
 // The far ear is always partially behind the brow.
 if(b.design==='arctic'){
   g.oval(deep,-4,-5,3.7,3.4);e(P,-4,-6,1.7,1.6)
 }else{
   fill(deep,-7,-3,-7,tipY+2,-3,tipY+4,1,-3)
   p(inside(b),-6,-6,-6,tipY+4,-3,-6)
 }
 fill(deep,nose,chin-1,-7,-2,-5,-6,1,-7,6,-5,9,0,10,3,7,3,9,6,3,6,1,9,-5,7,nose,chin+1)
 p(body,nose,chin-1,-7,-2,-4,-6,4,-6,8,-1,6,1,8,4,1,5,-5,4)
 p(light,-10,chin-1,-5,-5,1,-6,1,-4,-3,-2,-4,1)
 if(b.design==='fennec'){
   fill(body,-1,-4,1,tipY+3,8,tipY,8,-3,5,1)
   p(P,1,-5,2,tipY+4,6,tipY+2,6,-4,4,-1)
   l(F,1,1,-5,4,tipY+3,6,tipY+2)
 }else if(b.design==='arctic'){
   g.oval(body,4,-5,4.2,4.3);e(P,4,-5,2.1,2.8);l(I,1,1,-7,4,-8,6,-7)
 }else{
   fill(body,0,-4,tip,tipY,tip+1,-3,4,0)
   p(P,2,-4,tip-1,tipY+3,tip-1,-3,4,-2)
   l(high,1,0,-4,tip,tipY)
   l(K,1,tip-1,tipY+1,tip,tipY,tip,tipY+2)
 }
 // Individual cheek tufts and distinct face masks.
 p(b.design==='silver'?I:F,nose+1,chin,-5,chin-1,-2,chin,3,1,7,2,4,3,6,5,0,6,-4,5,nose+2,chin+1)
 p(b.design==='arctic'?I:Y,nose+3,chin+1,-5,chin+1,-1,4,4,5,1,7,-4,6)
 if(b.design==='bristle'){
  p(deep,2,-1,7,-3,5,0,8,0,4,2)
  p(F,3,3,10,2,7,5,9,6,1,6)
  l(body,1,2,2,5,2)
 }else if(b.design==='silver'){
  p(K,-8,0,-4,-3,2,-3,-1,1,-6,2)
  p(I,0,-3,3,-1,4,0,-1,0)
  l(F,1,-6,-2,-1,-5,1,-3);r(K,5,0,8,1)
 }else if(b.design==='arctic'){
  p(F,1,1,7,-2,10,1,7,3,9,4,4,7,0,5)
  d(I,6,0)
 }else if(extra){l(high,2,-5,-4,-2,-5,0,-5)}
 const ey=b.book?0:-1
 p(K,-7,ey-1,-3,ey-1,-1,ey-2,-3,ey+1,-6,ey+1)
 d(b.eye,-5,ey);d(b.eye,-5,ey+1);d(F,-6,ey)
 l(K,1,nose+3,chin+1,-6,chin+2,-4,chin+1)
 r(K,nose-1,chin-1,nose+1,chin);d(S,nose,chin-1)
 mark('eye',-5,ey)
}
function inside(b){return b.design==='silver'?U:b.ink[1]}
function toad(g,b){
 const {r,l,d,p,e,fill,oval,mark}=g
 const [deep,body,light,high]=b.ink
 const width=[12,10,13,10,12][b.kind],z=b.book?1:0
 const eyeY=[-4,-5,-3,-4,-5][b.kind]+z
 const eyeX=[-3,-2,-1,-4,-3][b.kind]
 if(b.design==='horned'){
  fill(deep,-4,-3,-1,-10,3,-9,6,-3,10,-10,10,-2)
  l(light,1,7,-5,9,-8)
 }else{
  oval(deep,-7,eyeY,3.1,3.4)
  e(b.eye,-8,eyeY,1.8,2);r(K,-9,eyeY-1,-8,eyeY)
 }
 fill(deep,-width,1+z,-width+3,-3+z,0,-6,6,-4,9,0,10,5,5,8,-3,7,-width+1,4+z)
 p(body,-width,1+z,-width+3,-3+z,1,-6,6,-4,7,0,5,3,-8,4)
 p(light,-width+1,z,-width+4,-2+z,-2,-4+z,4,-3,0,1,-6,2)
 // Pouch, glottal fold and chin.
 p(high,-width+1,3+z,-5,3+z,6,1,5,6,0,8,-6,6+z)
 p(b.design==='tree'?I:F,-width+2,3+z,-3,4+z,3,3+z,-2,6+z,-6,5+z)
 l(K,1,-width,2+z,-8,2+z,-4,3+z,2,2+z,4,1+z)
 if(b.design==='bull'){
  fill(body,-8,-5,-2,-8,5,-7,7,-3,4,-1)
  p(light,-6,-5,-1,-7,3,-6,1,-4)
  r(K,4,0,8,1)
  p(light,-width,2+z,-9,3+z,-4,4+z,3,3+z,-3,7+z,-10,6+z)
  l(K,1,-width,3+z,-8,4+z,-1,4+z)
  r(high,-9,5+z,-5,5+z)
  r(deep,3,2,7,4);d(high,5,3)
 }else if(b.design==='tree'){
  p(deep,-8,-3,3,-4,9,-1,5,1,-3,-1)
  l(F,1,1,1,4,0,7,1)
  p(deep,1,2,6,1,9,4,5,7,-1,7)
  l(light,2,1,4,5,3,8,4);d(I,5,3)
 }else if(b.design==='pebble'){
  e(light,5,-2,2.6,2.3);e(deep,7,3,1.8)
  e(high,-4,6,5.8,3.7);e(F,-5,5,4.5,2.1)
  l(K,1,-width,1+z,-7,3+z,-1,3+z,3,1+z)
  d(light,7,3);d(deep,5,-2);d(deep,-3,8)
 }else if(b.design==='reed'){
  l(deep,2,3,-3,7,-2,8,0);d(high,6,-3)
 }else{
  p(high,0,-5,3,-6,6,-4,7,-1,3,-3)
 }
 const er=b.design==='tree'?4.0:b.design==='bull'?2.95:3.6
 oval(body,eyeX,eyeY,er+1.2)
 e(K,eyeX-.5,eyeY,er)
 e(b.design==='tree'?O:b.eye,eyeX-.7,eyeY,er-.9)
 if(b.design==='reed'||b.design==='bull')r(K,eyeX-3,eyeY,eyeX,eyeY+1)
 else r(K,eyeX-2,eyeY-2,eyeX-1,eyeY+1)
 d(F,eyeX-2,eyeY-1)
 if(b.design==='bull')l(deep,2,eyeX-4,eyeY-2,eyeX+1,eyeY-3)
 d(K,-width+2,z);d(K,-width+4,z-1)
 d(high,-width+1,z+1);d(deep,5,3);d(light,8,1)
 mark('eye',eyeX-2,eyeY)
}
export function face(surface,b){
 const g=surface.brush(1,b.cx+b.hx,b.cy+b.hy)
 if(b.actor==='robot')robot(g,b)
 else if(b.actor==='fox')fox(g,b)
 else toad(g,b)
}
