import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P} from './ink.mjs'
import {face} from './faces.mjs'
import {wings,held} from './gear.mjs'
function tail(g,b){
 const {l,p,d,fill}=g
 if(b.actor!=='fox')return
 const [dark,mid,lit,bright]=b.ink
 const tip=b.fly?24:[22,21,24,22,22][b.kind],up=b.tailLift+(b.fly?-8:3)
 const x=tip,y=2-up
 const thick=[7,5,6,7,9][b.kind]
 const far=b.fly?8:4
 fill(dark,3,-3,8,1,13,2,18,y+1,tip,y-5,tip-1,y+3,tip-5,y+thick,14,far+3,6,5,3,3)
 p(mid,4,-2,10,2,14,1,x-1,y-2,x-3,y+4,15,far+1,9,far,5,2)
 p(lit,7,0,11,2,15,0,x-3,y-1,16,4,10,4)
 if(b.design==='silver')p(K,x-10,y+3,x-7,y,x-3,y-2,x-5,y+4,x-8,y+7)
 if(b.design==='bristle'){
  p(dark,7,1,14,-1,11,2,14,4,9,5)
  l(bright,1,9,0,12,1,17,y+1)
 }
 if(b.design==='arctic'){
   g.oval(I,15,1,7.4,5.6);g.e(F,15,0,6,4)
 }
 p(b.design==='silver'?I:F,x-8,y+2,x-3,y-2,x,y-4,x-1,y+3,x-5,y+thick-1,x-4,y+3,x-7,y+5)
 d(bright,x-9,y+4)
}
function legs(g,b){
 const {l,p,r,stroke,fill,e,oval}=g
 const [shadow,mid,lit]=b.ink,robot=b.actor==='robot',frog=b.actor==='toad'
 for(const near of [false,true]){
  const x=near?3:-2,m=near?mid:shadow
  let knee,foot
  if(b.fly){
    knee=near?[6,5+b.bounce]:[-5,6]
    foot=near?[13+b.posture,9]:[1,11+b.bounce]
  }else if(b.music){
    knee=near?[6+b.posture,5]:[-5,6+b.bounce]
    foot=near?[8+b.posture,11]:[-7+b.bounce,11]
  }else{
    knee=near?[-5,1+b.posture]:[-10,1]
    foot=near?[-6+b.posture,10+b.bounce]:[-12+b.posture,9+b.bounce]
  }
  const [u,v]=knee,[j,k]=foot
  if(frog){
   stroke(m,4,x,-1,u,v,j,k)
   oval(m,u,v,3.9,3.15)
   l(near?lit:m,2,u-3,v-1,u,v-2,u+2,v-1)
   const direction=b.fly?1:-1
   fill(m,j-1,k-2,j+direction*5,k-1,j+direction*6,k+1,j+direction*2,k+2,j-1,k+1)
   for(let i=0;i<3;i++)e(near?lit:mid,j+direction*(6-2*i),k+i,1.2)
  }else if(robot){
   stroke(S,3,x,0,u,v,j,k)
   oval(shadow,u,v,2.5);e(lit,u-1,v-.5,1.5)
   l(m,3,u,v+2,j,k-1);l(lit,1,u-1,v+2,j-1,k-2)
   const f=b.fly?1:-1
   fill(shadow,j-2,k-2,j+2,k-2,j+f*4,k,j+f*4,k+2,j-f*2,k+2)
   l(m,2,j-f,k,j+3*f,k);g.d(lit,j+2*f,k)
  }else{
   stroke(near?B:S,5,x,0,u,v)
   stroke(shadow,3,u,v+1,j,k)
   l(near?mid:shadow,2,x-1,-1,u-1,v-1)
   const f=b.fly?1:-1
   fill(S,j-f*2,k-1,j+f,k-2,j+f*5,k+1,j+f*4,k+2,j-f*2,k+2)
   l(near?mid:shadow,1,j-f,k,j+3*f,k)
  }
  g.mark(near?'nearFoot':'farFoot',j,k)
 }
}
function torso(g,b){
 const {p,r,l,e,d,fill,oval}=g
 const x=b.lean
 const [dark,base,light,shine]=b.ink
 const [deep,cloth,lit]=b.cloth
 const robot=b.actor==='robot',frog=b.actor==='toad'
 const half=robot?[7,6,4,7,5][b.kind]:frog?[7,8,8,5,7][b.kind]:[6,5,5,7,7][b.kind]
 l(K,7,b.hx,-16+x/3,x,-12);l(base,4,b.hx,-15+x/3,x,-11)
 if(b.outfit==='shoulder cape'){
   const t=b.fly?20:11,v=b.fly?-11:4
   fill(deep,x,-14,x+6,-12,t,v-3,t-4,v,t-6,v+3,4,1)
   p(cloth,x+2,-12,x+4,-12,t-1,v-3,t-8,v,5,-3)
   l(lit,1,x+5,-11,t-4,v-4)
 }
 if(robot&&b.design==='courier'){
   fill(B,x+3,-14,x+10,-12,x+11,-3,x+8,-1,x+3,-5)
   l(O,2,x+5,-12,x+9,-11,x+10,-6)
 }
 if(robot&&b.design==='spindle'){
  g.stroke(S,4,x,-13,0,1)
  for(let n=0;n<4;n++)l(base,1,x-2+n,-11+3*n,x+2+n,-11+3*n)
 }else{
   fill(dark,x-half+2,-13,x+half-2,-13,x+half,-9,half,0,half-2,2,-half+1,2,x-half,-6)
   p(base,x-half+1,-11,x+half-1,-12,half-2,-3,1,1,-half+1,-2)
   p(light,x-half+1,-10,x+1,-11,-1,-5,-half+1,-3)
 }
 if(frog){
  oval(shine,x-2,-6,Math.max(3,half-2),5.9)
  e(light,x-3,-5,Math.max(2,half-3),3.9)
  d(shine,x-5,-8);d(shine,x-4,-7)
 }else if(robot){
  if(b.design==='lantern'){
    oval(base,x,-6,6.6,6.2);e(light,x-2,-8,4,2)
  }
  if(b.design==='astrolabe'){
    fill(dark,x-7,-11,x+8,-11,3,1,-2,3)
    l(Y,2,x-6,-11,0,1,x+6,-11)
  }
 }else{
   p(F,x-5,-13,x+4,-12,x,-3,x-2,-6,x-3,-4,x-5,-8)
 }
 switch(b.outfit){
 case 'work vest':
   p(deep,x-1,-10,x+5,-11,half-1,1,0,-1);l(lit,2,x+1,-10,x+1,-7,0,-2)
   p(cloth,x-6,-11,x-5,-8,-4,0,-6,-3)
   d(b.trim,1,-3);d(b.trim,x,-7);break
 case 'silk sash':
   l(deep,5,x+4,-12,-4,-1);l(cloth,3,x+4,-12,-4,-1)
   l(lit,1,x+3,-11,-5,-1);e(b.trim,x,-7,1.9);break
 case 'striped jersey':
   p(cloth,x-5,-11,x+5,-11,5,0,-4,0)
   for(let n=0;n<3;n++)l(lit,1,x-4,-9+3*n,x+3+n,-10+3*n)
   break
 case 'pilot jacket':
   p(deep,x-4,-12,x+5,-11,5,0,-4,1,-6,-6)
   l(cloth,3,x+3,-11,2,-1);l(lit,1,x-2,-10,-1,-1)
   r(b.trim,0,-5,4,-4);d(F,1,-5);break
 case 'travel coat':
   p(cloth,x+1,-11,x+5,-11,half+1,2,1,1)
   p(deep,x-4,-9,-3,1,-6,1)
   l(lit,1,x+1,-9,0,-2);break
 }
 if(robot){
   oval(S,x-2,-7,2.8,2.5);e(b.eye,x-2,-7,1.7);d(F,x-3,-8)
 }
 if(b.outfit!=='silk sash'){
   l(K,3,-half+2,-1,half-1,-1);l(B,1,-half+2,-1,half-1,-1);r(Y,-3,-2,-1,0);d(K,-2,-1)
 }
}
function scarf(g,b){
 const {fill,p,l}=g
 const x=b.lean,u=b.fly?x+21:x+13+b.posture
 const y=b.fly?-14:-10+b.bounce
 fill(b.scarf,x+2,-13,x+7,-13,u,y-2,u-2,y,u,y+2,x+8,-11)
 l(b.trim,1,x+5,-13,u-3,y-2)
 fill(b.scarf,x-6,-14,x+4,-14,x+4,-12,x-4,-10,x-6,-11)
 l(b.trim,1,x-5,-12,x+2,-13)
}
function arm(g,b,side){
 const {l,stroke,e,oval,r,d}=g
 const near=side===1,robot=b.actor==='robot',frog=b.actor==='toad'
 const [shadow,body,light,high]=b.ink
 const [deep,cloth,lit]=b.cloth
 const [hx,hy]=b.hands[side]
 const x=b.lean+(near?4:-4),y=-10
 const [u,v]=b.fly?(near?[x+2,-3+b.posture]:[-17,-8+b.posture]):near?[x+1,-5+b.posture]:[x-6,-6]
 const wear=near?cloth:deep
 if(robot){
   stroke(S,3,x,y,u,v,hx,hy)
   oval(near?body:shadow,x,y,3.5);e(near?light:body,x-1,y-1,1.9)
   oval(S,u,v,2.45);e(light,u-1,v-1,1)
   l(near?body:shadow,3,u-1,v,hx+1,hy)
   l(near?light:body,1,u-2,v-1,hx+1,hy-1)
 }else{
   stroke(wear,4,x,y,u,v)
   l(near?lit:cloth,2,x-1,y-1,u-1,v-1)
   stroke(near?body:shadow,3,u,v,hx,hy)
   l(near?light:body,1,u,v-1,hx,hy-1)
   oval(wear,x,y,2.9);l(near?lit:cloth,1,x-2,y-1,x,y-2)
   if(frog){d(high,u-1,v-1);d(shadow,u-2,v)}
 }
}
function glove(g,b,side){
 const [x,y]=b.hands[side],[shadow,base,light,shine]=b.ink
 const {oval,e,r,l,d,mark}=g
 if(b.actor==='robot'){
   oval(S,x,y,2.3)
   l(light,1,x-1,y+1,x-1,y-1,x+1,y-1);r(base,x,y+1,x+2,y+1);d(F,x-1,y-1)
 }else if(b.actor==='fox'){
   oval(shadow,x,y,2.1,2.0);r(base,x-1,y-1,x+1,y);d(shine,x-1,y-1)
 }else{
   oval(base,x,y,2.1,1.6)
   e(light,x-2,y-.5,1.4);d(shine,x-1,y-1);d(K,x,y+1)
 }
 mark(side===0?'farGrip':'nearGrip',x,y)
}
export function character(surface,b){
 const g=surface.brush(1,b.cx,b.cy)
 if(b.fly)wings(surface,b,0)
 tail(g,b);legs(g,b);arm(g,b,0);torso(g,b);scarf(g,b)
 if(b.fly)wings(surface,b,1)
 held(surface,b)
 arm(g,b,1);glove(g,b,0);glove(g,b,1)
 face(surface,b)
 g.mark('hip',0,0)
 g.mark('neck',b.lean,-12)
}
