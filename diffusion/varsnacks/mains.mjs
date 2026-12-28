import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P,ice,wine,jam,sun,ripe,toast} from './ink.mjs'
export function pizza(g){
 const {j,tag,e,l,p,pick,spots}=g
 const x=pick(0,-8,5,10),w=pick(16,17,15,16),h=pick(17,15,18,14)
 tag('crust')
 p(B,-w,-10,-5,-15,7,-14,w,-10,x,h)
 p(R,1-w,-10,0,-13,w-1,-9,x,h-2)
 tag('filling')
 p(Y,2-w,-9,0,-11,w-2,-8,x,h-2)
 l(F,1,4-w,-7,x-1,h-5)
 tag('topping')
 for(let [u,v] of [[-6,-5],[6,-5],[x*.55,5]]){
  if(j===1){
   e(B,u,v-1,4,3);p(F,u-3,v-1,u-1,v-3,u+2,v-3,u+3,v,u+1,v,u+1,v+2,u-1,v+2,u-1,v)
  }else{
   e(B,u,v,3);e(R,u,v-1,3)
   if(j===2)l(G,2,u+2,v-2,u+3,v)
   else{e(O,u-1,v-1,1);g.d(P,u+1,v-2)}
  }
 }
 if(j===3){e(S,0,0,2);e(O,0,0,1);l(L,2,-3,0,-1,4);l(G,2,5,1,8,-1)}
 tag('crust');l(B,5,1-w,-10,-6,-14,7,-14,w-1,-10)
 l(O,4,1-w,-11,-6,-14,7,-14,w-1,-11)
 l(Y,1,2-w,-12,-5,-15,7,-15,w-1,-12);spots(R,-7,-13,3,-14,6,-13,12,-12)
}
function bun(g,w,h,c){
 const {tag,p,e,l,pick,spots}=g
 tag('crust');p(B,-w,h,w,h,w-1,h+3,w-6,h+5,5-w,h+5,1-w,h+3)
 p(O,-w,h,w-1,h,w-4,h+3,4-w,h+4)
 p(Y,1-w,h,w-6,h,w-8,h+2,4-w,h+2)
}
function burgerFill(g,w,v){
 const {tag,p,e,l,pick,spots}=g
 tag('filling');l(S,6,3-w,v,w-3,v);l(B,4,3-w,v,w-3,v);l(R,1,4-w,v,w-9,v)
 l(O,1,-6,v,-3,v);l(O,1,6,v+1,8,v+1)
 tag('topping');p(O,1-w,v-3,w-1,v-3,8,v+1,4,v-2,-6,v-1,-9,v+2)
 p(Y,1-w,v-3,w-1,v-3,7,v,-6,v-2,-9,v+1)
}
export function hamburger(g){
 const {j,p,e,l,tag,pick,spots}=g
 const w=pick(17,16,15,16),y=pick(8,12,9,7)
 bun(g,w,y)
 if(j===1)burgerFill(g,w,y-3)
 const t=j===1?2:y-3
 burgerFill(g,w,t)
 tag('filling');l(R,3,2-w,t-5,w-2,t-5);l(P,1,-10,t-5,-5,t-5)
 if(j===2){l(L,4,-12,6,12,6);l(G,2,-12,5,12,5)}
 tag('leaf')
 const h=t-9
 p(L,-w-1,h+2,3-w,h,w-3,h,w+1,h+2,w-2,h+4,7,h+3,5,h+5,0,h+3,-4,h+5,-11,h+3,-w,h+5)
 l(G,2,-w,h+2,-12,h,-8,h+2,-3,h,2,h+2,9,h,15,h+2)
 tag('crust')
 p(B,-w,h,4-w,h-6,-6,h-9,7,h-9,w-3,h-6,w,h,w-3,h+1,5-w,h+1)
 p(O,-w,h,4-w,h-6,-6,h-9,7,h-9,w-4,h-6,w-2,h)
 p(Y,2-w,h-1,6-w,h-6,-6,h-8,6,h-8,10,h-5,-6,h-5)
 spots(F,-9,h-5,-8,h-5,-3,h-7,5,h-6,6,h-6,-2,h-3,-1,h-3,10,h-4)
}
export function taco(g){
 const {j,e,p,l,tag,pick,d,spots}=g
 const w=pick(17,16,15,18),x=pick(-2,3,-5,1),y=pick(11,9,12,8)
 tag('crust')
 e(O,0,-3,w-1,10)
 tag('filling')
 for(let a=0;a<7;a++){
  const u=a*5-15,v=1-Math.round(10*Math.sin(a*.51))
  e(L,u,v,3);e(G,u-1,v-1,2);e(j===1?R:B,u,v+3,3);e(j===2?F:R,u+1,v,2)
 }
 tag('crust')
 p(B,-w,y-1,4-w,0,x-6,-5,x+5,-6,w-3,-1,w,y-4,w-3,y,4-w,y+3)
 p(j===1?Y:O,1-w,y-2,4-w,-1,x-6,-6,x+5,-6,w-3,-1,w-1,y-5,w-4,y-1,4-w,y+1)
 p(j===1?F:Y,2-w,y-3,6-w,-1,x-5,-5,x+4,-5,w-5,-1,5,y-2,6-w,y)
 l(F,1,5-w,2,x-4,-4,x+2,-4);spots(O,-10,6,-8,3,-5,5,1,0,5,2,8,-1,3,4)
}
export function sandwich(g){
 const {j,e,l,p,tag,pick,spots}=g
 const w=pick(18,17,16,17),x=pick(-4,8,-11,-6),y=pick(4,8,6,3)
 for(let t of [10,7,4,2,0]){
  tag(t===0||t===10?'crust':'filling')
  const c=t===10?O:t===7?L:t===4?R:t===2?Y:B
  p(c,-w,y+t-4,x,-15+t,w,y+t-7,x+4,y+t)
  if(t===7){l(G,2,-w,y+3,x+3,y+7,w-2,y+1);e(G,-6,y+6,2,1);e(L,7,y+3,3,2)}
 }
 tag('crumb')
 p(Y,1-w,y-5,x,-15,w-1,y-8,x+4,y-1)
 p(F,4-w,y-6,x,-13,w-5,y-8,x+4,y-3)
 spots(Y,-6,-4,-4,-8,0,-5,4,-6,2,-3,-3,-3)
}
export function meat_on_bone(g){
 const {j,p,l,e,tag,pick,spots}=g
 const t=pick(12,9,13,5)
 tag('stick');l(Y,6,-14,t,14,-t);l(F,3,-14,t-2,14,-t-2)
 for(const s of [-1,1]){e(Y,15*s,-t*s,3);e(F,13*s,-(t+2)*s,3);e(F,15*s,-t*s-1,2)}
 tag('body');e(S,0,0,13,13);e(B,-1,-1,12,12);e(R,-4,-4,9,8);e(O,-3,-8,5,3)
 l(Y,1,-9,-7,-5,-10,0,-10);l(B,2,-9,1,-4,5);l(B,2,-6,-3,1,4);l(B,2,-1,-5,4,0)
 if(j===1){e(P,6,4,5,5);e(Y,7,3,2)}
}
export function hot_dog(g){
 const {j,e,p,l,tag,pick}=g
 const a=pick(8,4,6,2)
 tag('crust');l(B,15,-9,a-2,9,-a-2);e(B,-10,a-3,8,9);e(B,10,-a-3,8,9)
 l(O,13,-9,a-3,9,-a-3);l(Y,8,-12,a-5,10,-a-5);l(F,2,-14,a-5,5,-a-4)
 tag('filling')
 e(B,-13,a+1,5);e(B,13,1-a,5);l(B,9,-14,a,14,-a)
 l(R,7,-14,a,14,-a);e(R,-15,a,3);e(R,14,-a,4);l(P,2,-16,a,-13,a-2)
 tag('topping')
 for(let i=0;i<5;i++){const x=5*i-11,y=Math.round(-a*x/14);l(j===0?G:j===3?F:Y,2,x-2,y+1,x,y-2,x+3,y-1)}
 tag('crust');l(O,6,-10,a+6,10,6-a);e(O,-10,a+6,3);e(O,10,6-a,3);l(Y,3,-10,a+5,9,5-a)
}
export function sushi(g){
 const {j,e,p,l,tag,pick,spots}=g
 if(j===1){
  tag('peel');e(N,0,4,16,12);p(N,-16,5,-16,-5,16,-5,16,5);l(A,3,-12,3,-12,10)
  tag('body');e(S,0,-5,16,11);e(F,0,-5,14,9);e(L,0,-5,9,6);e(G,3,-6,5,4);e(R,-4,-5,4);e(O,-3,-6,3)
  return
 }
 const w=pick(17,16,16,18),y=pick(1,1,-3,4)
 tag('body');e(Y,0,5,w-1,9);e(F,0,3,w-2,9);spots(Y,-8,8,-6,8,-10,6,-2,11,5,10,10,7,3,8,12,5)
 tag('topping')
 p(B,-w,1,-w+4,-8,0,-13,w-5,-9,w,y+1,7,4,-5,4)
 p(R,-w,1,-w+4,-9,0,-13,w-5,-9,w,y,7,2,-5,2)
 p(j===3?P:O,-w+2,1,5-w,-9,0,-12,w-6,-9,w-3,-1,-4,0)
 for(let u=-10;u<=9;u+=6)l(F,1,u,-7,u+4,0)
 if(j===2){tag('peel');p(N,-3,-12,4,-12,5,12,-2,13);l(A,1,-1,-8,0,6)}
}
export function burrito(g){
 const {j,e,p,l,tag,pick,spots}=g
 const a=pick(-8,-4,-10,-6),x=pick(7,6,5,8),h=pick(16,13,17,14)
 tag('crust');p(O,-18,h-9,x-10,a-6,x+9,a+4,-3,h,-12,h)
 e(B,x,a,10,8);e(O,x,a,9,7)
 tag('filling');e(L,x,a,8,6)
 for(let i=-1;i<=1;i++){e(i?G:R,x+i*5,a-1,3);e(i===1?R:B,x+i*4,a+2,2)}
 tag('crust')
 p(Y,-18,h-9,x-10,a-2,x-4,a+3,x+5,a+7,-5,h-1,-12,h)
 p(F,-17,h-10,x-9,a-1,x-4,a+5,-3,h-6,-11,h-4)
 l(O,1,-17,h-9,-11,h-8,-4,h-2);spots(O,-8,7,-6,4,-3,5,-2,2,0,3)
}
export function bread(g){
 const {j,tag,l,e,p,pick,spots}=g
 const w=pick(17,16,18,15),h=pick(12,13,11,15)
 tag('crust')
 p(B,-w,1,0,-h,w,1,w-2,h,3-w,h)
 e(B,0,0,w,h);e(O,-1,-1,w-1,h-1);e(Y,-3,-3,w-4,h-4)
 p(O,1-w,0,w-3,0,w-3,h-3,4-w,h-2)
 e(Y,0,0,w-4,h-4)
 if(j===3){tag('crumb');p(F,4-w,0,w-4,0,w-4,h-3,4-w,h-3);e(F,0,0,w-4,h-3);spots(Y,3,4,-7,8,6,-2,-5,-7,8,5)}
 else for(let i=-1;i<=1;i++){l(O,3,i*8-2,-8,i*8+2,0);l(F,2,i*8,-8,i*8+3,-2)}
 if(j===1)spots(F,-12,-1,2,4,6,7,-3,3,9,-2,-11,3,-9,6)
 if(j===2){for(let k=-1;k<=1;k++){e(O,k*10,-2,7,9);e(Y,k*10-1,-4,6,7);l(F,2,k*10-5,-6,k*10-2,-9)}}
}
export function cheese_wedge(g){
 const {j,tag,e,p,l,pick}=g
 const x=pick(6,-6,10,4),w=pick(17,18,15,16),y=pick(11,9,13,10)
 p(B,-w,0,x,-14,w,-6,w,8,x,y+2,-w,y)
 p(O,1-w,1,w-1,-6,w-1,7,x,y+1,1-w,y-1)
 p(Y,-w,0,x,-14,w,-6,x,0,-w,2)
 p(j===1?F:Y,1-w,2,x,1,x,y,1-w,y-1)
 l(F,1,1-w,0,x,-13)
 tag('spot')
 for(let [u,v,r] of [[-6,-3,2],[4,-7,3],[-10,6,2],[1,6,3],[11,3,2]]){
  e(R,u,v,r,v<0?1:r);e(O,u,v+1,r-1,1)
 }
}
export function fish(g){
 const {tag,e,l,p,d,pick,j}=g
 const x=pick(5,4,5,5),y=pick(11,8,13,9)
 const [shade,base,bright]=pick([N,A,C],[S,N,A],[B,R,O],[S,V,U])
 tag('tail');p(shade,3,1,18,-y+1,15,0,18,y,6,4)
 p(base,8,1,17,3-y,13,1,17,y-2)
 p(shade,-10,-5,0,-y-4,7,-4);p(shade,-7,4,1,y+3,4,4)
 tag('body');e(shade,-x,0,13,y);e(base,-x,-1,12,y-1)
 p(bright,-16,1,-6,1,5,4,-3,y-2,-10,y-2);e(I,-x,5,7,2)
 l(shade,1,-9,4,-6,1,-6,-5)
 tag('spot');e(F,-12,-3,3);e(K,-13,-3,2);d(I,-13,-4)
 for(let i=0;i<3;i++)l(bright,1,i*3-4,-4,i*3-3,-2,i*3-4,0)
}
