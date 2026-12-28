import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P,ice,jam,wine,ripe} from './ink.mjs'
function star(g,x,y,r,c){
 g.p(c,x,y-r,x+1,y-1,x+r,y,x+1,y+1,x,y+r,x-1,y+1,x-r,y,x-1,y-1)
}
export function magic_orb(g){
 const {tag,e,p,l,j,pick,ball,spots}=g
 const r=pick(14,13,15,12),y=pick(0,1,0,1)
 tag('glass');ball(pick([S,V,U,P],[N,A,C,F],[B,R,P,Y],[N,L,G,I]),0,y,r)
 tag('glow')
 e(j%2?C:U,1,y,8);star(g,1,y,9,F);star(g,-6,-7,3,I)
 const c=pick(U,I,P,C)
 l(c,1,-14,2,-17,7,-13,9,-3,8,7,5,15,0,18,-6,13,-7)
 l(F,1,-13,8,-5,7,9,2,14,-2)
 star(g,-12,7,3,F);star(g,13,-5,j+1,Y)
}
export function spellbook(g){
 const {tag,e,p,l,pick,j,spots}=g
 const a=pick(14,12,16,13),h=pick(17,18,15,16),c=pick(V,L,N,B)
 p(S,-a,-h,a,-h,a,h,2-a,h,-a,h-4)
 tag('page');p(Y,1-a,h-4,a-1,h-5,a-1,h-1,2-a,h-1);l(F,1,3-a,h-3,a-4,h-3)
 tag('body');p(c,1-a,1-h,a-1,1-h,a-1,h-6,1-a,h-5)
 p(S,1-a,1-h,6-a,1-h,6-a,h-5,1-a,h-4)
 tag('trim')
 for(let y of [3-h,8-h,h-9])l(Y,2,1-a,y,5-a,y)
 l(O,1,8-a,3-h,a-3,3-h,a-3,h-8,8-a,h-8,8-a,3-h)
 for(const x of [8-a,a-3])for(const y of [3-h,h-8])e(Y,x,y,1)
 tag('mark')
 if(j===0){e(Y,3,-3,7);e(c,6,-5,6);star(g,7,0,3,F)}
 if(j===1){e(Y,3,-3,6);e(S,3,-3,5);star(g,3,-3,6,Y)}
 if(j===2){p(Y,3,-13,10,-3,3,7,-4,-3);p(A,3,-10,8,-3,3,4,-2,-3);star(g,3,-3,4,I)}
 if(j===3){e(Y,3,-6,5);e(S,3,-6,3);l(O,8,0,-1,6,-1);e(S,3,-2,2);l(S,1,3,-2,3,1)}
}
export function wrapped_gift(g){
 const {pick,j,p,l,e,tag}=g
 const w=pick(15,13,17,16),h=pick(16,17,13,15),x=pick(0,-2,4,-4)
 const [dark,base,c,d]=pick([B,R,Y,O],[N,A,P,R],[S,U,C,A],[L,G,Y,O])
 p(dark,-w,-6,w,-6,w,h,-w,h)
 p(base,1-w,0,w-4,0,w-4,h-2,1-w,h-2)
 p(dark,-w-1,-8,w+1,-8,w+1,-1,-w-1,-1)
 l(base,4,1-w,-6,w-3,-6)
 tag('trim')
 p(d,x-4,-8,x+4,-8,x+4,h,x-4,h)
 p(c,x-3,-8,x+2,-8,x+2,h-2,x-3,h-2)
 for(const i of [-1,1]){
  e(d,x+7*i,-12,6,5);e(c,x+7*i,-13,5,4);e(dark,x+7*i,-12,3,2)
  p(c,x,-8,x+11*i,-8,x+5*i,-12)
 }
 e(d,x,-9,4);e(c,x-1,-10,3);l(F,1,x-3,-10,x-1,-12)
}
export function basketball(g){
 const {j,pick,e,l,tag}=g
 const r=pick(17,16,18,15)
 e(B,0,0,r);e(R,-1,-1,r-1);e(O,-3,-3,r-4);l(Y,2,-11,-7,-7,-11,-3,-12)
 tag('mark')
 const f=(...v)=>v.map((x,i)=>Math.round((j===1?(i%2?-v[i-1]:v[i+1]):j===2?(i%2?-x:x):j===3?-x:x)*r/17))
 l(S,2,...f(-15,-6,-8,-3,1,1,9,3,15,5))
 l(S,2,...f(-4,-16,-3,-7,-3,-2,-5,6,-9,13))
 l(S,2,...f(-14,-9,-10,-7,-9,-2,-11,3,-15,6))
 l(S,2,...f(8,-14,4,-8,4,0,7,9,11,11))
}
function pent(g,x,y,s,c){
 g.p(c,x,y-s,x+s,y-s*.25,x+s*.64,y+s*.84,x-s*.64,y+s*.84,x-s,y-s*.25)
}
export function soccer_ball(g){
 const {j,p,l,tag,pick,e}=g
 const a=pick(16,17,15,17),b=pick(17,15,16,16),x=pick(-2,3,-4,2),y=pick(-2,-3,2,1)
 p(A,-a,-6,-9,2-b,0,-b,9,2-b,a,-4,a,6,8,b-2,0,b,-10,b-3,-a,6)
 e(I,-1,-1,a-1,b-1);e(F,-3,-4,a-4,b-4)
 tag('mark')
 for(let [u,v] of [[0,4-b],[a-3,-4],[9,b-6],[-9,b-6],[3-a,-4]]){
  l(N,1,u,v,x,y);pent(g,u,v,4,S)
 }
 pent(g,x,y,6,K);pent(g,x-1,y-1,4,S)
}
export function open_book(g){
 const {p,l,tag,pick,j}=g
 const a=pick(18,17,16,17),b=pick(12,14,16,11),x=pick(0,-3,3,-1)
 for(const i of [-1,1]){
  tag('body')
  p(j%2?V:B,x,5-b,i*a,-b,i*a,b-3,x,b)
  tag('page')
  p(Y,x,5-b,i*(a-2),-b-2,i*(a-1),b-5,x,b-2)
  p(F,x,5-b,i*8,-b,i*(a-2),-b-2,i*(a-2),b-7,i*8,b-6,x,b-2)
  tag('mark')
  for(let k=0;k<4;k++){
    const y=7-b+k*3
    l(k===0&&j===2?R:A,1,x+i*3,y,9*i,y-2,i*(a-5),y-2)
  }
 }
 tag('rim');l(O,1,x,5-b,x,b-2)
 tag('strap');p(R,x+1,3-b,x+4,2-b,x+4,4,x+3,2,x+1,4)
}
export function potion(g){
 const {tag,p,l,e,pick,j,spots}=g
 const a=pick(14,13,9,12),b=pick(12,10,13,11),h=pick(16,14,17,16)
 tag('glass');e(A,0,5,a,b);e(I,0,4,a-1,b-1)
 p(A,-6,-12,6,-12,6,-6,a,5,0,h,-a,5,-6,-6)
 p(I,-5,-12,5,-12,5,-5,a-2,4,0,h-1,2-a,4,-5,-5)
 if(j===1){p(A,-4,-6,5,-6,17,12,15,h,-15,h,-17,12);p(I,-4,-7,4,-7,15,11,14,h-1,-14,h-1,-15,11)}
 tag('fluid')
 const [base,c]=pick([B,R],[N,L],[S,V],[N,A])
 e(base,0,6,a-2,b-3);e(c,-1,5,a-3,b-4)
 if(j===1)p(c,-7,0,7,0,14,12,13,13,-13,13,-14,12)
 e(j%2?G:P,0,1,a-3,2);l(F,2,3-a,4,5-a,10);spots(F,1,4,4,7,-2,-3);e(I,2,8,1)
 tag('rim');l(A,5,-5,-12,5,-12);l(I,2,-6,-13,5,-13)
 tag('handle');l(B,4,-3,-16,3,-16);l(O,2,-3,-17,1,-17)
}
export function crystal_ball(g){
 const {j,tag,ball,pick,l,p,e}=g
 const a=pick(15,14,13,16),h=pick(16,15,17,16)
 tag('glass');ball(pick(ice,[S,V,U,P],[N,A,C,F],jam),0,-3,a,a)
 tag('glow');star(g,-4,-9,5,F);star(g,6,0,3,I);star(g,4,-8,2,F)
 tag('rim')
 p(S,-a+2,8,a-2,8,8,12,14,h,-14,h,-8,12)
 l(j===2?C:O,2,3-a,8,a-3,8);l(j===2?I:Y,1,-10,h-1,11,h-1)
 e(j%2?P:Y,0,11,3);e(j%2?V:R,0,11,2)
}
export function gem_stone(g){
 const {p,l,tag,pick,j}=g
 const w=pick(18,16,17,15),b=pick(15,17,14,18),a=pick(10,12,8,11),x=pick(1,-3,4,-2)
 const [dark,mid,lit,hi]=pick(ice,[N,L,G,F],[S,V,U,P],[B,R,P,Y])
 tag('glass');p(dark,-w,-4,-a,-13,a,-13,w,-4,x,b)
 p(mid,-w,-4,-a,-13,a,-13,w,-4)
 p(lit,-w,-4,-8,-4,x,b);p(mid,-7,-4,8,-4,x,b)
 p(hi,-a,-12,-w,-4,-8,-4);p(lit,-8,-4,1,-13,8,-4);p(lit,9,-5,a,-13,w,-4)
 l(hi,1,-w,-4,w,-4)
 tag('glow');star(g,-8,-4,4,F)
}
