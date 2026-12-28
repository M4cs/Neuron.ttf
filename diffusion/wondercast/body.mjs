import {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P} from '../designstudy/ink.mjs'
import {id} from './split.mjs'
function ringed(s,b){
 const coords=[
  [[3,1],[8,5],[14,7],[20,6],[24,3],[26,-1],[26,-6],[25,-9-b.bend]],
  [[3,0],[8,4],[14,5],[19,3],[23,-2],[24,-8],[22,-13],[19,-15-b.bend]],
  [[4,0],[9,5],[15,7],[22,6],[26,2],[27,-4],[24,-8],[20,-10],[17,-8-b.bend]]
 ][b.kind]
 let offset=0
 const path=[]
 for(let n=1;n<coords.length;n++){
  const [a,d]=coords[n-1],u=coords[n][0]-a,v=coords[n][1]-d,len=Math.hypot(u,v)
  path.push({a,d,u:u/len,v:v/len,len,offset});offset+=len
 }
 const img=s.pixels??s.img,k=s.pixels?2:1,w=96*k
 const rim=5.8, radius=b.kind===2?6.1:rim
 for(let y=(b.cy-27)*k;y<(b.cy+15)*k;y++)for(let x=b.cx*k;x<Math.min(w,(b.cx+35)*k);x++){
   const px=(x+.5)/k-.5-Math.min(61,b.cx),py=(y+.5)/k-.5-b.cy
   let best=1e5,t=0,h=0
   for(const p of path){
     const d=Math.max(0,Math.min(p.len,(px-p.a)*p.u+(py-p.d)*p.v))
     const rx=px-p.a-d*p.u,ry=py-p.d-d*p.v
     const dist=rx*rx+ry*ry
     if(dist<best){best=dist;t=d+p.offset;h=rx*.5+ry*.8}
   }
   if(best>radius*radius)continue
   const stripe=Math.floor((t-.055*best+1.5)/5.4)
   const cream=t>offset-2||stripe%2===1
   const ink=cream?(h>2?Y:F):(h>2?B:h< -2.2?O:R)
   const q=y*w+x
   img[q]=best>(radius-1)**2?K:ink;s.seg[q]=id.tail
 }
}
export function tail(s,b){
 const g=s.brush(id.tail,b.cx,b.cy),[dark,base,lit,hi]=b.ink
 const n=5+b.bend
 switch(b.actor){
  case 'red panda':{
    ringed(s,b)
    break
  }
  case 'fox':{
    g.fill(dark,2,-3,9,0,15,-1,19,-5,18,-8,22,-7,28,-n-7,29,-n-1,27,-1,25,4,22,4,16,8,9,7,5,4)
    g.p(base,4,0,10,2,17,0,22,-4,26,-n-3,26,-1,21,3,21,2,16,6,9,6)
    g.p(b.design==='fjord'?I:F,18,-1,21,-5,21,-7,28,-n-6,28,-n,25,-1,24,-3,22,2)
    g.l(lit,1,8,4,14,4,17,3,21,0);break
  }
  case 'cat':{
    const p=[3,0,11,5,16,4,19,1,20,-n,23,-n-4,26,-n-4,27,-n-2]
    g.stroke(base,b.kind===1?5:3,...p)
    g.l(lit,1,...p);g.l(dark,2,17,1,20,2);g.l(dark,2,18,-3,21,-2)
    g.l(F,2,24,-n-4,26,-n-4,27,-n-2);break
  }
  case 'rabbit':
    g.oval(b.kind===1?I:F,8,2,5.2,4.8);g.e(I,9,4,3.5,2.6);g.e(F,9,0,3.5);g.e(F,11,2,3);break
  case 'wizard':
    g.fill(dark,2,-11,8,-8,11,-3,15,4,20,7,14,8,18,11,9,12,3,9)
    g.p(base,5,-9,9,-5,13,4,17,6,11,7,15,9,9,10,5,8)
    g.l(Y,1,9,8,13,9,15,9);g.sparkle(F,10,4,1);break
  case 'robot':
    g.fill(S,3,-10,11,-10,13,-7,13,0,10,3,3,1)
    g.r(N,8,-9,11,0);g.r(lit,10,-8,12,-6)
    for(let y=-4;y<=0;y+=2)g.l(C,1,9,y,11,y)
    g.stroke(S,1,11,-9,14,-13,13,-16);g.d(Y,13,-16);break
 }
}
export function leg(s,b,i){
 const [dark,base,lit,hi]=b.ink
 const g=s.brush(id.leg), f=s.brush(i?id.nearFoot:id.farFoot)
 const x=b.cx+(i?4:-4),y=b.cy
 const [tx,ty]=b.feet[i]
 const knee=b.actor==='toad'?[tx-6,ty-7]:[x+(i?1:-2)-Math.floor(b.bend/2),ty-8]
 g.stroke(i?b.coat[1]:b.coat[0],5,x,y-1,...knee)
 g.l(b.coat[2],1,x-2,y,knee[0]-2,knee[1])
 g.stroke(b.actor==='robot'?N:dark,4,...knee,tx,ty-2)
 g.l(i?lit:base,1,knee[0]-1,knee[1]-1,tx-1,ty-2)
 if(b.actor==='toad'){
   g.oval(base,knee[0],knee[1],4.5,3.3);g.e(lit,knee[0]-1,knee[1]-1,2.8,1.7)
   f.oval(dark,tx-1,ty,3.5,1.9)
   for(let n=0;n<3;n++)f.e(i?lit:base,tx-4-n,ty-1+n,1.6,.85)
 }else{
   if(b.actor==='robot'){
    g.oval(S,...knee,3.4);g.e(lit,...knee,2.4);g.e(N,...knee,1.5);g.d(I,knee[0]-1,knee[1])
   }
   f.oval(i?S:K,tx-1,ty,b.actor==='rabbit'?5.6:4.3,2.3)
   f.e(i?base:dark,tx-2,ty-1,3.6,1.4);f.l(F,1,tx-5,ty-1,tx-3,ty-2,tx,ty-2)
   f.l(i?O:B,1,tx-5,ty+1,tx+2,ty+1)
   if(b.actor==='wizard')f.d(Y,tx-5,ty-2)
 }
 f.mark(i?'nearFoot':'farFoot',tx,ty)
}
export function body(s,b){
 const [under,coat,hem]=b.coat,[dark,base,lit,hi]=b.ink
 const g=s.brush(id.torso,b.cx,b.cy),h=s.brush(id.coat,b.cx,b.cy),j=s.brush(id.scarf,b.cx,b.cy)
 const x=b.hx-b.cx+3,u=b.actor==='toad'?10:8
 g.stroke(dark,7,x-2,-17,x,-12,0,-2)
 g.oval(base,0,-4,u,9);g.e(hi,-3,-4,u-4,7)
 h.fill(under,x-5,-12,x+5,-13,u,-8,u+1,1,u-2,4,-u+1,4,-u,0,x-6,-5)
 h.p(coat,x-5,-10,x+3,-12,u-1,-8,u,0,u-2,2,-u+2,2,x-5,-4)
 h.l(hem,1,x+4,-11,u-1,-7,u,0,u-2,1)
 if(b.actor==='wizard'){
  h.fill(dark,-6,-10,5,-11,9,1,12,11,5,12,-2,11,-9,12,-12,10,-8,0)
  h.p(base,-4,-10,4,-9,7,0,9,10,4,10,0,9,-8,10,-9,9,-6,-2)
  h.l(Y,1,-10,9,-6,10,1,10,7,11,10,10);h.l(lit,1,1,2,2,9)
  h.sparkle(F,6,6,1);h.d(Y,-6,7);h.l(B,3,-7,0,5,1,8,0)
  h.oval(Y,-3,0,2);h.e(B,-3,0,1.1)
 }else if(b.actor==='robot'){
  h.fill(S,-8,-9,-4,-12,5,-11,8,-8,6,1,-7,1)
  h.p(lit,-7,-8,-3,-11,5,-10,6,-7,4,-1,-6,0)
  h.l(hi,1,-6,-8,-4,-10,2,-10)
  h.oval(N,-3,-5,3.8);h.e(C,-3,-5,2.8);h.e(b.eyeColor,-3,-5,1.7);h.d(F,-4,-6)
  h.r(S,2,-4,4,-2);h.d(G,3,-3)
 }else{
  const t=s.brush(id.apron,b.cx,b.cy)
  if(!b.holding){
   t.fill(b.painting?I:Y,x-5,-9,x,-9,-3,0,1,5,-5,6,-9,5,-7,0)
   t.l(F,1,x-4,-8,-6,-1,-7,4);t.l(O,1,-8,4,-4,5,-1,4)
   if(b.painting){t.d(R,-6,0);t.d(V,-4,3);t.e(A,-5,1,1.2)}
  }else{
   h.l(Y,1,-4,-9,-3,1);h.sparkle(C,2,-3,1);h.d(Y,1,0)
  }
  h.l(hem,1,0,1,5,1,8,0)
 }
 j.fill(b.scarf,x,-14,5,-14,11,-13,16,-14+b.stride,13,-11,17,-9,10,-9,5,-11,x,-10)
 j.l(b.glint,1,4,-13,10,-12,14,-13+b.stride)
 j.stroke(b.scarf,3,x-6,-12,x+4,-12);j.l(F,1,x-5,-13,x+1,-13)
 g.mark('neck',x,-12);g.mark('hip',0,0)
}
export function arm(s,b,i){
 const [dark,base,lit,hi]=b.ink, [under,coat,hem]=b.coat
 const g=s.brush(i?id.nearArm:id.farArm)
 const x=b.cx+(i?4:-5)+Math.round(b.lean/2),y=b.cy-10
 const [a,d]=b.elbows[i], [u,v]=b.hands[i]
 g.stroke(i?coat:under,5,x,y,a,d)
 g.l(i?hem:coat,2,x-2,y,a-2,d)
 g.stroke(i?(b.actor==='robot'?N:base):dark,4,a,d,u,v)
 g.l(i?lit:base,1,a-1,d-1,u-1,v-1)
 if(b.actor==='robot'){
  g.oval(S,a,d,3.4);g.e(lit,a,d,2.5);g.e(N,a,d,1.6);g.d(F,a-1,d-1)
  g.oval(under,x,y,4);g.e(base,x,y,2.9);g.l(hi,1,x-2,y-2,x+1,y-3)
 }else{
  g.oval(i?coat:under,x,y,3.2,3.6);g.l(hem,1,x-2,y-2,x,y-3,x+2,y-2)
  if(i)g.l(F,1,x-1,y-2,x,y-2)
 }
 g.mark(i?'nearElbow':'farElbow',a,d);g.mark(i?'nearShoulder':'farShoulder',x,y)
}
export function hand(s,b,i){
 const [dark,base,lit,hi]=b.ink, [u,v]=b.hands[i],g=s.brush(i?id.nearHand:id.farHand,u,v)
 const robot=b.actor==='robot'
 g.oval(robot?S:dark,0,0,3.1,2.6)
 g.e(robot?N:base,-.3,-.4,2.8,2.3)
 g.e(robot?I:lit,-1,-1,2.1,1.3)
 if(robot){
  g.l(K,1,-3,1,0,1,1,0);g.l(I,1,-3,0,-1,0)
  g.r(Y,1,-1,2,0);g.d(K,2,-2)
 }else{
   g.l(dark,1,-2,1,-1,1,0,0);g.d(hi,-2,-1)
   if(b.actor==='toad')for(let z=0;z<3;z++)g.e(lit,-2+z*2,1.5,1,.7)
   if(b.actor==='wizard'){g.e(Y,-1,0,2.7,1.8);g.l(B,1,-2,1,0,1);g.d(O,1,0)}
 }
 g.mark(i?'nearGrip':'farGrip',0,0)
}
