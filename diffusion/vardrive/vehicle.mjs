import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P} from './surface.mjs'
function carPart(s,q,k,x=0,y=0){return s.part(k,x+q.dx,y+q.ground)}

export function chassis(s,q){
 const [lo,mid,hi]=q.paintInk
 const g=carPart(s,q,'frame'),d=carPart(s,q,'dash'),c=carPart(s,q,'seat',q.seatX,q.seatY)
 g.fill(S,9,44,22,40,74,40,86,44,81,53,23,53,9,50)
 g.l(K,2,20,53,74,53)
 d.fill(S,18,36,23,32,29,33,34,39,30,43,14,43)
 d.hair(U,23,32,29,33,30,34)
 if(q.car==='buggy'){
   g.stroke(S,3,60,35,66,18,73,18,83,37)
   g.l(I,1,61,35,67,18,73,18,82,36)
   g.hair(Y,64,24,67,17,72,17)
   g.stroke(N,1,70,19,76,37)
 }
 if(q.car==='racer'){
   g.fill(lo,58,38,64,22,69,22,79,36,82,39)
   g.p(mid,64,25,68,23,77,36,66,33)
   g.l(q.rim,1,64,24,68,23,71,26)
 }
 c.fill(S,-13,16,-10,12,-4,10,-1,1,1,-1,5,-1,6,2,4,16)
 c.p(B,-5,13,-1,2,4,2,3,12)
 c.l(O,1,-4,13,-1,1,2,0,4,0)
 c.hair(q.rim,-2,3,-1,0,1,-.5,4,-.5)
 for(let j=3;j<11;j+=2)c.hair(S,0,j,3,j)
}
function screen(s,q){
 const {sx:x,sy:y,baseX:u,baseY:v}=q
 const g=carPart(s,q,'windshield'),f=carPart(s,q,'windshieldFrame')
 const wide=q.car==='tourer'?4:4.75
 const c=q.car==='tourer'?Y:q.car==='racer'?q.paintInk[1]:q.light==='moonlight'?U:I
 f.fill(N,x-wide,y,x,y,u,v,u-wide,v)
 g.p(A,x-wide+.5,y+.5,x-.5,y+.5,u-.5,v-1,u-wide+.5,v-1)
 g.p(C,x-wide+.5,y+.5,x-.5,y+.5,(x+u)*.5-1,(y+v)*.5,(x+u)*.5-wide+.5,(y+v)*.5+2)
 g.l(I,1,x-wide+1,y+1,(x+u)*.5-wide+1,(y+v)*.5)
 g.hair(F,x-1,y+2,(x+u)*.5-wide+.5,(y+v)*.5+1)
 g.hair(q.rim,x-wide+.5,y+1,x-2,y+1)
 f.l(c,1,x,y,u,v);f.hair(F,x,y,u,v)
 f.l(S,1,u-wide,v,u+1,v);f.hair(c,u-wide,v-1,u,v-1)
 f.hair(c,x-wide,y,x,y)
}
function tires(s,q,side){
 const front=side==='front',x=front?q.fx:q.rx,r=front?q.rf:q.rr,y=59-r
 const g=carPart(s,q,side+'Tire',x,y),hub=carPart(s,q,side+'Hub',x,y)
 const type=q.car,n=type==='buggy'?14:type==='tourer'?12:type==='racer'?8:5
 const rim=type==='tourer'?Y:type==='racer'?q.paintInk[2]:I
 g.e(K,0,0,r+.4)
 g.e(S,0,0,r-1);g.e(K,.25,-.6,r-2.25)
 if(type==='fin')g.e(F,0,0,r-1.75)
 if(type==='buggy'||type==='racer'){
   for(let i=0;i<n;i++){
     const a=Math.PI*2*i/n,x=Math.cos(a),y=Math.sin(a)
     g.l(K,2,x*(r-2)-.5,y*(r-2)-.5,x*(r-.5)-.5,y*(r-.5)-.5)
     g.hair(S,x*(r-2),y*(r-2),x*(r-.5),y*(r-.5))
   }
 }
 const hr=r*(type==='buggy'?.49:type==='fin'?.54:type==='tourer'?.76:.62)
 hub.e(K,0,0,hr+.7);hub.e(rim,0,0,hr)
 hub.e(S,0,.25,hr-.65)
 if(type==='fin'){
   hub.e(A,-.25,.5,hr-1);hub.e(I,-.75,-.75,hr-1.55);hub.e(F,-1.25,-1.5,1.1)
 }else if(type==='landau'){
   hub.e(A,0,0,hr-1);hub.e(K,0,0,hr-2);hub.e(C,0,-.25,hr-2.75)
 }else{
   for(let i=0;i<n;i++){
     const a=Math.PI*2*i/n-1.3
     const u=Math.cos(a)*(hr-.5),v=Math.sin(a)*(hr-.5)
     if(n<9)hub.l(N,1,.25,0,u+.5,v+.5)
     hub.hair(rim,0,0,u,v)
     if(n<9)hub.hair(F,0,-.5,u,v-.5)
     if(n>=12)hub.pin(q.rim,u,v)
   }
 }
 hub.oval(N,0,0,1.4);hub.e(q.paintInk[2],0,0,1.2);hub.pin(F,-.4,-.3)
 g.hair(S,-r+.75,0,-r+1,-2,-r+2,-4)
}
function arch(s,q,side,chunky=false){
 const front=side==='front',x=front?q.fx:q.rx,r=front?q.rf:q.rr,y=59-r
 const g=carPart(s,q,side+'Fender',x,y)
 const [lo,mid,hi]=q.paintInk,h=r+1
 const path=[-h,0,-h+.5,-h*.5,-h*.6,-h+.75,0,-h,h*.55,-h+1,h-1,-h*.55,h,0]
 g.l(K,3,...path)
 g.l(chunky?mid:lo,1,...path)
 g.hair(chunky?q.rim:hi,-h-1,-1,-h,-h*.5,-h*.6,-h-.5,0,-h-1,h*.5,-h+.25)
 if(chunky)g.hair(F,-h*.6,-h-.5,0,-h-1,h*.5,-h+.25)
}
function body(s,q){
 const g=carPart(s,q,'bodywork'),a=carPart(s,q,'lamp'),trim=carPart(s,q,'trim'),c=carPart(s,q,'cargo')
 const [lo,mid,hi,peak]=q.paintInk
 if(q.car==='roadster'){
   g.fill(lo,4,44,8,40,22,36,31,35,38,38,60,38,70,33,82,34,90,37,90,48,84,50,33,52,9,51,4,48)
   g.p(mid,5,44,10,40,24,36,30,36,37,39,60,39,70,34,81,34,89,37,89,44,74,41,32,49,5,47)
   g.p(hi,8,41,18,38,28,36,30,37,20,40,13,41)
   g.p(hi,61,39,71,34,81,35,85,36,75,36,66,39)
   g.l(q.rim,1,9,41,18,38,27,36);g.hair(F,69,35,73,34,80,35)
   trim.l(S,2,6,49,15,49,19,50,31,51,64,51,76,49,88,48);trim.hair(I,30,51,64,51)
   a.fill(F,5,43,9,41,13,41,10,44,5,45);a.hair(C,6,44,10,43,12,41)
   a.l(R,2,84,38,89,39);a.hair(F,84,38,89,39)
   g.p(K,84,44,90,44,90,46,86,47);g.hair(S,85,45,88,45)
 }else if(q.car==='fin'){
   g.fill(lo,5,41,9,37,22,35,32,35,40,38,64,36,77,33,90,29,88,35,91,38,90,49,77,52,7,51,4,47)
   g.p(mid,5,42,10,37,29,35,43,39,68,36,89,30,85,36,89,39,89,46,75,42,6,46)
   g.p(F,6,42,20,40,36,41,58,40,76,35,87,32,75,39,54,46,7,45)
   g.l(I,1,8,45,54,46,73,40,87,34);g.hair(F,64,37,75,34,90,29)
   g.hair(q.rim,10,37,24,35,32,35);g.hair(hi,8,38,21,36,32,36)
   trim.stroke(I,2,3,48,10,48);trim.stroke(I,2,84,48,91,48)
   trim.hair(F,4,48,10,48);trim.hair(F,85,48,91,48)
   a.oval(Y,6,40,2.25,2.75);a.e(F,5.5,39,1.75,1.5);a.oval(R,89,38,1.5,2);a.pin(P,89,37)
 }else if(q.car==='buggy'){
   g.fill(lo,6,41,10,35,19,32,28,32,35,38,61,38,69,32,80,32,87,37,83,47,63,50,32,51,8,47)
   g.p(mid,7,40,13,34,24,33,30,34,35,39,64,39,71,33,80,33,84,36,79,42,32,47)
   g.p(hi,8,37,15,33,24,33,29,35,15,35);g.hair(q.rim,12,34,23,32,27,33)
   a.oval(Y,9,35,2.25);a.e(F,8,34.5,1.2,1.5)
   trim.stroke(I,1,27,46,33,51,61,51,67,47)
   trim.stroke(S,2,4,43,4,40,8,39);trim.hair(I,4,42,4,40,8,39)
   c.oval(S,86,34,4,8);c.e(K,86,34,2.25,6)
   for(let j=-5;j<=6;j+=2)c.hair(N,84,34+j,88,33+j)
 }else if(q.car==='tourer'){
   g.fill(lo,9,33,13,30,24,30,34,35,45,39,64,35,68,31,75,31,85,40,82,49,10,49)
   g.p(mid,10,33,14,31,25,31,34,36,38,42,13,44,10,43)
   g.p(hi,12,32,15,31,25,31,29,33,13,33);g.l(q.rim,1,13,31,25,31)
   for(let j=18;j<30;j+=2){g.l(K,1,j,35,j,39);g.hair(hi,j+.5,35,j+.5,38)}
   g.l(Y,2,10,32,10,41);g.hair(F,10,32,10,39)
   a.oval(Y,7,35,2.5,3.25);a.e(F,6,34.5,1.5,2);a.pin(I,6,33.5)
   c.fill(B,76,31,85,31,87,33,87,41,76,41)
   c.r(O,77,32,85,34);c.l(Y,1,79,32,79,39);c.l(Y,1,84,32,84,39)
   trim.stroke(I,2,28,50,65,50);trim.hair(F,29,50,63,50)
   trim.l(Y,1,33,48,63,48)
 }else if(q.car==='racer'){
   g.fill(lo,3,45,7,41,26,37,35,37,54,39,63,33,74,32,85,39,88,45,66,51,10,51,3,48)
   g.p(mid,4,45,10,41,29,37,40,39,65,35,74,33,84,38,71,42,60,47,5,48)
   g.p(F,5,44,26,38,30,38,18,42);g.l(hi,1,64,34,73,33,80,36)
   trim.stroke(S,1,3,51,28,51);trim.stroke(S,2,84,35,85,29)
   trim.fill(mid,79,27,91,27,89,30,79,29);trim.hair(q.rim,80,27,91,27)
   a.l(R,1,85,36,87,36)
 }else{
   g.fill(lo,4,39,9,33,27,33,35,36,64,35,68,31,85,31,90,35,90,49,83,52,9,52,4,49)
   g.p(mid,5,39,10,34,27,34,36,37,67,36,69,32,85,32,89,36,89,47,5,47)
   g.p(hi,7,37,11,34,26,34,32,36,15,37);g.l(q.rim,1,11,34,26,34)
   g.p(hi,66,36,70,32,84,32,88,35,72,34)
   trim.l(N,3,5,47,89,47);trim.l(C,1,6,46,89,46)
   a.stroke(I,2,5,39,13,39);a.hair(F,5,39,12,39)
   a.stroke(R,2,88,37,88,42);a.hair(P,88,37,88,41)
 }
}
import {door} from './door.mjs'
export function car(s,q){
 screen(s,q)
 body(s,q)
 door(s,q)
 for(const side of ['front','rear']){
   if(q.car!=='racer')arch(s,q,side,['tourer','buggy'].includes(q.car))
   tires(s,q,side)
 }
}
