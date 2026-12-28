import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P} from './surface.mjs'
function stud(g,x,y,c=I,r=1.6){
 g.oval(N,x,y,r);g.e(c,x,y,r-.45);g.pin(F,x-.4,y-.4)
}
function glass(g,x,y,r,c){
 g.oval(S,x,y,r);g.e(I,x-.3,y-.5,r-.7);g.e(K,x,y,r-1.45)
 g.e(N,x-.6,y+.1,r-2);g.e(c,x-1,y+.1,r-2.6)
 g.e(K,x-1,y+.4,Math.max(.6,r-4));g.e(F,x-2,y-1.4,1.3,1);g.pin(I,x-.4,y+1.6)
}
function antenna(a,x,y,u,v,c){
 a.stroke(N,1,x,y,u,v);a.hair(I,x-.5,y,u-.5,v)
 a.oval(c,u,v,1.65);a.pin(F,u-.5,v-.5)
}
function face(s,b){
 const [x,y]=b.a.face,g=s.part('head',x,y),e=s.part('eye',x,y),a=s.part('antenna',x,y)
 const [dark,base,lit,hi]=b.ink
 const c=b.lens
 switch(b.robot){
  case 'relay':{
   antenna(a,3,-6,7,-10.5,b.glint)
   g.fill(dark,-10,-6,-7,-9,6,-9,10,-5,10,5,6,8,-8,8,-11,5)
   g.p(lit,-10,-6,-7,-8,5,-8,7,-6,7,3,3,6,-9,6,-10,3)
   g.p(base,-9,-4,1,-4,5,-2,5,6,-7,6,-10,3)
   g.l(hi,1,-9,-6,-6,-8,3,-8);g.l(dark,1,-8,5,0,5)
   g.l(b.rim,1,-10,-5,-3,-5);g.l(b.glint,1,-6,6,-2,6)
   e.fill(K,-10,-3,-1,-3,1,-1,1,2,-1,3,-10,3)
   e.r(N,-10,-2,-2,1);e.r(K,-9,-1,-2,2)
   for(const a of [-9,-5]){
     e.r(c,a,-1,a+1,1);e.d(F,a,-1)
   }
   e.hair(I,-10,-3,-2,-3,0,-2);e.pin(F,-1,1)
   g.oval(S,6,0,4.2,5.1);g.e(lit,6,0,3.3,4.2);g.e(base,6,0,2.4,3.2)
   g.r(K,5,-1,6,1);g.d(Y,5,-1)
   break
  }
  case 'lens':{
   g.oval(base,0,0,10.8,10)
   g.e(lit,-1,-1,9.8,8.8);g.e(base,3,2,6.6,6.8)
   g.p(dark,-2,-8,4,-7,8,-4,9,2,7,7,0,8,3,1)
   g.p(lit,-3,-8,2,-8,6,-5,6,-3,1,-6,-3,-6)
   g.l(hi,1,-7,-6,-4,-8,1,-9,6,-7)
   g.l(b.rim,1,7,-5,9,-3,10,0)
   g.l(K,2,1,0,8,1);g.l(I,1,1,-1,8,0)
   g.oval(N,7,1,2.4,3.2);g.e(c,7,1,1.4,2)
   glass(e,-5,0,7.3,c);e.hair(b.rim,-10,-5,-8,-6,-5,-7)
   a.stroke(S,1,2,-8,6,-11,10,-10);a.oval(Y,10,-10,1.3);a.d(F,10,-11)
   break
  }
  case 'foundry':{
   a.oval(S,3,-9,3.5,3);a.r(O,1,-11,5,-9);a.l(Y,1,2,-11,4,-11)
   g.fill(dark,-12,-5,-9,-9,5,-9,12,-5,12,4,6,8,-6,8,-10,4)
   g.p(base,-11,-5,-8,-8,4,-8,10,-4,9,3,5,6,-8,5)
   g.p(lit,-10,-6,-7,-8,3,-8,8,-5,5,-4,-9,-4)
   g.r(K,-12,-5,7,-4);g.r(Y,-11,-6,4,-5)
   g.l(hi,1,-8,-8,3,-8);g.l(hi,1,-11,-6,-8,-6)
   e.fill(K,-10,-3,1,-3,1,0,-1,2,-9,2)
   e.r(N,-9,-2,-1,0);e.r(O,-9,-1,-2,0);e.r(F,-8,-1,-4,-1);e.d(Y,-2,-1)
   g.fill(S,-11,3,-9,2,-1,2,1,5,-2,8,-8,8)
   for(let j=0;j<4;j++)g.l(I,1,-9+2*j,4,-8+2*j,6)
   g.fill(lit,4,-3,10,-3,10,4,7,6,3,4)
   g.r(base,5,-2,9,2);g.l(K,1,5,1,9,1);g.l(K,1,5,-1,9,-1)
   break
  }
  case 'kestrel':{
   g.fill(dark,-12,-2,-7,-7,2,-10,13,-8,8,-5,15,-4,9,2,2,6,-8,8,-11,5)
   g.p(lit,-11,-2,-7,-6,2,-9,12,-8,5,-6,1,-5,-5,-4)
   g.p(base,-8,5,-3,1,6,-5,13,-4,7,1,0,4,-4,6)
   g.l(hi,1,-8,-5,-3,-7,4,-9);g.l(b.rim,1,5,-3,10,-4)
   g.l(c,1,4,2,9,-1,11,-3)
   e.fill(K,-11,-2,-3,-3,5,-6,0,-1,-8,3,-11,3)
   e.p(N,-11,-1,-2,-3,0,-3,-5,0,-10,2)
   e.l(c,2,-10,0,-6,-1,-2,-2);e.hair(F,-10,-1,-6,-2,-2,-3)
   g.l(lit,2,-10,5,-7,6,0,4);g.l(K,1,-7,5,-2,4)
   stud(g,4,0,b.glint,2.3)
   break
  }
  case 'survey':{
   antenna(a,6,-4,7,-11,R);a.l(I,1,5,-8,9,-8)
   g.fill(base,-10,-5,-6,-7,6,-7,10,-4,9,3,4,6,-9,5)
   g.p(lit,-9,-5,-6,-6,5,-6,7,-5,-4,-4)
   g.l(hi,1,-7,-6,4,-6);g.l(dark,2,4,-3,8,-3,8,2)
   g.oval(S,9,1,3,4);g.e(A,9,0,2,2.5)
   glass(e,-9,0,4.6,c);glass(e,1,0,5.9,c)
   g.r(S,-7,6,1,7);g.d(Y,-6,6);g.l(I,1,-4,6,-2,6)
   break
  }
  case 'kettle':{
   a.stroke(B,2,6,-4,7,-10);a.oval(Y,7,-10,2.7,1.3);a.l(K,1,6,-10,8,-10)
   g.oval(base,-1,-1,9.5,9);g.e(lit,-2,-2,8,7.5)
   g.p(dark,0,-9,5,-6,8,-3,10,4,7,7,-8,7,-10,4,-2,2)
   g.l(hi,1,-8,-5,-4,-8,0,-9)
   g.l(B,3,-10,5,8,5);g.l(Y,1,-10,4,9,4)
   for(let j=0;j<5;j++)g.pin(O,-8+4*j,6)
   glass(e,-6,0,4.9,c)
   g.oval(B,5,-1,4.5,4.6);g.e(Y,5,-1,3.5);g.e(F,5,-1,2.8)
   g.l(R,1,5,0,7,-2);g.pin(K,5,0)
   for(let j=0;j<4;j++)g.pin(B,3+j,-3)
   break
  }
 }
}
export function back(s,b){
 const [x,y]=b.a.neck,g=s.part('detail',x,y),[dark,base,lit,hi]=b.ink
 switch(b.robot){
 case 'relay':{
   g.fill(N,5,-4,11,-3,14,7,11,11,6,10)
   g.l(A,2,10,-1,12,6);g.l(I,1,10,-1,12,6)
   g.fill(R,2,1,9,-3,16,-1,24,-5+b.bend,21,0,25,1,17,3,8,1,3,4)
   g.l(O,1,5,0,10,-2,16,0,21,-3+b.bend);g.hair(Y,11,-2,16,-1)
   break
 }
 case 'lens':
   g.oval(S,9,4,4.2,7);g.e(lit,9,3,3,5);g.e(base,9,3,1.8,4)
   g.stroke(N,1,7,6,13,5,14,0,10,-2);g.hair(I,9,5,12,4,13,1,10,-2);break
 case 'foundry':
   g.fill(S,5,-5,15,-4,18,0,17,11,8,11,5,7)
   g.r(base,9,-2,15,8);g.r(lit,9,-2,15,0)
   for(let j=0;j<3;j++)g.l(K,1,11,2+2*j,15,2+2*j)
   g.stroke(S,2,14,-5,14,-9);g.l(I,1,13,-5,13,-9);g.d(O,14,-10);break
 case 'kestrel':
   g.fill(base,3,-2,15,-5,20,-8+b.bend,18,-3,9,4,18,2,14,6,5,8)
   g.l(lit,1,6,-2,14,-4,18,-6+b.bend);g.l(C,1,8,2,14,-2);break
 case 'survey':
   g.fill(N,6,-4,11,-4,13,6,9,9,6,6);g.r(O,8,-2,10,4)
   g.stroke(N,1,10,-3,13,-9);g.oval(C,14,-10,2,1.5);break
 case 'kettle':
   g.oval(B,9,4,5,7);g.e(O,10,3,3.3,6);g.l(Y,1,11,0,11,6)
   g.stroke(N,2,6,8,14,8,15,-2,11,-3,9,0);g.hair(I,15,5,15,-2,12,-3)
 }
}
export function torso(s,b){
 const [x,y]=b.a.hip,[u,v]=b.a.neck,[a,d]=b.a.face
 const [dark,base,lit,hi]=b.ink,g=s.part('torso'),h=s.part('neck')
 const w=b.bodyRadius
 g.oval(dark,x,y-2,w,4.5);g.l(base,1,x-5,y-1,x+3,y)
 g.stroke(N,w+1,x,y-3,u,v+3)
 g.l(S,2,u-3,v+1,x-3,y-1);g.l(I,1,u-2,v+2,x-2,y-2)
 g.fill(dark,u-w+2,v+1,u+w-2,v-1,u+w+1,v+4,x+3,y-3,x-5,y-3,u-w,v+5)
 g.p(base,u-w+2,v+2,u+w-2,v+1,u+w,v+4,x+2,y-5,x-5,y-4,u-w+1,v+5)
 g.l(lit,2,u-w+2,v+3,u-3,v+1,u+3,v+1)
 if(b.robot==='foundry'||b.robot==='relay'){
  g.r(S,u-4,v+3,u,v+6);g.l(b.robot==='foundry'?Y:C,1,u-3,v+4,u-1,v+4)
 }else stud(g,u-2,v+4,b.lens,2.5)
 h.stroke(S,4,u,v+1,a,d+3);h.l(lit,1,u-1,v,a-1,d+4)
 if(b.robot==='survey')for(let i=0;i<3;i++)h.l(I,1,u-2,v-2*i,u+1,v-2*i)
}
export function leg(s,b,k){
 const near=k==='near',g=s.part(k+'Leg'),f=s.part(k+'Foot')
 const [x,y]=b.a.hip,[u,v]=b.a[k+'Knee'],[a,d]=b.a[k+'Foot']
 const [dark,base,lit,hi]=b.ink
 const w=b.robot==='foundry'?6:b.robot==='lens'||b.robot==='survey'?3:4
 g.stroke(near?base:dark,w,x+(near?2:-3),y-1,u,v)
 g.stroke(N,w-1,u,v,a,d-2)
 g.l(near?lit:base,1,x,y-3,u,v-2)
 g.l(near?I:A,1,u-1,v+1,a-1,d-2)
 if(near){
  g.l(base,2,u+1,v+3,a+1,d-3)
  stud(g,x+1,y-2,lit,w*.5+1)
  stud(g,u,v,lit,w*.5+.6);g.pin(K,u,v)
  g.l(hi,1,u-1,v-2,u+1,v-2)
 }else g.e(N,u,v,2)
 f.fill(near?base:S,a-2,d-3,a+2,d-3,a+3,d+1,a-5,d+1,a-5,d-1)
 f.l(near?lit:N,1,a-4,d-1,a-1,d-2,a+1,d-2)
 f.l(N,1,a-4,d+1,a+2,d+1);f.pin(O,a-4,d)
}
export function arm(s,b,k){
 const near=k==='near',g=s.part(k+'Arm'),[dark,base,lit,hi]=b.ink
 const [x,y]=b.a[k+'Shoulder'],[u,v]=b.a[k+'Elbow'],[a,d]=b.a[k+'Grip']
 const w=b.robot==='foundry'?5:b.robot==='lens'||b.robot==='survey'?3:4
 g.stroke(near?base:dark,w,x,y,u,v)
 g.l(near?lit:base,1,x-1,y-1,u-1,v-1)
 g.stroke(N,w-1,u,v,a+1,d)
 g.l(near?lit:A,1,u,v-1,a+1,d-1)
 g.l(near?base:S,2,u-1,v,a+2,d+1)
 if(near){
  if(b.robot==='foundry'){
   g.fill(dark,x-4,y-3,x+3,y-4,x+5,y,x+3,y+4,x-4,y+3)
   g.r(lit,x-3,y-2,x+3,y+1);g.l(K,1,x-1,y-2,x-2,y+1)
  }else stud(g,x,y,lit,w*.65+1)
  stud(g,u,v,b.glint,w*.52+.8);g.e(K,u,v,1);g.pin(I,u-.5,v-.5)
  if(b.robot==='kestrel')g.fill(lit,u-1,v-2,u+6,v-3,u+2,v,u,v)
 }
}
export function hands(s,b){
 for(const side of ['far','near']){
  const [x,y]=b.a[side+'Grip'],g=s.part(side+'Hand',x,y)
  g.oval(S,0,0,2.6,2.05);g.e(N,-.3,-.3,2.3,1.9)
  g.l(I,1,-2,0,-2,-1,-1,-2,1,-2,2,-1)
  g.l(A,1,1,1,2,0);g.l(K,1,-1,0,-1,1)
  g.e(O,0,0,1.1,1);g.pin(Y,-.25,-.5);g.pin(I,-2,1)
 }
}
export {face}
