import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P} from './surface.mjs'

// A three-quarter turn to camera shows the far brow above the nose.
function eye(s,q,near){
 const [x,y]=near?q.a.eye:q.a.farEye
 const g=s.part('eye',x,y),[dark,mid,lit,glow]=q.ink
 const t=q.toad,horn=t==='spade',slit=t==='dune',long=t==='willow'
 const w=(near?4.25:3.2)+(slit?.5:long?-.5:0),h=long?4.5:slit?3.5:4
 const accent=long?O:horn?P:t==='moss'?G:Y
 g.oval(mid,0,0,w+1.7,h+1.7)
 g.e(lit,-.3,-.5,w+1,h+1)
 g.e(K,0,.2,w+.75,h+.75)
 g.e(accent,0,.25,w,h)
 g.e(F,-.5,0,w-.8,h-.45)
 if(slit){
   g.e(O,-.25,.5,w-.5,2.25)
   g.e(K,-.5,.4,w-1,1.25)
   g.hair(B,-w,.3,w-1,-.5)
 }else if(horn||t==='cinder'){
   g.e(accent,-.25,.5,w-.7,h-.75)
   g.e(K,-.9,.1,1.45,h-.5)
 }else{
   g.e(K,near?-.85:-1,.45,w*.65,h*.78)
   g.e(N,-1,1.6,w*.5,1)
   g.e(K,-1,.75,w*.54,1.4)
 }
 g.e(F,-1.5,-.95,1.05,.95);g.pin(I,.3,.5)
 if(horn||t==='cinder'){
   g.p(mid,-w-1,-h,w+1,-h-1,w+1,-h+1,-w,-1)
   g.l(K,1,-w-1,-.5,w+1,-h+1)
 }else if(slit){
   g.p(mid,-w-1,-h+1,w,-h-1,w,-h+2,-w,-h+1)
   g.l(K,1,-w,-h+2,w,-h+1)
 }
 g.hair(q.rim,-w-1,-h+1,-w,-h,-w+1,-h-1,0,-h-1.25)
}
export function head(s,q){
 const [x,y]=q.a.face,[dark,mid,lit,glow]=q.ink,t=q.toad
 const g=s.part('head',x,y),top=s.part('crest',x,y)
 const jaw=t==='dune'?F:t==='moss'?Y:glow
 eye(s,q,false)
 const puffs=(points)=>{
  for(const [u,v,r] of points){
    g.e(dark,u,v,r+.3);g.e(mid,u,v-.4,r)
    g.hair(lit,u-r*.6,v-.6,u,v-r*.85,u+.4,v-r*.85)
  }
 }
 if(t==='brook'){
   g.oval(mid,1,.5,11.5,8.5)
   g.oval(mid,-3,2,10,6.5)
   g.e(mid,1,.75,11.25,8.25);g.e(mid,-4,1,8,5)
   g.e(lit,-3,-.5,9.5,4.25);g.e(lit,6,1,5,4)
   g.e(dark,-2,4,10,4)
   g.e(jaw,-3,4,9.5,3.8)
   g.e(mid,-3,1.5,10,3);g.e(lit,-5,1,7.5,2.6)
   g.l(K,1,-12,3,-7,4,-1,4,4,2)
   g.hair(dark,-6,6,-2,6,1,5)
   g.e(P,6,2,2,1);g.pin(F,5,1.5);g.pin(F,6.5,1.5)
   puffs([[9,-2,1.5],[10,1,1],[7,5,1.6],[4,6,1]])
   g.pin(dark,-9,1);g.pin(dark,-6,.5)
   g.hair(q.rim,-12,0,-11,-1,-8,-1)
 }else if(t==='dune'){
   g.fill(dark,-14,0,-10,-3,3,-7,9,-6,13,-2,14,4,10,8,-3,9,-11,7,-14,4)
   g.p(mid,-14,0,-10,-3,5,-6,10,-4,12,2,8,5,-10,6,-14,4)
   g.p(lit,-13,0,-9,-2,1,-3,8,-3,7,0,-1,2,-12,2)
   g.p(jaw,-13,4,-6,5,8,3,6,6,1,8,-7,7,-12,6)
   g.l(K,1,-13,3,-10,4,-5,4,2,3,5,3)
   g.hair(B,-10,6,-4,6,2,5)
   g.e(dark,-11,1,.9,.6);g.e(dark,-8,1,.8,.6)
   puffs([[6,-4,2.5],[10,-3,2],[7,-.5,1.2],[10,1,2.5],[7,4,1.75],[12,4,1],[9,6,1.2]])
   g.hair(q.rim,-14,.5,-12,-1,-9,-2)
   g.hair(glow,-2,1,1,1)
 }else if(t==='willow'){
   g.fill(mid,-13,1,-9,-3,0,-6,9,-5,11,-1,9,5,4,8,-5,8,-11,5)
   g.e(lit,-2,1,9,5)
   g.p(glow,-12,2,-5,4,4,2,7,3,4,7,-5,7,-11,4)
   g.p(dark,-12,0,3,-2,8,-4,11,-2,8,0,5,2,-11,2)
   g.p(lit,-12,0,-3,-1,2,1,-4,3,-12,2)
   g.l(K,1,-12,2,-6,3,1,3,5,1)
   g.e(K,-2,4,3.5,1.5);g.e(R,-2.5,4.8,2.25,.8)
   g.pin(dark,-9,.5);g.hair(glow,-12,.25,-8,-1,-5,-1)
   g.e(O,7,2,1.9,1)
   for(const [u,v] of [[9,-2],[6,0],[5,4],[-7,1]])g.pin(Y,u,v)
   top.fill(mid,6,-4,10,-7,14,-7,11,-4,8,-3)
   top.hair(q.rim,8,-5,10,-6,13,-7)
 }else if(t==='spade'){
   top.fill(mid,-11,-3,-11,-12,-5,-7,-3,-3,0,-7,7,-12,8,-5,13,-3,9,2,-8,2)
   top.p(lit,-10,-4,-10,-10,-7,-6,-6,-4)
   top.p(lit,1,-6,6,-10,5,-4)
   g.fill(mid,-13,2,-10,-3,-2,-6,8,-5,13,-2,12,4,7,8,-6,8,-13,5)
   g.p(dark,6,-5,12,-2,9,2,12,4,6,7,3,3)
   g.p(lit,-13,2,-10,-1,1,-2,6,1,2,2,-12,4)
   g.p(jaw,-12,4,-2,3,7,4,5,6,0,7,-8,6)
   g.l(K,1,-12,4,-5,3,1,3,5,4)
   g.hair(dark,-10,1,-9,1,-9,2);g.pin(dark,-6,1)
   g.hair(q.rim,-12,1,-10,-1,-7,-1)
   g.p(lit,6,-4,12,-2,7,-1,9,1,6,1);g.pin(glow,9,3)
   g.hair(dark,0,5,2,5,4,6)
 }else if(t==='moss'){
   g.oval(dark,0,1,13,9);g.e(mid,-1,0,12,8)
   g.e(lit,-3,1,10,5)
   g.e(jaw,-3,5.25,8.5,3.5)
   g.e(K,-3,3.5,8.75,2.25)
   g.e(lit,-3,2,9.5,2.5)
   g.e(R,-4,5,4,.75)
   g.pin(dark,-10,1);g.pin(dark,-7,1)
   for(const [a,b,d] of [[6,-4,3],[9,-4,2.5],[12,-2,2],[11,1,3.25],[7,1,3],[12,4,1.5],[9,5,2.25],[6,6,2.5],[4,8,1.25]]){
     top.oval(dark,a,b,d);top.e(mid,a,b-.5,d*.9);top.e(lit,a-.5,b-1,d*.52)
   }
   g.hair(q.rim,-12,.5,-11,-.5,-9,-1)
 }else{
   top.fill(dark,4,-5,9,-8,14,-8,11,-4,15,-4,13,0,10,2,14,3,11,6,6,7,4,4)
   top.p(lit,6,-4,11,-7,8,-2,13,-3,9,0,12,3,7,3)
   g.fill(mid,-14,1,-8,-3,0,-5,7,-4,9,0,6,6,2,8,-6,7,-13,4)
   g.p(lit,-13,1,-7,-2,4,-1,7,1,1,3,-12,3)
   g.p(jaw,-12,3,-4,5,5,3,4,6,-2,7,-7,6)
   g.l(K,1,-12,3,-4,4,3,2)
   g.e(dark,6,1,2,3);g.e(O,6,1,1.5,2.5);g.e(Y,5.5,0,.8,1.25)
   g.pin(K,-10,1);g.hair(q.rim,-12,.5,-8,-1,-5,-1)
 }
 eye(s,q,true)
}
