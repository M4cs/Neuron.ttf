import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P} from './surface.mjs'
const rad=Math.PI/180
function arc(g,c,w,x,y,r,start,end){
 const p=[]
 for(let j=start;j<=end;j+=5)p.push(x+r*Math.cos(j*rad),y+r*Math.sin(j*rad))
 if(w===.5)g.hair(c,...p)
 else g.l(c,w,...p)
}
function wheel(s,b,front){
 const [x,y]=b.a[front?'frontAxle':'rearAxle'],radius=front?b.rf:b.rr
 const g=s.part(front?'frontTire':'rearTire',x,y),h=s.part(front?'frontHub':'rearHub',x,y)
 const [dark,base,light]=b.paintInk
 const dirt=b.bike==='scrambler',long=b.bike==='cruiser',future=b.bike==='orbit'
 g.e(K,0,0,radius+.25)
 g.e(S,0,0,radius-1)
 g.e(K,0,0,radius-2)
 const r=radius-(long&&front?2:dirt?2.6:3)
 arc(g,N,1,0,0,radius-1.4,170,265)
 arc(g,A,.5,0,0,radius-1.3,150,200)
 arc(g,N,.5,0,0,radius-1.3,15,60)
 if(dirt)for(let j=0;j<28;j++){
    const a=j*2*Math.PI/28,p=Math.cos(a),q=Math.sin(a)
    g.l(K,1,p*(radius-1.5),q*(radius-1.5),p*(radius+.4),q*(radius+.4))
    if(j>13)g.hair(S,p*(radius-1.5)+.4,q*(radius-1.5),p*(radius-.3)+.4,q*(radius-.3))
 }
 g.e(future?light:long?I:A,0,0,r)
 g.e(future?base:K,0,0,r-.7)
 g.e(N,0,0,r-1.5)
 arc(g,b.rim,.5,0,0,r,112,225)
 if(future){
  g.e(K,0,0,r-2.3);g.e(I,0,0,r-3);g.e(C,0,0,r-3.7)
  for(let j=0;j<4;j++)arc(g,C,1,0,0,r-1.4,j*90,j*90+55)
  s.clear(x,y,r-4.3)
  return
 }
 if(long||dirt)s.clear(x,y,r-1.4)
 const n=long?14:dirt?10:b.bike==='scooter'?5:6
 for(let k=0;k<n;k++){
   const a=(k/n*2+.15)*Math.PI,c=Math.cos(a),d=Math.sin(a)
   if(long||dirt){h.hair(S,0,0,(r-.5)*c,(r-.5)*d);h.hair(k%2?A:I,.4,0,r*c+.4,r*d)}
   else {
     h.l(K,2,0,0,c*(r-1),d*(r-1))
     h.l(k%2?A:I,1,0,0,c*(r-1)-1.5*d,d*(r-1)+1.5*c)
   }
 }
 const a=dirt||long?2.6:front?3.7:3
 h.oval(S,0,0,a);h.e(A,0,0,a-.5);h.e(K,0,0,a-1.4)
 if(a>3)for(let i=0;i<7;i++)h.pin(I,(a-1)*Math.cos(i*.898),(a-1)*Math.sin(i*.898))
 h.e(front?Y:O,0,0,1.25);h.pin(F,-.5,-.5)
 h.pin(K,0,.5)
}
function fender(s,b,front){
 const [x,y]=b.a[front?'frontAxle':'rearAxle'],r=front?b.rf:b.rr
 const g=s.part(front?'frontFender':'rearFender',x,y)
 const [dark,base,lit]=b.paintInk
 const low=b.bike==='cruiser',raised=b.bike==='scrambler'
 const u=front?211:195,v=front?306:332
 const radius=r+(raised?3.4:.4)
 if(raised&&front){
   g.fill(dark,-13,-15,-7,-16,2,-15,10,-11,5,-11,-1,-13,-7,-13)
   g.l(base,1,-12,-15,-6,-15,3,-14,8,-12)
   g.hair(lit,-12,-15,-7,-16,1,-15)
 }else{
   arc(g,K,low?3:4,0,0,radius,u-5,v+5)
   arc(g,base,low?1:2,0,0,radius,u,v)
   arc(g,lit,.5,0,0,radius+.6,u,v-24)
   arc(g,b.rim,.5,0,0,radius+.6,u+8,u+28)
 }
}
function structure(s,b){
 const g=s.part('frame'),[x,y]=b.a.rearAxle,[f,v]=b.a.frontAxle
 const [u,w]=b.a.handlebar
 const future=b.bike==='orbit',small=b.bike==='scooter'
 const a=b.sx,m=b.sy
 if(!future){
   g.stroke(S,3,x,y,a-8,m+10,a-13,m,a+5,m-1,x,y)
   g.l(A,1,x,y-1,a-6,m+8,a-12,m+1)
   g.l(I,1,a-4,m,a+3,m-1,x-3,y-2)
   g.l(K,1,a+5,m+1,a+12,m+10)
   g.l(N,2,x,y,a+2,m+8)
   const p=s.part('fork')
   const topx=u-1,topy=w+1
   p.stroke(N,3,f,v,topx,topy)
   p.l(I,1,f-1,v-1,topx-1,topy)
   p.hair(F,f+.5,v-2,topx+.5,topy)
   p.l(b.bike==='scrambler'?O:A,2,f,v,f+(topx-f)*.4,v+(topy-v)*.4)
   p.hair(I,f-1,v-1,f+(topx-f)*.4-1,v+(topy-v)*.4)
   p.oval(S,f,v,1.7);p.e(Y,f,v,1.1);p.pin(F,f-.5,v-.5)
   if(!small){
    g.stroke(S,2,u+1,w+3,a-10,m+9,a-2,m+10,a+7,m-1)
    g.l(A,1,u+1,w+3,a-9,m+9)
   }
 }else{
   g.fill(N,fx(b,8),v-5,u,w+3,a+2,m+4,x-6,y-7,x-9,y+2,x-21,y+7,a-9,m+11,f+10,v+2)
   g.l(C,2,f+8,v-4,a-4,m+9,x-9,y)
 }
}
function fx(b,d){return b.fx+d}
function engine(s,b){
 const g=s.part('motor',b.sx-8,b.sy+7)
 g.fill(S,-8,-6,2,-7,7,-4,7,5,1,7,-7,5,-10,1)
 g.p(N,-8,-5,-2,-6,4,-5,6,2,1,5,-6,3)
 for(let i=0;i<4;i++){
    g.l(K,1,-7-i*.4,-4+i*2,-1,-5+i*2)
    g.hair(I,-8-i*.4,-5+i*2,-1,-6+i*2)
 }
 g.oval(S,2,1,4.7);g.e(A,2,1,3.7);g.e(N,2,1,2.9);g.e(S,2,1,1.6)
 g.pin(F,1,0);g.pin(I,3,1)
 arc(g,I,.5,2,1,3.7,165,290)
 const p=s.part('exhaust',b.sx,b.sy)
 p.stroke(S,2,-10,6,-8,11,-4,13,1,14,14,13)
 p.l(I,1,-10,6,-8,11,-4,12,1,13,13,12)
 const cruiser=b.bike==='cruiser',dirt=b.bike==='scrambler'
 for(let j=0;j<(cruiser?2:1);j++){
   const top=dirt?4:cruiser?6+4*j:10
   p.fill(N,5,top+1,23,top-2,27,top-3,27,top,7,top+4)
   p.l(I,1,6,top+1,24,top-2);p.hair(F,8,top+1,15,top)
   p.hair(A,10,top+2,25,top);p.l(K,1,25,top-2,25,top)
 }
}
function light(s,b,x,y,r=3.2){
 const g=s.part('lamp',x,y)
 g.oval(N,0,0,r+1,r+.7);g.e(Y,-.7,0,r,r-.4);g.e(F,-1,0,r-.9,r-1.1)
 g.hair(b.rim,-4,-1,-5,0,-4,1)
 g.l(S,1,0,-r,3,-r+1,4,0)
}
function shield(s,b,x,y){
 const g=s.part('windshield',x,y)
 g.fill(N,-5,1,-3,-6,3,-10,4,-9,1,-3,2,1)
 g.p(C,-4,0,-2,-6,2,-8,-1,0)
 g.l(I,1,-4,0,-2,-6,2,-9)
 g.d(F,0,-7)
}
function shell(s,b){
 const g=s.part('bodywork',b.dx,b.dy),d=s.part('trim',b.dx,b.dy)
 const [dark,base,lit,top]=b.paintInk
 const [barx,bary]=b.a.handlebar
 switch(b.bike){
  case 'dart':{
   g.fill(dark,13,30,19,26,24,25,29,32,34,31,39,27,47,27,51,30,53,37,47,45,44,51,33,51,28,43,27,36,20,35,15,34)
   g.p(base,14,30,22,28,27,33,34,32,40,28,46,28,51,32,47,39,33,44,28,37,17,34)
   g.p(lit,28,36,42,31,50,31,45,34,39,34,35,36)
   g.p(N,30,38,44,36,36,40,34,43,41,42,45,48,34,49)
   d.l(top,1,15,30,21,27,24,27);d.l(b.rim,1,38,29,43,28,46,28)
   d.l(I,1,30,43,35,47,40,47);d.hair(F,32,40,38,37,40,37)
   for(let j=0;j<3;j++)d.l(K,1,30+j*2,43+j,32+j*2,45+j)
   const lamp=s.part('lamp',b.dx,b.dy)
   lamp.p(K,15,31,22,31,20,33,17,33);lamp.l(F,1,16,31,21,31);lamp.d(Y,16,32)
   g.fill(dark,55,35,64,31,81,27,84,29,77,34,66,37,58,37)
   g.p(base,59,35,67,31,81,28,78,32,68,35);d.l(top,1,65,32,79,28)
   d.l(R,1,77,32,82,29);d.d(F,82,29)
   shield(s,b,23+b.dx,29+b.dy);break
  }
  case 'scrambler':{
   g.fill(dark,29,30,34,26,43,27,50,31,48,36,39,38,32,36)
   g.p(base,30,30,35,27,43,28,48,31,44,35,34,35)
   g.l(lit,1,32,30,35,27,42,28);d.l(top,2,33,32,44,33)
   d.l(N,1,34,33,42,34)
   g.fill(base,52,33,65,31,82,28,85,30,68,35,62,35,58,38)
   d.l(lit,1,56,33,81,28);d.l(R,1,80,31,84,30)
   const box=s.part('cargo',b.dx,b.dy)
   box.fill(B,63,27,73,25,76,32,65,34)
   box.p(O,63,27,72,26,75,28,64,31);box.l(Y,1,66,27,67,32);box.l(S,1,72,26,73,31)
   light(s,b,barx-6,bary+6,3)
   break
  }
  case 'cruiser':{
   g.fill(dark,30,31,36,28,44,31,50,36,44,38,35,37,30,34)
   g.p(base,31,31,36,29,44,32,48,35,43,36,34,35)
   d.l(top,1,32,31,36,29,40,30);d.l(lit,1,32,34,39,35,44,34)
   d.p(Y,35,31,41,32,37,33);d.d(F,35,31)
   const frame=s.part('frame',b.dx,b.dy)
   frame.stroke(S,2,68,37,67,22,70,22,73,37);frame.l(I,1,68,35,67,23,70,22)
   const pad=s.part('seat',b.dx,b.dy)
   pad.fill(B,63,24,67,23,69,34,66,37,64,35)
   pad.l(O,1,64,25,65,30,66,34);pad.hair(Y,65,25,67,24)
   light(s,b,barx-6,bary+6,3)
   break
  }
  case 'scooter':{
   g.fill(dark,22,28,29,27,32,37,31,43,35,48,45,48,48,38,54,36,71,35,80,40,85,46,80,49,58,49,53,53,32,53,26,47,24,39,20,36)
   g.p(base,22,29,28,28,30,37,29,44,32,49,45,49,47,51,32,51,27,46,25,38,21,35)
   g.p(lit,23,31,26,30,27,37,25,36)
   g.p(base,46,49,50,39,60,37,71,37,79,41,82,46,61,47,54,50)
   g.p(lit,52,41,60,38,70,38,78,41,73,41,60,40)
   d.l(top,1,21,31,24,29,28,28);d.l(F,1,55,40,63,38,68,38)
   d.l(S,2,32,49,45,49);d.l(I,1,32,48,45,48)
   g.oval(N,65,45,9,3.5);g.e(base,65,45,8,2.4)
   for(let j=0;j<3;j++)d.l(S,1,68+j*2,43,67+j*2,46)
   const bag=s.part('cargo',b.dx,b.dy)
   bag.fill(B,69,26,79,26,81,32,78,35,69,34)
   bag.r(O,70,27,79,29);bag.r(Y,72,27,73,33);bag.l(S,1,76,26,77,34)
   light(s,b,barx-6,bary+3,3.2)
   const m=s.part('controls')
   m.stroke(N,1,barx,bary,barx-2,bary-7,barx-5,bary-8);m.oval(I,barx-5,bary-8,2.4,1.5)
   break
  }
  case 'tourer':{
   g.fill(dark,11,30,22,26,28,30,38,27,48,29,53,36,46,42,31,42,29,36,22,33,14,34)
   g.p(base,12,30,22,27,28,32,39,28,48,31,48,35,31,39,27,35)
   d.l(lit,1,14,30,21,28,29,33,41,29);d.l(top,1,31,36,37,34)
   d.l(N,2,34,38,39,37,45,37)
   g.fill(base,57,33,63,29,80,29,84,33,74,38,60,36)
   const bag=s.part('cargo',b.dx,b.dy)
   for(const [x,y,w,h] of [[69,19,13,10],[61,31,16,12]]){
     bag.fill(S,x,y+2,x+2,y,x+w-1,y,x+w,y+2,x+w,y+h,x,y+h)
     bag.r(N,x+1,y+2,x+w-1,y+h-1);bag.r(A,x+1,y+1,x+w-1,y+3)
     bag.l(I,1,x+1,y+1,x+w-1,y+1);bag.l(S,2,x+3,y+2,x+3,y+h-1)
     bag.r(O,x+w-4,y+3,x+w-2,y+4);bag.r(I,x+6,y+6,x+w-3,y+6)
   }
   shield(s,b,20+b.dx,28+b.dy);light(s,b,16+b.dx,30+b.dy,2.4)
   break
  }
  case 'orbit':{
   g.fill(dark,11,29,18,25,28,26,37,31,44,29,54,35,63,30,80,25,85,28,69,35,62,46,54,53,41,53,32,47,29,36,18,34)
   g.p(base,13,29,19,26,27,27,37,33,44,31,54,37,76,27,81,27,65,35,56,45,43,48,32,41,28,35)
   g.p(N,30,35,53,41,66,34,57,46,53,50,40,51,33,46)
   d.l(C,2,34,40,43,47,54,46,62,38)
   d.l(I,1,34,39,43,46,53,45,60,39)
   d.l(lit,1,14,29,20,27,28,28,35,32);d.l(top,1,63,31,80,26)
   d.p(K,15,30,27,31,24,33,17,32);d.l(F,1,16,31,23,31)
   const m=s.part('motor',b.dx,b.dy)
   m.oval(S,43,42,4);m.e(A,43,42,3);m.e(I,43,42,2);m.e(N,43,42,1.3)
   break
  }
 }
 const seat=s.part('seat',b.sx,b.sy)
 const low=b.bike==='cruiser'
 seat.fill(S,-6,0,4,-1,low?10:12,-3,low?12:14,-2,9,1,2,3,-5,2)
 seat.l(B,2,-5,0,2,0,10,-2);seat.hair(O,-5,-1,2,-1,10,-3)
}
export function rear(s,b){
 wheel(s,b,false);wheel(s,b,true)
 structure(s,b)
 if(!['orbit','scooter'].includes(b.bike))engine(s,b)
 if(!['orbit','scooter'].includes(b.bike))fender(s,b,false)
 if(b.bike!=='orbit')fender(s,b,true)
 shell(s,b)
}
export function controls(s,b){
 const g=s.part('controls'),[x,y]=b.a.handlebar,[u,v]=b.a.farGrip,[m,n]=b.a.nearGrip
 g.stroke(S,2,x,y,x-2,y+6);g.l(I,1,x-1,y,x-3,y+6)
 g.stroke(N,1,u-2,v,u+2,v,x,y,m-2,n,m+3,n)
 g.l(I,1,u-1,v-1,u+2,v-1,x,y-1,m-2,n-1,m+3,n-1)
 for(const [k,a,d] of [['farGrip',u,v],['nearGrip',m,n]]){
  const bar=s.part(k,a,d)
  bar.stroke(S,2,-4,0,4,0);bar.l(A,1,-4,0,4,0)
  bar.l(I,1,-3,-1,-3,1);bar.l(F,1,3,-1,3,1)
  bar.hair(N,-3,1,-2,2,0,2)
 }
 g.oval(N,x,y,2);g.e(O,x,y,1.35);g.pin(F,x-.5,y-.5)
}
export function saddle(s,b){
 // Visible lower edge on the viewer's side of the saddle. The thigh
 // crosses it in front, while the pelvis sits down behind it.
 const g=s.part('seat',b.sx,b.sy)
 g.fill(S,-3,1,3,1,10,-1,12,-1,10,1,5,3,-2,3)
 g.l(B,1,-2,1,4,1,11,-1)
 g.hair(O,0,1,4,1,10,-1);g.pin(Y,7,1)
}
export function peg(s,b){
 const p=s.part('footpeg'),[x,y]=b.a.nearPeg
 p.stroke(S,1,x-4,y+1,x+4,y+1);p.l(I,1,x-4,y,x+3,y);p.d(O,x-3,y)
}
