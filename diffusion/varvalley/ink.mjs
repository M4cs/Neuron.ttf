import {plan} from './split.mjs'
export const [K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P]=Array.from({length:16},(_,i)=>i)
const W=192,H=128,round=Math.round
export function studio(row){
 const pixels=Buffer.alloc(W*H),depth=Buffer.alloc(W*H)
 let z=0,state=1
 const layer=name=>{z=plan.depthLayers.indexOf(name);if(z<0)throw Error('Unknown layer')}
 function seed(q){state=(row.seed^Math.imul(q,0x9e3779b9))>>>0||1}
 function rand(){state^=state<<13;state^=state>>>17;state^=state<<5;return (state>>>0)/4294967296}
 const pick=(a,b)=>a+Math.floor(rand()*(b-a+1))
 const color=(a,b)=>row.tone?b:a
 function dot(c,x,y){
  x=round(x);y=round(y)
  if(x>=0&&x<W&&y>=0&&y<H){const i=y*W+x;pixels[i]=c;depth[i]=z}
 }
 function rect(c,x,y,w,h=1){
   const a=Math.max(0,round(x)),b=Math.min(W,round(x+w)),y0=Math.max(0,round(y)),y1=Math.min(H,round(y+h))
   if(a>=b)return
   for(let j=y0;j<y1;j++){pixels.fill(c,j*W+a,j*W+b);depth.fill(z,j*W+a,j*W+b)}
 }
 function line(c,t,...vs){
   const d=Math.floor(t/2)
   for(let j=2;j<vs.length;j+=2){
    const x=vs[j-2],y=vs[j-1],dx=vs[j]-x,dy=vs[j+1]-y
    const n=Math.max(1,Math.ceil(Math.max(Math.abs(dx),Math.abs(dy))))
    for(let k=0;k<=n;k++){
     const u=x+k*dx/n,v=y+k*dy/n
     if(t===1)dot(c,u,v)
     else rect(c,u-d,v-d,t,t)
    }
   }
 }
 function ellipse(c,x,y,rx,ry=rx){
  for(let j=Math.ceil(y-ry);j<=y+ry;j++){
   const q=rx*Math.sqrt(Math.max(0,1-((j-y)/ry)**2))
   const lo=Math.ceil(x-q),hi=Math.floor(x+q)
   if(lo<=hi)rect(c,lo,j,hi-lo+1)
  }
 }
 function poly(c,...vs){
  let top=H,bottom=0
  for(let j=1;j<vs.length;j+=2){top=Math.min(top,vs[j]);bottom=Math.max(bottom,vs[j])}
  for(let y=Math.ceil(top);y<=bottom;y++){
   const intersections=[]
   for(let j=0;j<vs.length;j+=2){
    const u=(j+2)%vs.length,a=vs[j+1],b=vs[u+1]
    if((a<=y&&y<b)||(b<=y&&y<a))intersections.push(vs[j]+(y-a)/(b-a)*(vs[u]-vs[j]))
   }
   intersections.sort((x,y)=>x-y)
   for(let j=0;j+1<intersections.length;j+=2){
    const a=Math.ceil(intersections[j]),b=Math.floor(intersections[j+1])
    if(a<=b)rect(c,a,y,b-a+1)
   }
  }
  line(c,1,...vs,vs[0],vs[1])
 }
 const spark=(c,x,y,r=2)=>{rect(c,x-r,y,2*r+1);rect(c,x,y-r,1,2*r+1)}
 return {...row,pixels,depth,layer,seed,pick,rand,color,dot,rect,line,ellipse,poly,spark}
}

export function arch(s){
 const {seed,pick,variant:v,layout:j}=s
 seed(3)
 // Parametric bands remain independent of the sky. Depth is applied later.
 const cx=[95,87,103,99][j]+[0,8,-9,15,-14,4,-4,11][v]
 const top=[5,10,3,7,4,12,6,9][v],cy=pick(68,77)
 const rx=[89,81,86,88][j]+pick(-6,4),ry=cy-top
 const thickness=[3.4,3.6,3.9,3.5,3.8,3.6,3.9,3.4][v]
 const raw=Buffer.alloc(192*128,16),band=Buffer.alloc(192*128)
 for(let y=0;y<=cy;y++)for(let x=0;x<192;x++){
  const d=ry*(1-Math.hypot((x-cx)/rx,(y-cy)/ry))
  const slot=Math.floor(d/thickness)
  const i=y*192+x
  if(slot>=0&&slot<plan.bands.length){raw[i]=plan.bands[slot];band[i]=slot+1}
  else if(d>=-1.1&&d<0||d>=plan.bands.length*thickness&&d<plan.bands.length*thickness+1.1)raw[i]=F
 }
 return {raw,band,geometry:{cx,cy,rx,ry,top,thickness}}
}

function cloud(s,x,y,w,h){
 const {color:c,rect:r,ellipse:e,pick}=s
 const [dark,lit,rim]=c([C,I,F],[V,P,Y])
 r(lit,x-w,y,w*2,2);r(dark,x-w+6,y+2,w*1.5)
 for(const [q,f] of [[-.7,.35],[-.37,.55],[-.12,1],[.29,.63],[.67,.37]]){
  const u=x+w*q,t=h*f
  e(lit,u,y-t*.6,t*1.45,t*.77);e(rim,u-1,y-t*.82-1,t*1.25,t*.63)
  r(rim,u-t,y-1,t*2)
 }
 r(rim,x-w-2,y-1,2*w+5);r(lit,x-w+1,y+3,w*.64);r(rim,x+w+3,y+1,pick(2,7))
}

export function sky(s){
 const {layer,seed,color:c,rect:r,ellipse:e,pick,spark}=s
 layer('sky');seed(4)
 const colors=c([N,A,C,I,F],[S,V,U,P,O])
 const shift=pick(-3,4)
 for(let i=0;i<5;i++){
  const y=[0,9,25,40,57][i]+(i?shift:0)
  r(colors[i],0,y,192,128-y)
  if(i)for(let k=0;k<20;k++){
   const t=pick(-3,2)
   r(colors[i-(t<0?0:1)],pick(0,188),y+t,pick(1,13))
  }
 }
 const x=[138,47,106,57,149,74,120,34][s.variant]+pick(-4,5)
 const y=pick(31,48),rad=pick(8,13)
 e(c(I,O),x,y,rad+5);e(c(F,Y),x,y,rad+2);e(F,x,y-1,rad)
 s.sun=[x,y]
 for(let i=0;i<7;i++){
  const u=(i*59+pick(-9,9)+s.variant*13)%208-7
  cloud(s,u,pick(8,47),pick(12,25),pick(5,12))
 }
 for(let i=0;i<19;i++){
  const u=pick(3,188),v=pick(2,33)
  if(i<3)spark(c(I,Y),u,v,1)
  else s.dot(c(I,F),u,v)
 }
}
