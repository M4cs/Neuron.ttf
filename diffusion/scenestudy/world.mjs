import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P,stream} from '../designstudy/ink.mjs'
import {id} from './split.mjs'
const times={
 sunset:{sky:[V,U,P,O,Y],cloud:[R,P,F],far:B,edge:O,bank:V,shadow:S,tree:K,skyline:U,snow:F,water:[O,R,B,V,S],shine:Y},
 daylight:{sky:[N,A,C,I,F],cloud:[I,F,F],far:A,edge:C,bank:N,shadow:S,tree:N,skyline:C,snow:F,water:[C,A,N,A,N],shine:I},
 moonlight:{sky:[K,S,N,V,U],cloud:[S,V,U],far:V,edge:U,bank:S,shadow:N,tree:K,skyline:V,snow:I,water:[V,S,N,S,K],shine:C}
}
function bands(g,a,y,z) {
 for(let j=0;j<a.length;j++)g.r(a[j],0,Math.floor(y+(z-y)*j/a.length),95,Math.floor(y+(z-y)*(j+1)/a.length))
}
function pine(g,x,y,h,c) {
 g.l(c,1,x,y,x,y-h)
 for(const j of [0,.2,.44]){
   const k=Math.round(y-h+j*h),w=Math.round(h*(.16+j*.12))
   g.p(c,x,k,x-w,Math.min(y,k+Math.round(h*.48)),x,Math.min(y,k+Math.round(h*.4)),x+w,Math.min(y,k+Math.round(h*.48)))
 }
}
function flowers(g,t,x,y,r,random,night){
 const {int,pick}=random
 const petals=night?[V,U,P,I]:[B,R,P,F]
 g.e(petals[0],x,y,r*1.3,r*.8)
 for(let j=0;j<13;j++) {
   const a=x+int(-r,r),b=y+int(-Math.floor(r*.65),Math.floor(r*.55))
   g.e(b<y-2?petals[2]:pick([petals[1],petals[1],petals[2]]),a,b,int(2,4),int(1,3))
   if(j%2===0){g.l(petals[3],1,a-2,b-2,a,b-2);g.d(petals[3],a-1,b-1)}
 }
}
function cherry(g,b,t,rng) {
 const {int}=rng
 const x=int(82,91),y=b.horizon+7
 g.stroke(K,6,x+5,y,x-1,y-7,x+2,21,x-5,12,x-15,6)
 g.l(B,2,x+2,y-2,x-3,y-9,x,20,x-6,13)
 g.l(t.edge,1,x-4,y-9,x-1,19,x-7,13)
 g.stroke(K,3,x,22,x-11,18,x-17,8,x-36,7,x-45,-1)
 g.stroke(K,2,x,20,x+8,9,x+17,6)
 g.l(B,1,x-3,21,x-12,17,x-17,10,x-35,8)
 for(const [u,v,h] of [[-40,1,9],[-30,6,6],[-24,0,8],[-10,3,9],[-1,10,8],[10,6,9],[7,19,6],[-11,13,5]])
  flowers(g,t,x+u,v,h,rng,b.light==='moonlight')
 for(let i=0;i<21;i++){
  const u=int(1,94),v=int(5,b.horizon+12)
  g.d(i%3?P:F,u,v)
  if(i%4===0)g.d(U,u+1,v-1)
 }
}
export function world(s,b){
 const t=times[b.light],night=b.light==='moonlight'
 const rng=stream(b.seed,916),{int,pick}=rng
 const [sx,sy,sr]=b.sun,h=b.horizon
 const g=s.brush(id.sky),sol=s.brush(id.sun),a=s.brush(id.landscape),f=s.brush(id.foliage),m=s.brush(id.architecture),w=s.brush(id.water)
 bands(g,t.sky,0,h)
 if(night)for(let j=0;j<42;j++){
   const x=int(1,94),y=int(1,20)
   if(j%11===0)g.sparkle(I,x,y,1);else g.d(pick([I,C,U]),x,y)
 }
 sol.e(night?V:t.shine,sx,sy,sr+2)
 sol.e(night?I:F,sx,sy,sr)
 if(night){sol.e(S,sx+3,sy-2,sr-1);sol.d(F,sx-4,sy+2)}
 else {sol.r(t.shine,sx-sr,sy+3,sx+sr,sy+3);sol.r(t.edge,sx-sr,sy+5,sx+sr,sy+5)}
 for(let i=0;i<8;i++){
   const x=int(-4,89),y=int(2,h-6),u=int(6,22)
   if(Math.abs(x-sx)<sr&&Math.abs(y-sy)<sr)continue
   g.r(t.cloud[0],x,y,x+u,y);g.r(t.cloud[1],x+3,y-1,x+u-3,y-1)
   g.r(t.cloud[2],x+6,y-2,x+u-4,y-2)
   g.r(t.cloud[1],x+u+3,y,x+u+5,y)
 }
 if(b.setting==='mountains'){
   for(let j=-1;j<5;j++){
     const x=j*25+int(1,7),y=int(5,18),r=int(16,30)
     a.p(t.far,x-r,h,x-8,y+7,x-3,y+4,x,y,x+4,y+3,x+10,y+9,x+r,h)
     a.p(t.bank,x,y,x+4,y+3,x+10,y+9,x+r,h,x+2,h,x+4,y+12,x-1,y+7)
     a.p(t.snow,x-11,y+11,x,y,x+4,y+3,x+9,y+9,x+2,y+5,x+1,y+8,x-2,y+5,x-7,y+10,x-6,y+7)
     a.l(t.edge,1,x-13,y+13,x-7,y+9,x-8,y+13,x-4,y+9)
   }
 }else if(b.setting==='city'){
   for(let j=0;j<25;j++){
     const x=int(-6,92),y=int(5,h-4),width=int(4,13)
     m.r(t.far,x,y,x+width,h);m.r(t.bank,x+width-3,y+1,x+width,h)
     m.r(t.shadow,x+2,y-2,x+5,y)
     if(j%3===1)m.l(t.bank,1,x+4,y-2,x+4,y-7)
     for(let k=y+2;k<h-1;k+=4)for(let u=x+1;u<x+width-2;u+=3)if(int(0,3))m.r(night?Y:t.cloud[1],u,k,u+1,k+1)
   }
   m.l(t.shadow,2,0,h-6,14,h-7,26,h-4,70,h-7,95,h-10)
   for(const x of [8,26,68,89])m.r(t.shadow,x,h-14,x+2,h)
 }else if(b.setting==='sea cliffs'){
   a.p(t.bank,0,h-12,11,h-10,19,h-4,24,h,0,h)
   m.p(F,6,h-10,8,h-23,11,h-23,13,h-10);m.r(R,7,h-17,12,h-15)
   m.r(K,7,h-24,12,h-21);m.r(Y,8,h-23,11,h-22);m.p(R,6,h-24,10,h-27,13,h-24)
   m.r(K,6,h-11,14,h-10)
   a.p(t.far,66,h,80,h-14,85,h-13,89,h-20,95,h-18,95,h)
 }else{
   for(let j=0;j<21;j++)a.e(t.bank,j*5,h,8,int(3,8))
   for(let j=0;j<6;j++)flowers(f,t,int(0,94),h-5,int(3,6),rng,night)
 }
 if(b.setting==='mountains'||b.setting==='cherry grove'){
   for(let j=0;j<30;j++)pine(f,int(0,95),h+1,int(4,13),pick([t.bank,t.shadow]))
   if(b.setting==='mountains')for(const x of [2,6,88,93])pine(f,x,h+4,int(17,27),t.tree)
 }
 bands(w,t.water,h,64)
 for(let j=0;j<55;j++){
  const x=int(0,92),y=int(h,63)
  w.r(pick(t.water),x,y,x+int(1,8),y)
 }
 for(let y=h;y<64;y++){
  const width=Math.round((64-y)*.17)+1,x=sx+int(-3,3)
  if(y%4)w.r(y%3?t.shine:t.snow,x-width,y,x+width,y)
  w.r(t.shine,x-width-4,y,x-width-3,y)
 }
 if(b.setting==='cherry grove')cherry(f,b,t,rng)
 if(b.setting!=='city')for(let j=0;j<3;j++){
   const x=int(2,36),y=int(4,15)
   if(Math.abs(x-sx)<4)continue
   g.l(t.shadow,1,x-2,y-1,x,y,x+2,y-1)
 }
 if(b.fish) {
  const x=b.cx-3,y=b.cy+2,deck=s.brush(id.foreground)
  for(let i=0;i<3;i++){
   const u=x+i*16
   deck.r(K,u+1,y,u+5,62);deck.r(B,u+2,y,u+3,60)
   deck.r(t.edge,u+1,y,u+1,y+10)
   deck.r(K,u,y+6,u+6,y+7)
  }
  deck.r(K,x-3,y-1,95,y+4)
  deck.r(B,x-2,y,95,y+2);deck.r(O,x-2,y,95,y)
  for(let j=0;j<6;j++){const u=x+9*j;deck.r(K,u,y,u,y+2);deck.d(F,u+2,y+1)}
 }else{
  const y=b.horizonLine-2,r=s.brush(id.road)
  r.r(K,0,y-3,95,63);r.r(S,0,y-1,95,63)
  if(!b.bike){
    for(let x=0;x<96;x+=15)r.r(K,x,y-12,x+2,y-3)
    r.r(N,0,y-11,95,y-9);r.r(t.shine,0,y-11,95,y-11)
  }
  for(let i=0;i<15;i++){
    const x=int(0,93),v=int(y,63)
    r.r(pick([K,N,V]),x,v,x+int(2,16),v)
  }
  r.r(K,b.cx-37,y+2,b.cx+29,y+2)
  for(let x=-8;x<96;x+=32)r.r(b.rim,x,62,x+17,63)
 }
}
