import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P,ice,wine,jam,sun,ripe,toast} from './ink.mjs'
function sprig(g,x,y,dx,side,w=12){
 const {tag,l,leaf}=g
 tag('stem');l(S,2,x,y,x+dx,y-7);l(B,1,x,y,x+dx,y-7)
 leaf(x+dx*.6,y-4,w*side,-4,4)
}
export function red_apple(g){
 const {j,p,e,l,tag,pick,spots}=g
 const w=pick(17,16,14,18),h=pick(14,13,15,12),a=w-9
 e(B,-a,0,9,h);e(B,a,0,9,h)
 p(B,-w,1,0,-h+4,w,0,w-4,h-1,w-8,h,0,h-2,8-w,h,4-w,h-3)
 e(R,-a,-1,8,h-1);e(R,a-1,-1,7,h-1)
 p(R,1-w,1,0,-h+5,w-3,-3,w-5,h-4,w-9,h-2,-1,h-4,7-w,h-1)
 p(O,2-w,-4,6-w,3-h,9-w,3-h,6-w,-2,5-w,3,3-w,6)
 l(F,2,4-w,-5,6-w,5-h,8-w,4-h);spots(Y,9-w,2,6-w,5,9-w,4)
 e(B,1,4-h,5,1);sprig(g,1,4-h,pick(3,-3,4,-4),j%2===0?-1:1)
}
export function tangerine(g){
 const {j,ball,leaf,e,p,l,pick,d,spots,tag}=g
 const a=pick(15,17,14,16),b=pick(15,14,16,13)
 ball(sun,0,1,a,b)
 e(O,2,3,a-4,b-5)
 l(Y,1,1-a,0,5-a,-7,9-a,-9)
 spots(F,4-a,-3,5-a,-3,5-a,-4)
 tag('spot')
 for(let i=0;i<20;i++){
   const x=(i*11+j*3)%25-12,y=(i*i*3+i+j*5)%17-5
   if(x*x+y*y<144)d(x+y<1?O:Y,x,y)
 }
 tag('stem');e(L,0,3-b,3,1);l(N,1,0,3-b,1,-b)
 if(j!==2)leaf(0,2-b,j===1?-14:14,-4,4)
 if(j===3)leaf(0,2-b,-11,-6,4)
}
function crescent(g,x,y,b,tilt){
 const {tag,p,e,l,d}=g
 const f=(...a)=>a.map((v,i)=>i%2?Math.round(v+y+tilt*a[i-1]):v+x)
 tag('body')
 p(b,...f(-16,2,-6,4,1,2,8,-4,11,-11,13,-13,17,-10,16,-3,12,6,6,11,-4,13,-12,10,-17,5))
 p(O,...f(-16,2,-6,4,1,2,8,-4,11,-11,14,-12,15,-4,10,5,6,9,-4,11,-12,9,-17,5))
 p(Y,...f(-16,2,-6,4,1,2,8,-4,11,-11,14,-12,13,-4,9,3,2,8,-7,9,-14,6))
 l(F,2,...f(-9,5,-4,5,3,2,9,-4,11,-8))
 tag('stem');l(B,3,...f(13,-10,13,-15));l(L,2,...f(12,-11,12,-14))
 l(S,2,...f(-17,3,-16,5));d(B,...f(-9,8));d(O,...f(-6,7))
}
export function banana(g){
 const {j}=g
 if(j===2)crescent(g,-1,-3,B,.12)
 crescent(g,j===2?1:0,j===2?3:0,B,g.pick(-.32,.21,-.19,-.08))
}
export function watermelon(g){
 const {j,pick,tag,p,e,l}=g
 const dx=pick(-3,7,-1,-9),h=pick(-16,-13,-6,-14),w=pick(17,16,18,17),y=pick(6,5,1,5)
 function arc(c,b,k){
   p(c,dx,h,-w+k,y-b,9-w+k,y+6-b,0,y+8-b,w-8-k,y+6-b,w-k,y-b)
 }
 tag('peel');arc(N,0,0);arc(L,1,0);arc(G,3,1);arc(F,5,2)
 tag('flesh');arc(R,7,3)
 l(P,2,dx+1,h+3,4-w,y-7)
 tag('pip')
 for(let [u,v] of [[0,.7],[-.45,.74],[.44,.73],[-.26,.49],[.24,.46]]){
   const x=Math.round(u*w+dx*(1-v)),z=Math.round(h*(1-v)+v*(y-2))
   e(S,x,z,1,1);l(B,1,x,z+1,x+1,z+1)
 }
}
export function pear(g){
 const {e,p,tag,l,pick,j,spots}=g
 const x=pick(-4,3,-1,5),w=pick(14,15,12,13),h=pick(7,8,5,6)
 e(N,0,6,w,11);e(j===2?R:L,0,5,w-1,11);e(j===2?O:G,-2,4,w-3,10)
 p(j===2?R:L,x-h,-9,x-3,-13,x+3,-13,x+h,-8,w-2,3,-w+1,2)
 p(j===2?O:G,x-h+1,-9,x-2,-12,x+2,-12,x+4,-8,w-5,4,-w+2,6)
 p(Y,3-w,5,x-h+2,-8,x,-10,x-2,0,7-w,7,5-w,11)
 l(F,2,4-w,4,6-w,0)
 tag('spot');spots(L,-3,7,-2,10,2,9,5,7,0,13,-1,1);sprig(g,x,-10,j%2?-3:3,j%2?-1:1)
}
export function peach(g){
 const {e,p,pick,j,leaf,l,tag}=g
 const x=pick(-3,3,0,5),a=pick(16,15,14,17),y=pick(15,16,17,13)
 leaf(x,-7,14,-8);leaf(x,-7,-13,-10)
 tag('body')
 e(B,9-a,-1,9,12);e(B,a-9,-1,9,12)
 p(B,-a,-2,0,-6,a,1,a-4,8,x,y,5-a,8)
 e(R,a-10,-2,8,11);e(O,8-a,-1,7,11);e(P,a-11,-4,6,7)
 p(O,2-a,-3,0,-9,a-5,4,x,y-2,6-a,7)
 p(Y,2-a,-1,6-a,-8,10-a,-8,7-a,1,7-a,5)
 l(F,2,6-a,-5,8-a,-8,10-a,-8)
 l(R,2,-1,-9,x-4,-4,x-5,1,x-3,8,x,y-2)
 l(Y,1,x-2,-5,x-3,0,x-2,4)
}
export function cherries(g){
 const {ball,j,tag,l,leaf,pick,e}=g
 const x=pick(1,-4,6,0),a=pick(6,4,8,3),b=pick(4,9,3,10)
 tag('stem')
 l(N,2,-9,a,x-4,-8,x,-16,x+2,-7,8,b)
 l(L,1,-9,a,x-4,-8,x,-16,x+2,-7,8,b)
 leaf(x,-13,pick(14,-12,-14,13),pick(-2,-4,0,-4),3.8)
 if(j===2)leaf(x,-13,11,-3,3)
 tag('body');ball(wine,-8,a,9,9);ball(wine,8,b,9,8)
 e(B,-7,a-6,3,1);e(B,7,b-5,3,1)
 tag('stem');l(L,1,-7,a-6,-6,a-10);l(L,1,7,b-5,5,b-9)
}
export function grapes(g){
 const {j,pick,tag,l,leaf,e,ball}=g
 const c=pick([S,V,U,P],[N,L,G,F],[K,S,V,U],[S,B,R,P])
 const radius=pick(5,5,6,4)
 const grid=pick([3,4,3,2,1],[4,3,2,1],[3,3,2,1],[4,4,3,3,2,1])
 for(let i=0;i<grid.length;i++)for(let a=0;a<grid[i];a++){
  const x=(a-(grid[i]-1)/2)*(radius*1.6)+i*pick(.4,-.8,.8,-1)
  const y=i*pick(5,6.6,6,4.1)-7+(a%2)
  ball(c,x,y,radius,radius)
 }
 tag('stem');l(B,2,0,-9,4,-14,7,-16);leaf(3,-13,-14,-4,4);leaf(3,-13,12,1,3)
}
export function pineapple(g){
 const {p,l,e,tag,pick,j,d}=g
 const a=pick(12,10,13,11),b=pick(13,14,12,14),dx=pick(0,-3,4,1)
 tag('leaf')
 for(let i=-2;i<3;i++){
  const x=dx+6*i,y=-17+Math.abs(i)*3
  p(N,-6,-5,x,y,6,-5)
  p(L,-4,-6,x,y,4,-6)
  l(G,1,x,y+1,i,-6)
 }
 tag('body');e(B,0,6,a,b);e(O,-1,5,a-1,b-1)
 for(let r=-2;r<=2;r++)for(let k=-2;k<=1;k++){
  const x=k*6+(r%2===0?3:0),y=5+r*4
  if((x/(a-2))**2+((y-5)/(b-3))**2>1)continue
  p(x+y>9?R:Y,x-3,y,x,y-2,x+3,y,x,y+2)
  d(x+y>9?B:O,x,y);d(x+y>9?O:F,x-1,y-1)
 }
}
export function mango(g){
 const {j,p,e,l,leaf,pick,tag}=g
 const a=pick(9,12,6,10),b=pick(14,11,16,12)
 leaf(6,-9,j%2===0?10:-13,-7)
 tag('body')
 e(B,2,-2,a+3,b);e(R,1,-3,a+2,b-1);e(O,0,-2,a+1,b-2)
 p(B,-a,-5,0,0,a,5,a-4,11,-6,15,-16,14,-13,7)
 p(O,-a,-6,2,-1,a-2,4,a-5,10,-6,14,-14,13,-11,5)
 p(Y,-a,-4,-6,-10,-5,-8,-4,2,-8,8,-12,11)
 e(j%2===0?R:G,4,-8,5,5);l(F,2,2-a,-3,5-a,-8)
}
export function plum_fruit(g){
 const {pick,j,ball,leaf,l,e}=g
 const a=pick(15,13,16,14),b=pick(14,15,13,15)
 ball(pick([S,V,U,P],[K,S,V,U],[N,L,G,F],[S,B,P,U]),0,1,a,b)
 l(j===2?L:S,1,5,2-b,9,-6,10,3,6,b-1)
 sprig(g,0,4-b,2,j%2?-1:1)
}
function kiwiSlice(g,x,y,a,b){
 const {e,l,tag}=g
 tag('peel');e(B,x,y,a,b);e(O,x,y,a-1,b-1)
 tag('flesh');e(L,x,y,a-2,b-2);e(G,x,y,a-4,b-4)
 tag('pip')
 for(let i=0;i<14;i++){
  const s=Math.sin(i*Math.PI/7),c=Math.cos(i*Math.PI/7)
  l(Y,1,x+c*a*.27,y+s*b*.27,x+c*a*.64,y+s*b*.64)
  l(S,1,x+c*a*.48,y+s*b*.48,x+c*a*.54,y+s*b*.54)
 }
 tag('flesh');e(F,x,y,a*.26,b*.3)
}
export function kiwi_fruit(g){
 const {j,e,l}=g
 if(j<2)kiwiSlice(g,0,0,j===0?16:14,j===0?16:18)
 if(j===2){e(B,3,-5,14,12);e(O,2,-6,12,11);kiwiSlice(g,-3,4,14,12)}
 if(j===3){kiwiSlice(g,5,-6,12,11);kiwiSlice(g,-5,5,13,12)}
}
export function lemon(g){
 const {e,l,j,p,pick,leaf,tag,spots}=g
 const a=pick(14,15,13,16),b=pick(13,11,12,14),x=pick(9,6,11,3)
 if(j===2)leaf(10,-7,5,-10)
 tag('body')
 e(R,0,0,a,b)
 p(O,-18,x,-12,-2,1,-b+1,11,-b+3,17,-x-2,17,-x+2,11,4,-2,b,-12,b-3,-17,x+2)
 e(Y,-1,-1,a-2,b-2);l(Y,3,-16,x,-9,4,10,-7,16,-x)
 l(F,2,3-a,-2,7-a,4-b,1,3-b)
 spots(O,1,5,4,7,9,0,7,4,12,-3)
}
