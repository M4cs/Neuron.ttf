// Layered settings share one indexed palette. The lighting tables select
// discrete clusters, rather than applying a post-process to the scene.
import {W,H,K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P,stream} from './ink.mjs'
const times={
 sunset:{sky:[V,U,P,O,Y],star:F,halo:Y,sun:F,cloud:B,edge:O,water:[O,R,B,V,S],peak:U,bank:B,near:S,wood:[S,B,O,Y],lamp:Y},
 moonlight:{sky:[K,S,S,V,U],star:I,halo:U,sun:F,cloud:N,edge:V,water:[V,N,S,K],peak:N,bank:S,near:K,wood:[K,S,V,U],lamp:Y},
 daylight:{sky:[A,C,C,I,I],star:F,halo:I,sun:Y,cloud:I,edge:F,water:[C,A,A,N],peak:A,bank:N,near:S,wood:[S,B,R,Y],lamp:F},
 dawn:{sky:[N,A,C,P,Y],star:F,halo:O,sun:F,cloud:V,edge:P,water:[P,U,V,N],peak:U,bank:V,near:S,wood:[S,B,R,P],lamp:Y}
}
function bands(g,inks,top,bottom){
 const h=bottom-top+1
 for(let i=0;i<inks.length;i++){
   g.r(inks[i],0,top+Math.floor(i*h/inks.length),W-1,bottom)
 }
}
function sky(g,t,z,sun,night,roll){
 const {r,e,l,d,sparkle}=g,{int,pick,chance}=roll
 bands(g,t.sky,0,z)
 if(night||t===times.dawn){
  for(let i=0;i<(night?53:13);i++){
    const x=int(2,92),y=int(1,20)
    if(i<4&&night){sparkle(U,x,y);d(F,x,y)}
    else d(pick([I,F,U]),x,y)
  }
 }
 const [sx,sy,s]=sun
 e(t.halo,sx,sy,s+3)
 e(t.sun,sx,sy,s)
 if(night){
    if(chance(.42))e(S,sx+3,sy-2,s-.7)
    else {e(I,sx+2,sy-1,1.8);d(I,sx+3,sy+2);r(I,sx-2,sy+3,sx,sy+3)}
 }
 for(let i=0,n=int(3,6);i<n;i++){
   const y=int(3,z-10),x=int(-4,96),w=int(5,17)
   if(Math.abs(y-sy)<s-2&&Math.abs(x-sx)<10)continue
   const upper=night?S:t.cloud
   r(t.edge,x-w,y,x+w,y)
   const pieces=int(2,5)
   for(let j=0;j<pieces;j++){
     const u=int(-w+2,w-2),v=int(1,4)
     e(upper,x+u,y-1,v+2,v/2)
   }
   r(t.edge,x+w+2,y,x+w+4,y)
   if(!night&&chance())r(t.star,x+w-6,y,x+w-2,y)
 }
 // A few long rays keep warm sky bands legible between the tree branches.
 if(!night){
  for(let i=0;i<7;i++){
    const y=sy+int(1,10)
    if(y>=z)continue
    const x=sx+int(-9,9)
    r(chance()?t.sun:t.halo,x,y,x+int(3,12),y)
  }
 }
 if(chance(.7)){
  for(let j=0;j<int(2,4);j++){
   const x=int(6,45),y=int(5,21)
   if(Math.abs(x-sx)+Math.abs(y-sy)<s+2)continue
   l(t.near,1,x-2,y-1,x,y,x+2,y-1)
  }
 }
}
function ridge(g,t,light,h,roll,sharp=true){
 const {int,chance}=roll,{p,l}=g
 const high=sharp?int(7,14):int(3,7)
 let priorX=-4,priorY=h-int(3,high)
 while(priorX<102){
   const x=priorX+int(12,24),y=h-int(0,high-2)
   const top=priorX+int(6,10),v=Math.min(y,priorY)-int(2,sharp?6:3)
   p(t,priorX,priorY,top,v,x,y,x,h+1,priorX,h+1)
   if(sharp){
     p(light,priorX,priorY,top,v,top-4,v+5,top-3,v+5,priorX,priorY+3)
     if(chance(.64))l(I,1,top-2,v+1,top,v,top+1,v+1)
   }
   priorX=x;priorY=y
 }
}
function pine(g,x,y,h,body,lit){
 const {r,l}=g
 const w=Math.max(2,Math.round(h*.22))
 r(body,x,y-h,x,y)
 for(const q of [.32,.56,.84]){
   const v=y-Math.round(h*(1-q)),a=Math.round(q*w)
   g.p(body,x,v-h*.4,x-a,v,x-a+2,v,x-a,v+1,x+a,v+1)
   if(h>9)l(lit,1,x-a,v,x-a+1,v-2,x-Math.floor(a*.4),v-3)
 }
}
function hill(g,t,h,roll){
 for(let i=0;i<20;i++){
  const x=roll.int(-3,96)
  g.e(t.bank,x,h-1,roll.int(3,13),roll.int(2,5))
 }
}
function tower(g,t,x,h,size,lantern){
 const {r,p,l,d}=g
 const cap=h-size
 p(t.near,x-6,h,x-3,cap,x+3,cap,x+6,h)
 p(lantern?P:I,x-4,h,x-2,cap,x+1,cap,x+2,h)
 for(let y=h-5;y>cap+1;y-=7)r(R,x-3,y,x+3,y+2)
 r(K,x-5,cap,x+5,cap+1);r(K,x-3,cap-5,x+3,cap-1)
 r(Y,x-2,cap-4,x+2,cap-2);r(F,x-2,cap-4,x-1,cap-2)
 p(t.near,x-5,cap-5,x,cap-9,x+5,cap-5)
 r(K,x,cap-10,x,cap-8);d(t.edge,x+1,cap-10)
 l(t.near,2,x-9,h-1,x+10,h-1);r(t.near,x-8,h-3,x-1,h)
 d(t.lamp,x-3,h-3)
}
function cherryBank(g,t,h,roll){
 const {int,chance}=roll,{l,p,r,d}=g
 const x=int(7,16)
 if(chance(.54)){
   // Three layered tiled roofs and lantern windows.
   r(t.near,x-4,h-13,x+4,h)
   const levels=int(2,3)
   for(let i=0;i<levels;i++){
    const y=h-5-5*i,w=8-i
    r(t.near,x-2,y-5,x+2,y)
    r(t.lamp,x-2,y+1,x+2,y+2);d(t.near,x,y+1)
    p(t.near,x-w,y-2,x-w+2,y-1,x,y-5,x+w-2,y-1,x+w,y-2,x+w-2,y,x-w+2,y)
    l(t.edge,1,x-w+2,y-1,x-1,y-4)
   }
   r(t.near,x,h-5*levels-8,x,h-5*levels)
 }else{
  r(t.near,x-5,h-13,x-4,h);r(t.near,x+4,h-13,x+5,h)
  r(t.near,x-7,h-10,x+7,h-9)
  l(t.near,2,x-9,h-15,x-6,h-14,x+6,h-14,x+9,h-15)
  l(t.edge,1,x-6,h-15,x+5,h-15)
 }
 r(t.near,0,h-1,x+9,h)
}
function cabin(g,t,x,h,roll){
 const {r,p,l}=g
 r(t.near,x-7,h-6,x+7,h)
 p(t.near,x-9,h-6,x-2,h-13,x+4,h-13,x+10,h-6)
 l(I,1,x-8,h-6,x-2,h-12,x+4,h-12)
 r(t.near,x+3,h-14,x+4,h-9)
 r(t.lamp,x-4,h-5,x-2,h-3);r(t.lamp,x+2,h-5,x+4,h-3)
 for(let i=0;i<3;i++)g.e(t.peak,x+3-i,h-16-i*2,i+1,1)
}
function district(g,t,h,roll,night){
 const {r,l,p,d,e}=g,{int,chance,pick}=roll
 let x=-5
 while(x<98){
   const w=int(8,13),y=h-int(6,20)
   const wall=pick([t.bank,t.near,t.peak])
   r(wall,x,y,x+w,h)
   r(t.near,x+w-2,y,x+w-1,h)
   if(chance())p(t.near,x-1,y,x+w*.5,y-int(3,7),x+w+1,y)
   else{r(t.near,x-1,y-1,x+w+1,y);r(t.near,x+3,y-int(3,6),x+4,y)}
   for(let v=y+2;v<h-1;v+=4)for(let u=x+1;u<x+w-2;u+=3)r(chance(.54)?t.lamp:t.near,u,v,u+1,v+1)
   x+=w+int(0,3)
 }
 const cx=int(10,42)
 r(t.near,cx-4,h-23,cx+4,h);p(t.near,cx-6,h-22,cx,h-31,cx+6,h-22)
 r(t.near,cx,h-32,cx,h-27)
 e(night?Y:F,cx,h-18,3.1)
 l(B,1,cx-1,h-19,cx,h-18,cx+2,h-20)
 r(t.near,0,h-5,89,h);r(t.edge,0,h-6,89,h-6)
 for(let u=5;u<90;u+=15){
   e(t.bank,u,h,5,4)
   r(K,u-2,h-11,u-2,h-7);d(Y,u-2,h-12)
 }
}
function reflections(surface,g,t,h,sun,roll){
 const {r,d}=g,{int,chance,pick}=roll
 const [sx]=sun
 const incoming=surface.img
 bands(g,t.water,h+1,63)
 for(let y=h+1;y<64;y++){
   const delta=y-h
   for(let j=0;j<(delta<5?31:15);j++){
    const u=int(0,95),v=Math.max(0,h-delta-int(0,3))
    const shade=incoming[v*96+u]
    const draw=shade===K?S:shade
    if(delta<5||chance(.23))r(draw,u,y,u+int(1,3),y)
   }
   const n=delta<9?3:2
   for(let j=0;j<n;j++){
     const x=sx+int(-8,5),w=int(2,9)
     r(chance(.45)?t.sun:t.halo,x,y,x+w,y)
   }
   const x=int(1,87);r(pick(t.water),x,y,x+int(2,11),y)
 }
 for(let j=0;j<14;j++){
   const x=int(1,94),y=int(h+2,63)
   if(chance(.6))r(t.star,x,y,x+1,y)
 }
}
function blossom(g,roll,x,y,radius,night){
 const {e,d,r}=g,{int,pick,chance}=roll
 const dark=night?V:B,mid=night?U:R,lit=night?P:P,hi=night?I:F
 const yy=Math.floor(radius*.68)
 e(dark,x,y,radius,yy+1)
 for(let i=0;i<7;i++){
  const u=x+int(-radius,radius),v=y+int(-yy,yy)
  const a=int(2,5)
  e(v>y+2?dark:mid,u,v,a+1,a)
  e(lit,u-1,v-1,a,a-1)
  if(chance(.7))r(hi,u-2,v-2,u,v-2)
  d(hi,u+1,v);d(mid,u-2,v+1)
 }
}
function cherryTree(g,t,roll,deck,night){
 const {p,l,r,d,e}=g,{int,chance,pick}=roll
 const x=int(85,93),ym=int(2,7),reach=int(34,54)
 p(K,x-10,deck+3,x-4,deck-5,x-5,37,x-1,21,x-8,13,x-6,9,x+4,16,x+7,30,x+3,42,x+13,deck+2)
 p(B,x-6,deck-1,x-2,deck-9,x-3,38,x+1,23,x+4,28,x+1,39,x+2,deck+1)
 l(t.edge,1,x-5,deck-2,x-3,deck-7,x-4,37,x,24)
 l(K,5,x+1,30,x-8,17,x-20,ym+6,x-39,ym+1)
 l(B,2,x,23,x-9,15,x-21,ym+4,x-33,ym+1)
 l(K,3,x,24,x+2,8,x+9,3)
 l(K,2,x-14,ym+7,x-32,ym+8,x-39,ym+5)
 l(K,2,x-23,ym+5,x-27,ym,x-41,0)
 l(K,2,x-34,ym+2,reach,ym+1,reach-7,ym+7)
 l(K,2,x-1,33,x-8,27,x-12,19)
 for(let i=0;i<9;i++){
   const tx=reach+Math.round((x+6-reach)*i/8),ty=int(-3,ym+4)
   blossom(g,roll,tx,ty,int(5,9),night)
 }
 blossom(g,roll,x+1,15,6,night)
 blossom(g,roll,reach-3,ym+5,4,night)
 for(let i=0;i<int(12,24);i++){
  const u=int(5,94),v=int(6,42)
  d(P,u,v);if(chance(.4))d(F,u+1,v)
 }
 if(chance(.65)){
  const u=x-14,v=ym+int(10,16)
  l(K,1,u,ym+6,u,v);r(K,u-2,v,u+2,v+6)
  e(R,u,v+3,3,2.9);e(Y,u-1,v+2.5,1.5,2);d(F,u-1,v+2)
 }
}
function greenery(g,t,roll,x,y,w,h){
 const {l,e,d}=g,{int,chance,pick}=roll
 const leaf=t===times.moonlight?[K,N,A]:[N,L,G]
 e(leaf[0],x,y,w,h)
 for(let j=0;j<w+3;j++){
  const u=x+int(-w,w),v=y-int(0,h),z=int(1,4)
  l(pick(leaf),1,u,v,u+int(-z,z),v-z)
  if(chance(.12))d(Y,u,v-z)
 }
}
function jetty(g,t,roll,x,y,seated){
 const {p,r,l,e,d}=g,{int,chance}=roll
 const [outline,base,lit,shine]=t.wood
 // The two pilings and under-deck support enter the water.
 for(const u of [x+4,x+23]){
   r(K,u-2,y+2,u+3,63);r(outline,u-1,y+2,u+1,63)
   r(base,u-1,y+4,u,y+8);l(K,4,u+2,y+9,u+11,y+2)
 }
 p(K,x,y,94,y-1,95,y+7,x,y+5)
 r(outline,x+1,y+1,95,y+4);r(base,x+1,y+1,95,y+2)
 for(let i=x;i<96;i+=10){
   p(base,i,y-2,i+9,y-2,i+6,y,i-3,y)
   l(lit,1,i,y-2,i+8,y-2)
   l(outline,1,i+1,y-2,i-1,y);d(shine,i+2,y-1)
   d(K,i+4,y+2)
 }
 r(lit,x,y,95,y)
 // Tie-off post and rope, clear of the grip silhouette.
 if(!seated&&chance(.35)){
   r(K,89,y-10,94,y+2);r(base,90,y-9,92,y+1)
   r(shine,90,y-10,93,y-10);r(shine,88,y-6,94,y-5)
 }
}
function boat(g,t,roll,x,y){
 const {p,l,r}=g
 const h=roll.int(5,12)
 l(t.near,1,x,y,x,y-h)
 p(I,x-1,y-h+1,x-5,y-2,x-1,y-2)
 p(t.halo,x+1,y-h+3,x+4,y-2,x+1,y-2)
 p(K,x-7,y-1,x+6,y-1,x+4,y+1,x-4,y+1)
 r(t.edge,x-3,y-1,x+4,y-1)
}
export function setting(surface,row,b){
 const g=surface.brush(0),fg=surface.brush(3)
 const t=times[row.light],night=row.light==='moonlight',garden=row.setting==='cherry pond'
 const roll=stream(row.seed,1),{int,pick,chance}=roll
 const horizon=int(34,40)
 const sun=[garden?int(21,34):int(13,38),row.light==='daylight'?int(7,15):night?int(7,17):int(14,21),int(4,8)]
 const dep=stream(row.seed,2),near=stream(row.seed,3)
 sky(g,t,horizon,sun,night,roll)
 ridge(g,t.peak,t.halo,horizon,dep,true)
 ridge(g,t.bank,t.peak,horizon,dep,false)
 if(row.setting==='canal')district(g,t,horizon,dep,night)
 else if(row.setting==='harbor'){
   const x=dep.int(9,28)
   g.p(t.near,0,horizon-3,x,horizon-5,x+13,horizon,0,horizon)
   tower(g,t,x,horizon-2,dep.int(10,16),night||row.light==='sunset')
 }else{
   hill(g,t,horizon,dep)
   for(let i=0;i<21;i++)pine(g,dep.int(0,95),horizon,dep.int(4,garden?8:14),t.near,t.bank)
   if(garden)cherryBank(g,t,horizon,dep)
   else cabin(g,t,dep.int(9,35),horizon,dep)
 }
 reflections(surface,g,t,horizon,sun,roll)
 if(garden||row.setting==='pine lake'){
   for(let i=0;i<(garden?11:6);i++){
     const x=near.int(-3,94),y=near.int(horizon+2,63),w=near.int(2,5)
     g.e(N,x,y,w,1.3);g.r(night?A:L,x-w,y-1,x+w-2,y-1)
     if(near.chance(.47)){g.d(P,x-1,y-2);g.d(F,x,y-3);g.d(P,x+1,y-2)}
   }
   if(garden)cherryTree(fg,t,near,b.floor,night)
   else for(const x of [0,85,94])pine(fg,x,b.floor,near.int(30,55),K,N)
 }else if(row.setting==='harbor'){
   boat(g,t,dep,dep.int(17,42),horizon+dep.int(4,8))
   if(near.chance(.52))boat(g,t,dep,dep.int(47,68),horizon+4)
   const x=near.int(85,92)
   fg.r(K,x-2,0,x+2,b.floor);fg.r(B,x-1,0,x,b.floor)
   fg.l(K,1,x,2,x-12,8,x-24,10,x-36,8,x-48,2)
   for(let i=0;i<5;i++){
    const u=x-6-i*9,v=10-(i-2)**2
    fg.p(near.pick([R,O,I,Y]),u,v,u+4,v,u+1,v+5)
   }
 }else{
   const x=near.int(84,91)
   fg.r(K,x-1,9,x+1,b.floor+5);fg.r(t.near,x,15,x,b.floor)
   fg.l(K,3,x,10,x-2,7,x-9,7,x-11,9)
   fg.r(K,x-13,9,x-9,16);fg.e(Y,x-11,12,2,3);fg.d(F,x-11,11)
   fg.r(K,x-4,b.floor-6,x+3,b.floor)
 }
 if(b.pose!=='airborne')jetty(fg,t,near,b.cx-(b.pose==='standing'?16:5),b.floor,b.pose==='seated')
 greenery(fg,t,near,0,64,near.int(5,12),near.int(4,9))
 greenery(fg,t,near,92,64,near.int(6,14),near.int(3,10))
 return {sun:row.facing==='left'?sun:[95-sun[0],sun[1],sun[2]],horizon}
}
