import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P,ice,wine,jam,sun,ripe,toast} from './ink.mjs'
export function carrot(g){
 const {j,tag,p,e,l,leaf,pick}=g
 const a=pick(8,5,10,9),x=pick(-15,-5,-17,-8)
 leaf(a,-7,-3,-11,3);leaf(a,-8,8,-10,3);leaf(a,-6,9,-4,3)
 const [shade,base,lit]=j===3?[S,V,U]:[B,R,O]
 tag('body')
 e(shade,a,-5,8,8);p(shade,a-7,-9,a+6,0,x,16,x-1,14)
 e(base,a-1,-6,8,7);p(base,a-8,-9,a+4,-1,x,15,x,13)
 e(lit,a-3,-6,6,6);p(lit,a-8,-9,a+2,-3,x+1,14)
 l(j===3?P:Y,2,a-1,-10,a-6,-8,x+6,6)
 l(base,2,a-6,-7,a-2,-4);l(shade,1,a,-1,a+3,1);l(base,1,x+6,5,x+9,7)
}
export function broccoli(g){
 const {j,tag,p,e,l,pick,spots}=g
 const x=pick(0,-3,5,-2),y=pick(16,14,17,15)
 tag('stem')
 p(N,x-5,y,-6,1,-14,-6,12,-8,7,1,x+4,y)
 p(L,x-4,y,-5,1,-12,-5,10,-6,6,1,x+3,y)
 p(G,x-4,y,-4,1,-9,-4,-3,-4,0,0,8,-5,2,3,x,y)
 e(Y,x,y-1,4,1)
 for(const [a,b,r] of pick([[-10,-4,7],[9,-6,7],[-1,-9,8],[5,-2,5],[-5,-2,5]],[[-10,-6,5],[2,-10,8],[11,-3,6],[-6,-1,7],[1,-4,6]],[[-8,-9,6],[0,-9,7],[9,-8,6],[-8,-3,7],[4,-3,7]],[[-10,-5,6],[10,-6,7],[-1,-12,6],[-3,-6,7],[5,-5,6]])){
  tag('body')
  e(N,a,b,r);e(L,a-1,b-1,r-1)
  e(G,a-2,b-3,r-3,2);e(G,a+2,b-3,1);spots(Y,a-2,b-4,a-3,b-3);spots(N,a-2,b+1,a+2,b,a,b+2)
 }
}
export function tomato(g){
 const {j,tag,p,e,l,pick,spots}=g
 const w=pick(17,14,18,16),h=pick(14,16,12,15),x=pick(1,-4,3,5)
 e(B,0,1,w,h);e(R,-1,0,w-1,h-1)
 if(j===2)for(let a of [-11,-5,2,10]){e(B,a,1,6,12);e(R,a-1,0,5,12)}
 e(O,6-w,2-h*.4,4,5);l(F,2,4-w,-3,7-w,-7)
 tag('stem');l(N,2,x,5-h,x+2,-h-3)
 tag('leaf')
 p(N,x,2-h,x+9,6-h,x+3,6-h,x,12-h,x-3,6-h,x-11,7-h)
 p(L,x,1-h,x+10,4-h,x+4,5-h,x,10-h,x-1,5-h,x-10,5-h)
 l(G,1,x-5,3-h,x+1,3-h,x,6-h)
}
export function ear_of_corn(g){
 const {j,p,l,tag,e,pick}=g
 const s=pick(.52,.21,.76,-.37)
 e(B,s*8,-8,9,10);p(B,s*8-9,-8,s*8+9,-8,5-9*s,10,-9*s-5,10)
 for(let a=-3;a<=3;a++)for(let i=-2;i<=2;i++){
  if(Math.abs(a)===3&&Math.abs(i)>1)continue
  if(a===3)continue
  const y=a*4-2,x=Math.round(-s*y+4*i)
  tag('pip');e(j===3?R:O,x,y,2,2);e(j===3?P:(j===1&&(a+i)%2?F:Y),x-.5,y-.5,1,1);g.d(F,x-1,y-1)
 }
 tag('leaf')
 p(N,-17,0,-2,9,13,3,3,16,-5,18)
 p(L,-17,1,-3,9,1,16,-6,16)
 p(G,-16,1,-9,7,-6,14)
 p(L,-5,15,0,8,11,2,14,-2,12,8,1,16)
 l(G,1,-3,14,3,9,10,5)
}
export function cucumber(g){
 const {j,e,l,p,tag,pick,spots}=g
 const y=pick(11,10,8,13),x=pick(11,10,13,10)
 const w=pick(7,8,5,5)
 p(N,-x-w,y-w+2,x-w,-y-w+2,x+w,-y+w-2,-x+w,y+w-2)
 e(N,-x,y,w);e(N,x,-y,w)
 p(L,-x-w+1,y-w+2,x-w+2,-y-w+2,x+w-2,-y+w-2,-x+w-3,y+w-2)
 e(L,-x,y-1,w-1);e(L,x,-y-1,w-1)
 l(G,2,-x-2,y-2,1,-5,x-2,-y-3);spots(Y,x,-y-1,3,-6,-3,0,-8,4);spots(N,x+1,-y+3,4,-2,-2,4,-5,7)
 if(j===1||j===3){tag('flesh');e(N,-x,y,w);e(G,-x,y,w-1);e(F,-x,y,w-3);e(G,-x,y,1,2);e(Y,2-x,y-2,1)}
}
export function hot_pepper(g){
 const {j,p,e,l,tag,pick}=g
 const a=pick(8,6,11,7),b=pick(-17,-15,-17,-10),x=pick(13,16,9,15)
 e(B,a,-4,8,9)
 p(B,a-8,-3,-3,5,b,x,a-8,13,a+4,7,a+8,-1)
 e(R,a-1,-5,7,8)
 p(R,a-8,-3,-4,5,b,x,a-9,11,a+2,6,a+5,0)
 l(O,3,a,-9,a-5,-2,a-7,3,-8,9)
 l(Y,1,a-1,-8,a-5,-3,a-6,0)
 tag('cap');p(N,a-7,-8,a-2,-13,a+4,-13,a+8,-6,a+3,-9,a,-7,a-2,-10)
 p(L,a-5,-10,a-2,-13,a+4,-13,a+6,-9,a+3,-10,a,-9,a-2,-11)
 tag('stem');l(L,2,a,-10,a+2,-16,a+6,-17)
}
export function mushroom(g){
 const {p,e,l,tag,j,pick,d}=g
 const h=pick(15,14,17,14),w=pick(17,16,14,17),x=pick(0,3,-3,3)
 tag('stem');e(B,x,h-6,9,8);p(B,-6,-2,7,0,x+8,h-3,x-8,h-3)
 e(O,x-1,h-6,8,7);p(Y,-5,0,5,0,x+4,h-2,x-5,h)
 e(F,x-3,h-7,3,6)
 tag('cap')
 const c=pick(R,O,B,Y),light=pick(O,Y,R,F)
 p(B,-w,0,-w+3,-8,-8,-13,1,-16,9,-13,w-2,-7,w,2,7,6,-8,5,-w,3)
 e(O,0,2,w-1,3);e(B,0,3,w-4,2)
 p(c,-w,0,-w+4,-9,-6,-14,1,-15,9,-12,w-1,-4,w,1,5,0,-6,1,1-w,2)
 p(light,3-w,-2,7-w,-10,0,-14,6,-11,-4,-9)
 tag('spot')
 if(j===0){e(F,-9,-5,4,3);e(F,2,-11,3,3);e(F,8,-5,4,2);e(Y,-1,-3,2)}
 else{l(j===2?O:Y,2,7-w,-6,-3,-11,0,-11);d(F,10,-5);d(F,7,-4)}
}
export function avocado(g){
 const {tag,e,p,l,pick,j,ball}=g
 const x=pick(3,-3,0,8),w=pick(15,13,16,14),a=pick(8,9,6,8)
 for(const [c,k] of [[N,0],[L,1],[G,3],[Y,5]]){
  tag(k<3?'peel':'flesh');e(c,0,5,w-k,13-k);e(c,x,-9,a-k,9-k)
  p(c,x-a+k,-10,x+a-k,-10,w-k,4,k-w,4)
 }
 tag('pip');ball([S,B,R,O],0,5,j===1?7:8,8)
 l(Y,1,-4,1,-2,-1,1,-1)
}
