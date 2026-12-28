import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P} from '../varcast/surface.mjs'
function ear(s,b,near){
 const a=b.a,[x,y]=a.face,[u,v]=near?a.nearEar:a.farEar
 const [deep,base,lit,hi]=b.ink
 const g=s.part('antenna')
 const start=[x+(near?3:-4),y-4],c=near?lit:base
 if(b.rabbit==='willow'){
   if(near){
    g.fill(deep,x,y-6,x+6,y-9,x+11,y-8,x+14,y-4,u+1,v-5,u+3,v-1,u+1,v+3,u-4,v+3,u-7,v,x+8,y-2,x+4,y)
    g.p(base,x+2,y-6,x+7,y-8,x+11,y-6,u,v+1,u-3,v+2,u-5,v-2,x+8,y-3,x+6,y-3)
    g.l(lit,2,x+4,y-6,x+8,y-6,x+10,y-4,u-3,v-1)
    g.l(hi,1,x+4,y-7,x+8,y-7,x+10,y-5)
    g.p(P,u-2,v-7,u+1,v-1,u,v+1,u-2,v)
    g.l(F,1,u-5,v,u-3,v+2,u,v+2)
   }else{
    g.fill(deep,x-2,y-5,x-8,y-8,x-12,y-5,u-3,v,u,v+2,x-6,y+2)
    g.l(lit,2,x-8,y-6,x-11,y-3,u-2,v)
   }
   return
 }
 if(b.rabbit==='patch'&&near){
   g.fill(deep,x+1,y-4,x+4,y-11,x+9,y-12,x+14,y-10,u,v-4,u+1,v-1,u-3,v+1,x+12,y-5,x+9,y-6,x+6,y-2)
   g.p(lit,x+3,y-6,x+6,y-10,x+10,y-11,x+14,y-9,u-1,v-1,u-3,v,x+11,y-7,x+8,y-8,x+5,y-4)
   g.l(F,1,x+5,y-9,x+9,y-11,x+13,y-9)
   g.l(P,2,x+6,y-6,x+9,y-8,x+12,y-7,u-2,v-1)
   return
 }
 if(b.rabbit==='angora'){
   g.stroke(deep,4,...start,u-2,v+2,u,v)
   g.oval(c,u,v,2.5,2.2)
   g.l(c,3,...start,u,v)
   g.l(P,2,start[0],start[1]-1,u,v);g.l(F,1,u-2,v-1,u+1,v-1)
   return
 }
 if(b.rabbit==='snowshoe'){
   g.stroke(deep,5,...start,u,v+1);g.e(hi,u,v+1,3.1,3.1)
   g.l(lit,3,...start,u,v+1);g.l(P,2,start[0],start[1],u,v+2)
   g.l(F,1,u-1,v,u+1,v)
   return
 }
 const dx=u-start[0],dy=v-start[1],length=Math.hypot(dx,dy)
 const p=-dy/length,q=dx/length
 const wide=b.rabbit==='jack'?2.2:2.9
 function pos(t,z){return [start[0]+dx*t+p*z,start[1]+dy*t+q*z]}
 g.fill(deep,...pos(0,-1),...pos(.43,-wide),...pos(.82,-wide+.25),...pos(1,-1.3),u,v,...pos(.95,1.2),...pos(.7,wide),...pos(.28,wide-1),...pos(0,1))
 g.p(c,...pos(0,0),...pos(.45,-wide+1),...pos(.85,-wide+1),...pos(.96,0),...pos(.75,wide-1),...pos(.28,wide-1))
 g.l(near?P:B,2,...pos(.05,.2),...pos(.65,-.1),...pos(.82,-.8))
 g.hair(F,...pos(.2,-wide+1),...pos(.6,-wide+1),...pos(.87,-wide+1.5))
 if(b.rabbit==='jack')g.p(K,...pos(.76,-1.6),...pos(1,-1),u,v,...pos(.9,1.3),...pos(.71,2))
}
function eye(s,b){
 const [x,y]=b.a.eye,g=s.part('eye',x,y),wide=b.rabbit==='jack'?2.5:3.1
 g.oval(F,0,0,wide+.4,3.8)
 g.e(b.color==='blue'?O:A,-.4,.3,wide,3.3)
 g.e(K,-.8,.35,wide-.7,2.65)
 g.e(F,-1.5,-1.5,1.1,1.25);g.pin(F,.2,.5);g.hair(I,-1,2,0,2,1,1)
 if(b.rabbit==='jack')g.l(K,1,-4,-4,-2,-3,2,-5)
 else g.hair(K,-3,-4,-1,-5,1,-5)
}
export function face(s,b){
 const [x,y]=b.a.face,[nx]=b.a.nose,u=nx-x,kind=b.rabbit
 const g=s.part('head',x,y),[deep,base,lit,hi]=b.ink
 const jack=kind==='jack',fluff=kind==='angora',wintry=kind==='snowshoe'
 ear(s,b,false)
 if(kind!=='willow')ear(s,b,true)
 g.oval(deep,0,0,jack?9.5:fluff?11:10,wintry?8.8:8)
 g.e(base,-1,-1,9.2,7.5);g.e(lit,-3,-3,6.4,5)
 g.p(hi,-8,-4,-5,-7,1,-7,-2,-6,-5,-5)
 if(fluff){
  for(const [i,j,r] of [[-5,-7,3],[0,-8,3.4],[5,-7,3],[8,-5,3],[10,-2,3],[10,3,3.5],[6,6,3]]){
   g.oval(base,i,j,r);g.e(lit,i-1,j-.6,r-.7)
  }
  g.e(base,4,-1,6,7);g.e(lit,2,-3,5,5)
  g.l(hi,1,-6,-8,-4,-9,-2,-8,0,-10,2,-9)
 }else if(kind==='patch'){
  g.p(F,-8,-5,-3,-7,0,-5,-2,-1,0,2,-2,5,-7,4,-9,0)
  g.e(deep,-3,-.4,4.6,5.6);g.e(lit,4,0,3,3)
  g.l(hi,1,1,-6,5,-5,7,-3)
 }else if(wintry){
  g.p(I,-9,-4,-6,-6,-3,-4,0,-5,4,-6,8,-4,5,-3,4,1,9,3,5,6,-5,6)
  g.e(F,-4,1,5,5);g.p(F,2,-1,5,-1,8,2,9,5,5,7,0,6)
 }else if(jack){
  g.p(deep,-9,-3,-5,-4,3,-6,7,-4,0,-2,-8,1)
  g.l(hi,1,-8,-5,-4,-7,1,-7);g.hair(hi,1,-1,6,-3)
 }else{
  g.p(base,1,-6,6,-6,10,-1,8,0,11,3,8,4,9,6,3,6,1,4)
  g.p(lit,2,-4,7,-4,9,-1,4,-2)
 }
 g.fill(F,u,2,u+3,0,-5,1,-1,4,4,3,8,1,7,4,9,4,5,7,0,8,-7,7,u,4)
 if(fluff){
  g.oval(F,6,4,3.7,3);g.e(I,5,5,3,2.5);g.e(F,3,4,4,3)
  g.e(lit,8,1,2.5,1.9);g.hair(hi,6,0,8,-1,9,0)
 }
 g.p(wintry?I:Y,u+2,5,-6,5,-3,4,1,5,5,4,2,7,-5,7)
 g.l(B,1,u+1,3,u+3,4,-6,4)
 g.r(K,u+1,4,u+4,6);g.r(F,u+2,4,u+3,6);g.hair(S,u+2.5,4,u+2.5,6)
 g.oval(P,u,2,1.3,1);g.pin(F,u-.5,1.5)
 if(kind!=='jack'){g.e(P,0,2,1.9,1.25);g.pin(F,-.5,1.5)}
 for(const [a,d] of [[0,2],[2,4],[3,6]])g.hair(wintry?A:deep,-1,3,5+a,d)
 g.hair(K,u+4,3,u-3,1);g.hair(B,u+4,4,u-3,5)
 eye(s,b)
 if(kind==='willow')ear(s,b,true)
 if(kind==='courier'){
  g.l(B,2,0,-6,5,-4,8,0)
  g.oval(N,5,-2,3.3);g.e(Y,5,-2,2.5);g.e(A,5,-2,1.7);g.d(I,4,-3)
 }
 if(kind==='jack'){g.l(B,1,-1,5,4,4,7,1);g.l(hi,1,1,1,6,0)}
}
