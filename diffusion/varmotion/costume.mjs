import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P} from './surface.mjs'
const mid=(a,b,t=.5)=>a.map((q,j)=>Math.round(q+(b[j]-q)*t))
function segment(g,start,end,width,fill,top,shadow){
 const [x,y]=start,[u,v]=end,ls=Math.max(1,Math.hypot(u-x,v-y))
 const dy=(v-y)/ls,dx=(u-x)/ls
 const flip=(dx-dy>0?-1:1)
 const tx=Math.round(-dy*flip*(width-2)*.45),ty=Math.round(dx*flip*(width-2)*.45)
 g.stroke(fill,width,x,y,u,v)
 g.l(shadow,1,x-tx,y-ty,u-tx,v-ty)
 g.l(top,1,x+tx,y+ty,u+tx,v+ty)
}
function band(g,p,q,t,width,color){
 const [x,y]=mid(p,q,t)
 const d=Math.max(1,Math.hypot(p[0]-q[0],p[1]-q[1]))
 const dx=Math.round((q[1]-p[1])*width*.5/d),dy=Math.round((p[0]-q[0])*width*.5/d)
 g.l(color,1,x-dx,y-dy,x+dx,y+dy)
}
export function tail(s,b){
 const {design,fx,fy,n,h,v,dark,base,lit,hi,accent,j}=b
 if(b.sleep)return
 if(design==='starling'){
  const g=s.part('cape')
  const u=fx+5,y=n+1,dx=25+j%3*2,k=y+9+Math.round(Math.cos(j*2)*6)
  g.fill(dark,u,y,u+10,y+2,u+17,y+1,u+dx,k-3,u+dx-5,k-3,u+dx-1,k+3,u+12,k+1,h+2,v+4,h-1,v)
  g.p(base,u+2,y+1,u+10,y+3,u+17,y+2,u+dx-3,k-4,u+14,k-1,u+7,k)
  g.l(lit,1,u+3,y+1,u+11,y+3,u+17,y+2,u+dx-5,k-5)
  g.hair(Y,u+5,y+4,u+12,k,u+dx-4,k+2)
  g.sparkle(hi,u+15,y+4)
 }else if(design==='ridge'){
  const g=s.part('hood')
  g.oval(dark,fx+4,n-3,7.8,6.2);g.e(base,fx+5,n-4,6.2,4)
  g.hair(lit,fx+8,n-8,fx+10,n-6,fx+11,n-2)
  const u=fx+8,y=n-1,y2=y-4+(j%4)*2
  const t=s.part('scarf')
  t.fill(B,u,y,u+4,y-1,u+11,y2,u+15,y2-1,u+14,y2+2,u+18,y2+3,u+9,y2+4,u+4,y+3,u,y+2)
  t.p(accent,u,y,u+5,y,u+10,y2+1,u+14,y2,u+12,y2+2,u+15,y2+3,u+8,y2+2,u+2,y+2)
  t.hair(F,u+5,y,u+10,y2+1,u+13,y2)
 }else if(design==='orbit'){
  const g=s.part('gear')
  const x=h+5,y=v-7
  g.fill(N,x-2,y-4,x+4,y-4,x+7,y-1,x+6,y+5,x,y+7)
  g.r(S,x+1,y-2,x+4,y+5);g.r(I,x+1,y-4,x+4,y-3)
  for(let i=0;i<3;i++)g.r(i===1?C:base,x+2,y+i*2,x+5,y+i*2)
 }
}
export function body(s,b){
 const {design,a,fx,fy,h,v,m,n,dark,base,lit,hi,accent,j}=b
 const g=s.part('torso')
 if(b.sleep){
   g.stroke(dark,10,fx+2,n-3,h,v-2);g.l(base,7,fx+3,n-4,h,v-4)
   g.l(lit,2,fx+4,n-6,h-2,v-7)
   return
 }
 const w={ridge:7,starling:6,relay:5,orbit:7}[design],w2=design==='relay'?4:6
 g.stroke(N,6,fx,n-3,m,n+2,h,v)
 g.fill(dark,m-w,n+1,m-3,n-2,m+3,n-2,m+w,n+1,h+w2,v-2,h+5,v+2,h-5,v+2,h-w2,v)
 g.p(base,m-w+1,n+1,m-3,n-1,m+4,n-1,m+w-1,n+2,h+4,v-1,h-4,v,h-w2+1,v-1)
 g.l(lit,1,m-w+1,n+2,h-w2+1,v-2,h-1,v-2)
 const seam=s.part('trim')
 if(design==='ridge'){
  g.oval(base,m-2,n+3,5,4);g.e(lit,m-3,n+2,3.6,2.7)
  g.l(hi,1,m-4,n+1,m-1,n+1)
  for(const t of [.33,.66]){
   const [x,y]=mid([m,n+1],[h,v],t)
   seam.hair(dark,x-4,y,x-1,y+1,x+4,y)
  }
  seam.hair(F,m-2,n,h-2,v)
  seam.d(Y,h,v-2)
 }else if(design==='relay'){
  seam.p(F,m-5,n+2,m-4,n,m+2,n+3,h+3,v,h+1,v,m-2,n+5)
  seam.l(accent,1,m-4,n+3,h,v);seam.pin(Y,m-2,n+2)
  seam.r(K,h-5,v,h+5,v+2);seam.r(lit,h-4,v,h+4,v)
 }else if(design==='starling'){
  seam.p(F,m-5,n,m+1,n,m-1,n+4,h-2,v-1)
  seam.l(Y,1,m+3,n+1,h-1,v,h+5,v)
  const rise=b.bike||b.ride?5:0
  seam.fill(dark,h+1,v-2,h+6,v-2,h+11,v+5-rise,h+6,v+3-rise,h+7,v+6-rise,h+2,v+3-rise)
  seam.p(lit,h+2,v,h+5,v-1,h+8,v+3-rise,h+4,v+1-rise/2)
  seam.d(Y,h+1,v-2)
 }else{
  g.fill(S,m-5,n+1,m+3,n,m+6,n+3,h+3,v,h-3,v)
  g.p(lit,m-4,n+1,m+2,n+1,m+4,n+3,h+2,v-1,h-2,v-1)
  seam.oval(N,m,n+3,2.5);seam.e(C,m,n+3,1.9);seam.e(F,m-.5,n+2.5,.9)
  seam.hair(I,m+3,n+3,h+3,v-1)
 }
 const belt=s.part('belt',h,v)
 belt.l(K,2,-5,0,2,1,5,0);belt.hair(design==='ridge'?lit:Y,-5,0,1,1,5,0)
 belt.r(N,-2,0,0,1);belt.pin(Y,-1,.5)
}
export function collar(s,b){
 const {fx,n,design,dark,lit,accent,hi}=b
 const c=s.part('collar',fx,n)
 if(b.sleep){
   c.stroke(dark,2,3,-1,6,1,9,0);c.hair(hi,4,-1,6,0,8,-1)
 }else if(design==='ridge'){
  c.fill(I,-7,-2,-3,-1,2,-1,7,-2,8,0,5,2,-1,2,-6,1)
  for(let x=-6;x<7;x+=3)c.e(F,x,-.3,1.9,1.2)
  c.oval(accent,5,1,1.2);c.pin(Y,4.5,.5)
 }else if(design==='relay'){
  c.stroke(dark,1,-5,0,-1,1,5,0);c.hair(hi,-5,0,-1,1,5,0)
 }else if(design==='starling'){
  c.fill(dark,-6,-2,-4,0,0,1,5,-1,7,-3,7,0,3,2,-1,3)
  c.l(Y,1,-5,0,0,2,5,0);c.oval(accent,1,2,1.3);c.pin(F,1,1.5)
 }else{
  c.fill(N,-7,-1,0,0,7,-2,6,1,-1,2,-6,1);c.l(I,1,-6,0,0,1,6,-1)
  for(const x of [-4,3])c.d(lit,x,1)
 }
}
export function limb(s,b,side){
 const {a,design,dark,base,lit,hi,accent}=b
 const near=side==='near',p=a[side+'Shoulder'],q=a[side+'Elbow'],u=a[side+'Grip']
 const g=s.part(side+'Arm'),warm=design==='ridge',mech=design==='orbit'
 const c=near?base:dark,l=near?lit:base
 segment(g,p,q,warm?5:4,c,l,dark)
 segment(g,q,u,warm?5:mech?3:4,mech?N:near?base:dark,mech?I:l,mech?S:dark)
 if(mech){
   for(const [k,r] of [[p,3.5],[q,2.6]]){
    g.oval(N,...k,r);g.e(l,...k,r-1);g.e(S,...k,r-2);g.pin(F,k[0]-.5,k[1]-.5)
   }
 }else{
   if(warm){
    g.e(c,...q,2.8);g.l(l,1,q[0]-2,q[1],q[0]-1,q[1]-2)
    band(g,p,q,.5,4,dark);band(g,q,u,.35,4,dark)
   }else if(design==='starling'){
    g.oval(c,...p,2.8);g.l(Y,1,p[0]-2,p[1]-1,p[0],p[1]-2,p[0]+2,p[1]-1)
    band(g,p,q,.6,3,accent)
   }else{
    band(g,p,q,.55,4,F);band(g,p,q,.72,3,accent)
   }
   band(g,q,u,.73,4,near?hi:l)
 }
}
export function hand(s,b,side){
 const {a,design,dark,base,lit,hi,accent,bike,sleep}=b
 const [x,y]=a[side+'Grip'],g=s.part(side+'Hand',x,y)
 const c=side==='near'?hi:lit
 if(design==='orbit'){
  g.fill(S,-3,-1,-2,-2,2,-2,3,0,2,2,-2,2,-3,1)
  g.r(I,-2,-1,1,0);g.d(Y,1,-1);g.l(K,1,-2,1,0,1,1,0)
 }else{
  g.oval(design==='ridge'?dark:base,0,0,2.8,2.4);g.e(c,-.5,-.5,2.3,1.8)
  g.e(base,1,1,1.6,1);g.hair(dark,-2,.25,0,.5,1,0)
  if(bike)g.l(S,1,-3,1,0,1,2,0)
  if(!bike&&!sleep&&design==='ridge')g.e(lit,2,-1,1.5,1.3)
  g.pin(F,-1,-1)
 }
}
export function leg(s,b,side){
 const {a,h,v,design,dark,base,lit,hi,accent,sleep}=b
 const near=side==='near',p=sleep?[h,v]:[h+(near?3:-3),v],q=a[side+'Knee'],[x,y]=a[side+'Foot']
 const g=s.part(side+'Leg')
 const c=near?(design==='starling'?dark:S):K,trim=near?base:S
 const w=design==='ridge'?6:design==='orbit'?4:5
 segment(g,p,q,w,c,trim,K);segment(g,q,[x,y-1],w-1,near?dark:S,trim,K)
 if(design==='orbit'){
   g.oval(S,...q,3.4);g.e(lit,...q,2.3);g.e(N,...q,1.5);g.pin(I,q[0]-.5,q[1]-.5)
 }else if(design==='relay'){
   band(g,p,q,.55,w,I);band(g,q,[x,y],.45,3,accent)
 }else if(design==='starling'){
   band(g,q,[x,y],.45,3,Y);band(g,p,q,.4,4,base)
 }else{
   g.e(c,...q,3);g.hair(trim,q[0]-2,q[1]-2,q[0]+2,q[1]-2)
 }
 band(g,q,[x,y],.66,4,near?lit:base)
}
export function shoe(s,b,side){
 const [x,y]=b.a[side+'Foot'],g=s.part(side+'Foot',x,y)
 const {design,action,base,dark,lit,hi,accent}=b
 const flip=b.ride&&side==='near'?1:-1
 const c=side==='near'?base:dark,top=side==='near'?hi:lit
 if(action==='surfing'||b.sleep){
   g.oval(c,flip,0,4,1.9)
   g.e(top,flip*2,-.4,2.8,1.45);g.hair(dark,flip*3,.5,flip*2,.5)
 }else{
   g.fill(c,flip*-2,-2,flip,-2,flip*3,-1,flip*5,0,flip*5,1,flip*-2,1)
   g.l(top,1,flip*4,0,flip*2,-1,flip,-1)
   g.hair(F,flip*4,1,flip*-2,1)
   if(design==='ridge')g.l(dark,1,-2,-2,2,-2)
   if(design==='starling')g.d(Y,flip*-1,-1)
   if(design==='orbit')g.r(I,-1,-2,1,0)
   g.pin(accent,flip*2,0)
 }
}
