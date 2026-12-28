import {deckY} from './rig.mjs'
import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P} from './surface.mjs'

function spray(s,b){
 const {j}=b,g=s.part('snow')
 for(let i=0;i<5;i++){
  const x=68+i*4,y=deckY(b,x)-i*(2+j%2)
  g.p(I,x-4,y+3,x+4,y-5,x+1,y+2,x+4,y+1,x,y+6,x-2,y+5)
  g.l(F,1,x-2,y+2,x+3,y-4)
  g.d(F,x+4,y-7)
  if(i%2)g.sparkle(C,x+2,y-10,1)
 }
 for(let i=0;i<3;i++){g.e(F,75+i*5,43-i*6+(j%3),1+i*.2);g.d(I,73+i*6,42-i*6)}
}
function wave(s,b){
 const {j}=b,g=s.part('wave')
 const dy=(j%3)*2
 g.fill(N,12,56,26,53,49,50,66,48,78,41,85,31+dy,84,28+dy,90,30+dy,93,38+dy,89,51,80,55,58,58,33,58)
 g.p(A,28,55,53,52,72,48,81,38+dy,86,32+dy,91,36+dy,88,47,80,52,58,57)
 g.l(C,2,49,53,66,50,74,47,82,40+dy,86,35+dy)
 g.hair(I,73,52,81,48,87,41+dy,88,36+dy)
 const f=s.part('foam')
 for(const [x,y,r] of [[86,31+dy,4],[82,30+dy,3],[79,31+dy,2],[80,34+dy,1.5],[88,35+dy,3],[82,39+dy,2],[75,44,2.5],[66,48,2]]){
  f.e(I,x,y,r+1);f.e(F,x-1,y-1,r)
 }
 for(let i=0;i<6;i++)f.e(i%2?I:F,70+i*3,30-j%4-2*i,1+i%2)
 f.l(F,1,72,46,79,42,84,37+dy);f.d(C,87,33+dy)
}
export function backdrop(s,b){
 const {action,j}=b
 if(action==='surfing')wave(s,b)
 if(action==='snowboarding')spray(s,b)
 if(action==='sleeping'){
  const m=s.part('mat')
  m.oval(S,47,54,39,5.1);m.e(b.dark,47,52,38,5);m.l(b.lit,1,13,52,29,55,62,55,80,52)
  const p=s.part('pillow',b.fx,b.fy)
  p.fill(I,-17,-7,-13,-5,-6,-7,8,-7,14,-5,17,-8,16,-1,18,5,16,11,17,16,13,14,5,16,-10,16,-15,14,-19,16,-18,10,-19,1)
  p.p(F,-16,-5,-12,-3,-8,-5,8,-6,13,-3,15,-5,14,7,10,11,-8,13,-14,11,-17,13,-16,5)
  p.hair(Y,-15,-2,-13,0,-15,6,-12,10,-7,11)
  p.hair(C,-18,13,-15,12,-9,14,-2,14);p.e(Y,-14,4,1,3)
  const t=s.part('dream',b.fx,b.fy)
  for(const [x,y,size] of [[10,-10,3],[18,-17,4],[29,-23,5]]){
   const d=(j%3)-1
   t.stroke(N,1,x,y+d,x+size,y+d,x,y+size+d,x+size,y+size+d)
   t.l(I,1,x,y+d,x+size,y+d,x,y+size+d,x+size,y+size+d)
  }
  t.sparkle(Y,36,-14);t.sparkle(F,20,-24);t.e(b.lit,42,-17,1.5)
  return
 }
 if(b.ride||b.bike)return
 if(action==='dancing'){
  const g=s.part('spark')
  for(const [x,y,r] of [[18,19+j%4,2],[70,35-j%3,1],[79,23,2],[26,43,1],[77,46,1],[29,10,1]]){
   g.p(b.accent,x-r,y,x-.5,y-1,x,y-r-1,x+.5,y-1,x+r,y,x+.5,y+1,x,y+r+1,x-.5,y+1);g.d(F,x,y)
  }
  g.hair(b.lit,16,39,14,35,17,29,23,25)
  g.hair(F,18,40,15,35,18,30);g.hair(b.lit,78,39,82,34,81,30)
  g.hair(Y,23,49,34,53,54,56,70,55,76,52)
 }else if(action==='running'){
  const g=s.part('streak')
  for(const [i,[x,y,len]] of [[62,15,10],[68,20,19],[72,24,9],[66,33,21],[78,38,10]].entries()){
   const y1=y+(j%4)
   g.r(i%2?b.lit:I,x,y1,x+len,y1);g.pin(F,x+len+3,y1)
  }
  const d=s.part('dust'),t=b.a
  const [foot]=t.farFoot[1]>t.nearFoot[1]?t.farFoot:t.nearFoot
  for(let i=0;i<4;i++){
   d.e(O,foot+5+i*4,57-i,2.5-i*.36,1.7-i*.27);d.e(Y,foot+4.5+i*4,56-i,1.8-i*.3,1-i*.17)
  }
  d.hair(F,foot+2,58,foot+12,58,foot+18,56)
 }else{
  const g=s.part('streak')
  for(const [i,[x,y]] of [[28,46],[35,52],[45,50],[59,52],[65,45]].entries()){
   const t=y+j%3
   g.l(i%2?b.lit:I,1,x,t-5,x,t);g.pin(F,x,t+2)
  }
  const shadow=s.part('shadow')
  shadow.e(S,48,58,15-j%3,1.5);shadow.e(K,48,58,9-j%3,1)
  g.hair(Y,25,56,28,58,34,59);g.hair(b.accent,64,58,68,56,69,53)
 }
}
export function board(s,b){
 const {action,half,base,lit,hi,accent,dark,j}=b
 const surf=action==='surfing',skate=action==='skateboarding'
 const x0=48-half,x1=48+half
 const y=x=>deckY(b,x)
 if(skate){
  for(const [side,key] of [['front','frontAxle'],['rear','rearAxle']]){
   const [x,v]=b.a[key]
   const t=s.part('truck')
   t.stroke(S,2,x-2,v-4,x,v-1,x+3,v-3);t.hair(I,x-2,v-4,x,v-1)
   const g=s.part(side+'Wheel',x,v)
   g.oval(hi,0,0,2.9);g.e(accent,0,.3,2.3);g.e(K,0,0,1.5);g.pin(F,0,0);g.pin(I,-1,-2)
  }
 }
 if(surf){
  const g=s.part('rail')
  g.fill(N,61,y(61),63,y(61)+6,69,y(69)+1)
  const wire=s.part('leash')
  const [x,t]=b.a.nearFoot
  wire.stroke(S,1,x,t-2,x+6,t-5,x+12,t-5,x+15,t-2,78,y(78))
 }
 const g=s.part('board'),r=s.part('rail')
 for(let x=x0;x<=x1;x++){
   const end=Math.min(x-x0,x1-x)
   const jump=end<6?Math.round((6-end)*(skate?.6:.4)):0
   const z=y(x)-jump
   const dy=skate?2:surf?3:4
   if(end===0){g.r(K,x,z,x,z+1);continue}
   g.r(K,x,z-1,x,z+dy)
   g.r(dark,x,z,x,z+dy-1)
   g.r((Math.floor((x+j*2)/7)%2===0)?base:lit,x,z,x,z+dy-2)
   if(end<6)g.d(accent,x,z)
   r.hair(hi,x-.5,z,x+.25,z)
   if(!skate&&end>7&&end<15)r.d(accent,x,z+2)
 }
 if(surf){
  const t=s.part('foam')
  for(let i=0;i<8;i++){
   const x=14+i*8+(j%3)
   t.l(i%2?C:I,1,x,y(x)+4,x+2,y(x)+3,x+5,y(x)+4)
   t.d(F,x+3,y(x)+3)
  }
 }
}
export function bindings(s,b){
 if(b.action==='snowboarding')for(const side of ['far','near']){
  const [x,y]=b.a[side+'Foot']
  const d=s.part('binding',x,y)
  d.stroke(S,1,-3,2,-1,0,2,1,3,2);d.l(Y,1,-3,2,-1,0,2,1,3,2);d.pin(F,0,0)
 }
}
export function bicycle(s,b){
 const {a,base,dark,lit,hi,j,accent}=b
 for(const side of ['front','rear']){
   const [x,y]=a[side+'Axle']
   const g=s.part(side+'Wheel',x,y)
   for(let i=0;i<14;i++){
    const angle=i*Math.PI/7+j*Math.PI/15
    g.hair(i%3?S:I,0,0,Math.cos(angle)*11,Math.sin(angle)*11)
   }
   // Ring strokes preserve the gaps between spokes on the transparent layer.
   const path=[]
   for(let i=0;i<=48;i++){
    const v=Math.PI*i/24
    path.push(11.9*Math.cos(v),11.9*Math.sin(v))
   }
   g.l(K,3,...path);g.l(S,1,...path)
   for(let k=0;k<3;k++){
    const arc=[]
    for(let i=0;i<8;i++){
     const v=Math.PI*(i*.04+j*.06+k*.66)
     arc.push(10.7*Math.cos(v),10.7*Math.sin(v))
    }
    g.hair(I,...arc)
   }
   g.oval(N,0,0,2.1);g.e(Y,0,0,1);g.pin(I,0,0)
 }
 const chain=s.part('chain')
 chain.stroke(S,1,49,44,70,44,70,48,49,52)
 chain.hair(I,49,44,70,44);chain.oval(K,69,46,2);chain.e(O,69,46,1)
 const g=s.part('frame')
 g.stroke(dark,2,49,48,55,34,70,46,49,48)
 g.stroke(base,2,49,48,33,33,54,36,49,48)
 g.hair(hi,49,45,33,33,54,36);g.l(lit,1,54,36,70,46)
 g.stroke(N,2,23,46,32,34,31,30);g.hair(hi,23,46,32,34,31,30)
 g.d(Y,32,34);g.d(Y,69,46)
 const holder=s.part('bottle')
 holder.stroke(I,2,43,38,46,41);holder.l(accent,1,43,39,45,40)
 const c=s.part('crank')
 c.oval(S,49,48,4.4);c.e(lit,49,48,3.5);c.e(N,49,48,2.3)
 c.d(Y,49,48)
 const seat=s.part('saddle')
 seat.stroke(N,2,53,37,55,34)
 seat.fill(B,49,33,58,32,63,33,62,36,55,36)
 seat.l(O,1,50,33,58,33,62,34)
 const bars=s.part('handlebar')
 bars.stroke(N,2,31,32,31,29,24,28,21,29,21,32,23,33)
 bars.hair(I,21,31,21,29,24,28,31,29)
 bars.stroke(S,2,27,28,33,29,35,31)
 bars.hair(lit,33,31,35,32,34,35,31,35)
 const lamp=s.part('lamp');lamp.oval(Y,26,31,1.7,1.5);lamp.pin(F,25,31)
}
export function pedal(s,b,side){
 const [u,v]=b.a[side+'Pedal']
 const g=s.part(side+'Pedal')
 g.stroke(S,1,49,48,u,v);g.hair(I,49,47.5,u,v-.5)
 g.r(K,u-3,v-1,u+3,v+1);g.r(b.accent,u-2,v,u+2,v);g.pin(F,u-2,v)
}
export function handle(s,b){
 const [x,y]=b.a.nearGrip
 const g=s.part('handlebar',x,y)
 g.stroke(S,1,-3,0,-1,3,1,4,2,6,1,7,-1,7)
 g.hair(I,-2,1,-1,3,1,4,2,6)
 g.d(b.accent,-1,7)
}
export function sleepMask(s,b){
 const g=s.part('gear',b.fx,b.fy)
 g.stroke(b.dark,1,-10,-1,-6,0,6,0,10,-1)
 g.fill(b.dark,-8,-1,-7,-2,-3,-2,0,-1,3,-2,7,-2,8,-1,7,1,5,2,2,2,0,1,-2,2,-5,2,-7,1)
 for(const t of [-1,1]){
  g.e(b.base,4*t,0,3.7,2)
  g.hair(b.lit,t*1,-1,t*4,-2,t*6,-1)
  g.l(K,1,t*2,0,t*4,1,t*6,0)
  g.hair(b.hi,t*2,-.5,t*4,.5,t*6,-.5)
 }
 g.d(b.accent,0,-1);g.pin(F,-6,-1)
}
export function quilt(s,b){
 const {fx,n,h,v,j,dark,lit,base,hi,accent}=b
 const g=s.part('blanket'),x=fx+9+(j%3),y=n-8
 g.fill(dark,x,y+2,h-6,v-8,h+3,v-9,68,37,73,39,74,48,78,52,71,54,x+3,54,x-2,48)
 g.p(base,x+1,y+3,h-6,v-7,h+3,v-8,67,38,71,40,73,49,76,52,68,52,x+2,52,x,48)
 g.p(lit,x+2,y+3,h-4,v-7,64,38,70,40,61,40,54,39,x+3,43)
 const t=s.part('patch')
 for(let i=x+4;i<73;i+=8){
  t.hair(dark,i,40,i+1,45,i,51)
  t.hair(hi,i+.5,40,i+1.5,45,i+.5,51)
 }
 for(let i=0;i<2;i++)t.hair(dark,x+2,43+5*i,h,42+5*i,67,42+5*i,73,45+5*i)
 for(let i=x+8;i<=70;i+=8){
   t.sparkle((i+j)%3?hi:accent,i,45);t.pin(F,i-2,47)
 }
 g.stroke(I,3,x,y+3,x+1,45,x+5,52);g.l(F,1,x-1,y+2,x,45,x+4,52)
}
