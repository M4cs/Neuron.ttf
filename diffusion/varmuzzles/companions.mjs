import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P,head,eyes,brow,nose,grin,ear,lock,whisker} from './ink.mjs'
export function tiger(g){
 const {j,e,p,l,d,tag,pick,dark,base,lit,hi}=g
 const w=pick(20,19,21,18),c=j===1?N:K
 for(const s of [-1,1]){
  tag('ear')
  const u=15*s,t=pick(-14,-15,-12,-17)
  e(K,u,t,7,7);e(base,u,t,6,6);e(K,u,t+1,5,5)
  e(j===1?I:P,u,t+2,3.5,3.5);l(F,1,u-3,t-5,u,t-6,u+2,t-6)
  const v=w+pick(2,5,4,1)
  tag('coat');p(dark,14*s,-6,v*s,-3,(v-3)*s,0,(v+2)*s,4,(v-4)*s,5,v*s,11,11*s,15,9*s,2)
  p(j===2?Y:F,13*s,-3,(v-2)*s,0,18*s,2,v*s,4,(v-7)*s,6,(v-3)*s,10,11*s,13)
 }
 head(g,w,16,-1)
 tag('coat')
 for(const s of [-1,1]){
  p(c,s*11,-12,s*17,-9,s*18,-5,s*9,-11)
  p(c,s*15,-4,s*21,-4,s*19,-1,s*13,0)
  const z=pick(3,3,2,3)
  for(let k=0;k<z;k++){
    const y=3+4*k
    p(c,(w+1-k)*s,y,(w-k)*s,y+2,(w-8-k)*s,y+1)
  }
 }
 p(c,-6,-16,-2,-17,-3,-6,-5,-10)
 p(c,-12,-13,-9,-15,-6,-9,-6,-6)
 p(c,3,-16,7,-14,0,-6)
 if(j===3){lock(g,-2,-15,Y);lock(g,6,-14,F,-1)}
 if(j===2)p(Y,-9,-5,-3,-8,3,-6,0,1,-8,4)
 tag('muzzle')
 e(F,-4,11,11,6);e(F,-10,9,7,5);e(F,3,9,8,6)
 for(const [u,y] of [[-13,7],[-11,9],[-14,10],[2,8],[5,7],[5,11]])d(dark,u,y)
 grin(g,-4,12,j===2?1:2)
 l(K,1,-4,8,-4,11)
 nose(g,-4,7,4,3,K);p(P,-7,5,-2,5,-4,7);d(F,-6,5)
 whisker(g,10,9,1);whisker(g,-12,9,-1)
 eyes(g,-11,5,j===2?4.8:4.6,j===2?4.2:5.2,pick(L,A,Y,A))
 brow(g,5,-8,K,j===2?2:1);brow(g,-11,-8,K,j===2?-1:0)
}
function dogEar(g,s){
 const {tag,j,e,p,l,dark,base,lit,hi}=g
 if(j===2){ear(g,s,13,-12,s===1?20:14,-26,8,P);return}
 tag('ear')
 const drop=j===0?10:j===1?6:-4,w=j===0?24:22
 p(j===3?N:K,6*s,-13,14*s,-17,(w-2)*s,-11,(w+1)*s,drop-4,(w-2)*s,drop+3,(w-8)*s,drop+4,(w-11)*s,drop-1)
 p(j===3?I:dark,9*s,-13,14*s,-15,(w-4)*s,-11,(w-1)*s,drop-4,(w-3)*s,drop+2,(w-7)*s,drop+2,(w-9)*s,drop-3)
 l(j===0?B:base,3,14*s,-12,(w-6)*s,-9,(w-4)*s,drop-3)
 l(j===3?F:lit,1,14*s,-13,(w-6)*s,-10,(w-4)*s,-5)
 if(j===1){p(O,16*s,-6,26*s,-1,21*s,-1,24*s,4,17*s,4);l(Y,1,19*s,-4,24*s,-2)}
}
export function dog(g){
 const {j,e,p,l,d,tag,pick,dark,base,lit,hi}=g
 dogEar(g,-1);dogEar(g,1)
 const w=pick(17,19,18,16)
 head(g,w,17,-1)
 tag('coat')
 if(j===0||j===2)p(j===0?F:Y,-7,-12,-5,-15,-2,-11,0,-6,-2,2,2,7,-11,9,-7,1,-4,-4)
 if(j===0||j===3)e(dark,6,-2,8,9)
 if(j===3){
  e(I,6,-1,6,7)
  for(const [x,y,r] of [[12,8,6],[-12,9,6],[5,14,5],[-7,14,5]]){e(I,x,y,r);e(F,x-.5,y-.5,r-1)}
  lock(g,-1,-15,F)
 }
 if(j===1)lock(g,1,-15,Y,-1)
 if(j===2){
  p(O,-17,3,-12,1,-5,6,0,4,9,2,16,2,11,12,2,15,-12,11)
  p(S,-7,-9,-4,-16,7,-13,6,-8,2,-3,-5,3)
 }
 tag('muzzle')
 e(j===2?O:j===1?Y:F,-4,10,12,7);e(j===3?F:Y,-7,10,9,6)
 e(F,-11,8,7,5);e(F,-2,9,7,5)
 tag('mouth')
 if(g.row.sleeping)grin(g,-6,11,2)
 else{
 const t=j===2?1:0
 p(K,-11,11,-6,12+t,1,11,4,9,2,15,-2,17,-6,16)
 e(R,-3,15,4,3);e(P,-3,15,3,3);l(R,1,-3,14,-3,16)
 }
 l(S,1,-7,8,-7,11,-10,12)
 nose(g,-8,6,5,3)
 eyes(g,-12,5,j===2?4.2:4.6,j===2?4.6:5.4,pick(B,B,C,A))
 brow(g,6,-9,j===0?O:j===2?Y:dark,j===0?-1:1)
 if(j!==3)brow(g,-11,-8,j===2?O:dark,0)
}
export function mouse(g){
 const {j,e,p,l,d,tag,pick,dark,base,lit,hi}=g
 tag('ear')
 for(const s of [-1,1]){
  const u=s*pick(15,16,13,15),v=pick(-11,-9,-13,-12)+(s===-1?1:-1),a=pick(12,11,11,10)+(s===-1?-1:1)
  e(dark,u,v,a,a+.5);e(base,u,v,a-1,a-1)
  e(j===2?I:B,u,v+1,a-3,a-3);e(P,u,v+1,a-4,a-4)
  e(R,u-s*3,v+4,a-6,a-6);l(F,1,u-4,v-a+2,u-1,v-a+1,u+2,v-a+1)
 }
 head(g,pick(16,17,15,16),15,-1)
 if(j===1||j===3)lock(g,1,-13,lit,j===1?-1:1)
 if(j===3){
  tag('mane');p(B,7,-16,14,-23,17,-15,15,-13,20,-11,17,-5,8,-11)
  p(P,10,-16,14,-21,15,-14,18,-10,16,-7);e(Y,11,-13,3);e(F,10,-14,1)
 }
 tag('muzzle');e(j===1?Y:F,-2,10,12,6);e(F,-10,8,8,5)
 e(P,10,6,3,2)
 tag('mouth');p(K,-10,11,-6,12,0,10,-3,14,-8,14)
 tag('tooth');p(I,-8,12,-4,12,-4,15,-8,15);l(F,1,-8,12,-8,15);l(N,1,-6,12,-6,15)
 tag('nose');g.at('nose',-12,7)
 e(B,-12,7,4,3);e(P,-12,6,3,2);l(F,1,-14,5,-13,5)
 whisker(g,-16,8,-1);whisker(g,5,9,1)
 eyes(g,-10,3,j===1?4.8:5.3,5.7,pick(A,G,R,B))
 brow(g,4,-9,dark,j===2?1:-1)
}
export function monkey(g){
 const {j,e,p,l,d,tag,pick,dark,base,lit,hi}=g
 tag('ear')
 for(const s of [-1,1]){
  const x=pick(18,17,19,16)*s,y=pick(1,-3,-2,2)
  e(dark,x,y,7,8);e(lit,x,y,6,7);e(B,x,y,4,5);e(j===3?R:P,x,y,3,4)
  l(B,1,x-2*s,y+2,x+2*s,y,x,y-1)
 }
 head(g,pick(18,17,19,19),17,-1)
 if(j===0||j===2){
  tag('coat');p(j===0?S:K,-16,-10,-9,-15,6,-16,16,-11,13,-5,-2,0)
 }
 const inner=pick(Y,F,I,P)
 tag('muzzle')
 e(inner,-10,0,8,10);e(inner,4,0,9,10);e(inner,-3,9,13,8)
 e(j===3?P:F,-4,10,11,6)
 tag('nose');g.at('nose',-4,6)
 e(B,-5,6,1,1.5);e(B,-2,6,1,1.5)
 tag('mouth')
 if(g.row.sleeping)grin(g,-4,12,0)
 else if(j===1){e(K,-4,11,4,4);e(P,-4,13,2,1)}
 else{
  p(K,-13,9,-5,11,3,10,6,7,4,12,0,14,-6,14,-11,12)
  e(P,-4,13,4,1);l(j===3?F:I,1,-10,11,-4,12,2,11)
 }
 eyes(g,-10,4,4.5,j===2?4.7:5.25,pick(A,B,O,N))
 brow(g,5,-8,dark,j===3?1:-1)
 if(j!==1)brow(g,-10,-8,dark,1)
 if(j===0||j===3){
  lock(g,-1,j===0?-14:-16,j===0?B:O,j===0?-1:1)
 }else if(j===2){tag('mane');l(F,2,-14,-8,-11,-11,-5,-9,-3,-7,0,-9,9,-11,12,-8)}
}
