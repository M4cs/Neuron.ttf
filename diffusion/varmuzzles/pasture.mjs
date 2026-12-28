import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P,head,eyes,brow,nose,grin,ear,lock} from './ink.mjs'
export function cow(g){
 const {j,p,l,d,e,tag,pick,base,dark,lit,hi}=g
 const w=pick(18,19,20,16)
 for(const s of [-1,1]){
  const a=n=>n*s,b=s===-1?0:2,t=pick(0,5,3,-2)
  tag('horn')
  p(B,a(10),-11,a(11),-19,a(16+t),-18-t,a(18+t),-24-t,a(20+t),-22-t,a(18+t),-15,a(14),-10)
  p(Y,a(10),-13,a(12),-18,a(17+t),-18-t,a(18+t),-22-t,a(17+t),-15,a(14),-12)
  l(F,1,a(12),-18,a(17+t),-19-t,a(18+t),-22-t)
  tag('ear')
  const v=-9+pick(1,-4,5,-1)
  p(dark,a(11),-11,a(19),v-2,a(27+b),v,a(23+b),v+6,a(18),v+8,a(13),v+4)
  p(j===0?S:base,a(13),-9,a(20),v-1,a(25+b),v,a(20),v+4)
  p(P,a(14),-7,a(21),v+1,a(24),v+1,a(21),v+4,a(16),v+5)
 }
 head(g,w,17,-1)
 tag('coat')
 const spot=pick(S,B,R,K)
 p(spot,-w+1,-6,-13,-13,-8,-14,-7,-8,-5,-5,-7,3,-14,6,-w+1,1)
 if(j!==1)p(spot,5,-14,11,-12,15,-7,14,-4,9,-5,6,-8,2,-9)
 if(j===0||j===3)e(spot,w-4,6,3,4)
 if(j===1||j===3)p(F,-6,-15,1,-16,3,-11,-2,-3,1,7,-6,7,-5,-2,-7,-8)
 if(j===2){
  tag('mane');p(B,-20,-6,-13,-17,-4,-20,8,-18,17,-11,20,-1,11,-6,8,-3,2,-6,-5,-2,-7,-7,-16,-3)
  p(O,-18,-7,-12,-16,-5,-18,9,-16,15,-11,6,-5,-1,-8,-5,-4,-6,-10,-13,-6)
  l(Y,2,-12,-12,-7,-16,4,-15)
 }
 lock(g,-3,j===2?-16:-15,j===0?F:lit,j===1?-1:1)
 tag('muzzle');const q=j===1?6:7
 e(B,-4,10,w-4,q);e(P,-4,9,w-5,q-1);e(j===3?R:P,-6,10,8,4)
 l(F,1,-12,6,-9,5,-2,5)
 tag('nose');g.at('nose',-5,9)
 for(const x of [-11,0]){e(B,x,9,2.1,2);e(K,x,9,1.45,1.3);d(R,x+1,10)}
 grin(g,-5,13,j===1?1:0)
 if(j===1){tag('nose');e(Y,-5,12,3,2);e(P,-5,11,2,1);d(F,-7,12)}
 eyes(g,j===3?-10:-11,5,4.7,5.3,pick(A,G,B,C))
 brow(g,6,-9,j===0?N:dark,j===2?-1:0)
}
export function pig(g){
 const {j,p,l,d,e,tag,pick,base,dark,lit,hi}=g
 for(const s of [-1,1]){
  if(s===1&&j===0||j===2){
   tag('ear')
   p(dark,8*s,-14,14*s,-22,24*s,-18,22*s,-6,17*s,-10,13*s,-6)
   p(base,10*s,-13,14*s,-20,22*s,-17,21*s,-9,17*s,-13,14*s,-10)
   p(R,14*s,-13,16*s,-17,20*s,-16,20*s,-13,16*s,-14)
   l(F,1,12*s,-16,14*s,-19,19*s,-18)
  }else ear(g,s,13,-11,pick(18,14,16,20),pick(-22,-26,-22,-21),7,j===0?R:P)
 }
 head(g,pick(19,21,18,20),16,0)
 if(j===0){tag('coat');e(P,-2,-2,15,11);l(F,1,-7,-12,-3,-13,1,-13)}
 if(j===1||j===3)lock(g,-1,-14,lit,j===1?-1:1)
 if(j===2){tag('coat');e(B,7,-4,8,8);e(B,-13,-10,3,2);e(B,-16,-7,2)}
 if(j===1){
  tag('tooth')
  for(const s of [-1,1])p(F,-3+9*s,13,-3+14*s,10,-3+15*s,5,-3+12*s,7,-3+7*s,8)
 }
 tag('muzzle');e(B,-4,8,j===1?12:10,7);e(P,-4,7,j===1?11:9,6);e(R,-4,9,8,4);e(P,-4,8,8,4)
 l(F,1,-10,5,-7,3,-2,3);d(F,1,4)
 tag('nose');g.at('nose',-4,8)
 for(const x of [-8,-1]){e(B,x,8,2,3);e(K,x,8,1,2)}
 tag('coat');e(P,12,6,4,2);l(j===0?R:F,1,11,5,10,7);l(j===0?R:F,1,14,5,13,7)
 eyes(g,-13,6,4.6,5.4,pick(A,B,N,A))
 brow(g,7,-9,dark,j===1?1:0)
 grin(g,2,13,j===0?1:0)
}
function curls(g,sizes){
 const {j,tag,e,l,dark,base,lit,hi}=g
 tag('mane')
 for(const [x,y,w] of sizes){
  e(dark,x,y,w,w);e(base,x-.5,y-.7,w-1,w-1);e(lit,x-.5,y-1,w-2,w-2)
  if(w>=5)l(hi,1,x-w+2,y-1,x-2,y-3,x+1,y-3)
 }
}
export function ewe(g){
 const {j,p,l,d,e,tag,pick,base,dark,lit,hi}=g
 for(const s of [-1,1]){
   tag('ear')
   const y=pick(-3,2,-8,-2)
   p(K,10*s,-8,19*s,y-5,30*s,y-1,29*s,y+3,23*s,y+9,16*s,y+7,12*s,y+5)
   p(j===1?I:B,12*s,-7,19*s,y-3,28*s,y,27*s,y+3,20*s,y+7,14*s,y+3)
   p(P,16*s,-3,26*s,y+1,26*s,y+3,20*s,y+6)
 }
 g.tag('head');e(dark,0,-2,19,18)
 curls(g,[[-13,-9,7],[-18,-2,6],[-15,5,7],[-11,12,5],[13,-9,7],[16,-1,7],[16,6,6],[10,11,6],[4,14,5]])
 tag('head');e(K,-3,2,14,14);e(j===1?I:j===2?B:S,-3,1,13,13)
 if(j===1)e(F,-6,0,10,11)
 else e(j===2?O:N,-5,-1,10,11)
 tag('muzzle');e(j===2?Y:j===1?I:N,-4,9,8,6)
 nose(g,-5,8,3,2,j===1?B:K);l(K,1,-5,9,-5,11)
 grin(g,-5,12,2)
 eyes(g,-10,3,4.45,5,j===1?A:O)
 if(j===3){
  tag('horn');e(B,16,-6,10,11);e(Y,17,-7,8,9);e(B,16,-5,6,6);e(O,17,-5,4,4);e(B,16,-5,2)
  l(F,1,10,-13,14,-15,19,-15,23,-10)
 }
 curls(g,[[-13,-12,7],[-8,-16,6],[-1,-16,pick(8,6,9,7)],[8,-14,7],[12,-10,5],[-6,-10,6],[1,-10,5]])
 if(j===2){
  tag('coat');for(const [x,y] of [[5,-13],[8,-14],[8,-11],[10,-13]])e(P,x,y,2)
  e(Y,8,-13,2)
 }
}
export function goat(g){
 const {j,p,l,d,e,tag,pick,base,dark,lit,hi}=g
 const h=pick(-27,-20,-26,-24)
 for(const s of [-1,1]){
  const b=pick(3,-2,-4,6)
  tag('horn');p(S,5*s,-12,7*s,-20,(12+b)*s,h,(17+b)*s,h-1,(13+b)*s,h+4,12*s,-14)
  p(Y,7*s,-13,9*s,-20,(13+b)*s,h+1,(11+b)*s,h+6,11*s,-14)
  l(B,1,8*s,-19,12*s,-18);l(B,1,10*s,-22,13*s,-21)
  const dy=pick(-3,6,-7,1)
  tag('ear');p(dark,12*s,-9,25*s,-11+dy,22*s,-2+dy,15*s,2+dy,10*s,-1)
  p(lit,12*s,-8,23*s,-10+dy,20*s,-3+dy,15*s,dy)
  p(P,13*s,-6,21*s,-8+dy,18*s,-3+dy)
 }
 head(g,pick(15,17,17,16),16,-1)
 tag('coat');p(j===0?I:F,-7,-12,-1,-15,2,-10,-3,-3,0,10,-9,10,-3,-3)
 tag('mane');p(dark,-11,10,-3,10,4,12,-1,20,-4,18,-7,20,-10,15)
 p(j===2?N:lit,-10,11,1,12,-1,17,-4,15,-7,18)
 tag('muzzle');e(j===2?I:F,-5,8,10,6)
 l(S,1,-10,11,-7,13,-2,13,2,11)
 nose(g,-6,7,4,2,B);l(B,1,-6,8,-6,11)
 eyes(g,-10,4,4.4,5,Y)
 if(!g.row.sleeping)for(const x of [-10,4]){g.tag('eye');e(K,x,0,3,1)}
 lock(g,-1,j===1?-13:-15,lit,j===3?-1:1)
 brow(g,5,-9,dark,j===0?1:0)
}
