// Discrete 48x48 object labels. Draw in signed pixel offsets, then center by the outline.
import {id} from './plan.mjs'
export const [K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P]=Array.from({length:16},(_,i)=>i)
export function brush(row){
 const x=32,y=32,pixels=Buffer.alloc(64*64,16),parts=Buffer.alloc(pixels.length),j=row.layout
 let field=id.body
 function tag(name){if(!id[name])throw Error(name);field=id[name]}
 function dot(c,u,v){
   const i=(y+Math.round(v))*64+x+Math.round(u)
   if(Math.abs(u)>26||Math.abs(v)>26||c<0||c>15||!Number.isInteger(c))throw Error([row.id,u,v,c])
   pixels[i]=c;parts[i]=field
 }
 function e(c,u,v,a,b=a){
   for(let iy=Math.ceil(v-b);iy<=Math.floor(v+b);iy++){
    const body=(iy-v)/(b+.25)
    const span=(a+.25)*Math.sqrt(Math.max(0,1-body*body))
    for(let ix=Math.ceil(u-span);ix<=Math.floor(u+span);ix++)dot(c,ix,iy)
   }
 }
 function l(c,w,...p){
  for(let j=2;j<p.length;j+=2){
    const u=p[j-2],v=p[j-1],dx=p[j]-u,dy=p[j+1]-v
    const n=Math.max(1,Math.ceil(Math.max(Math.abs(dx),Math.abs(dy))))
    const a=Math.floor((w-1)/2)
    for(let k=0;k<=n;k++){
      const m=Math.round(u+dx*k/n),q=Math.round(v+dy*k/n)
      for(let i=-a;i<w-a;i++)for(let t=-a;t<w-a;t++)dot(c,m+i,q+t)
    }
  }
 }
 function p(c,...v){
   let lo=64,hi=-64
   for(let i=1;i<v.length;i+=2){lo=Math.min(lo,v[i]);hi=Math.max(hi,v[i])}
   for(let y=Math.ceil(lo);y<=Math.floor(hi);y++){
    const hits=[]
    for(let i=0;i<v.length;i+=2){
     const n=(i+2)%v.length,a=v[i+1],b=v[n+1]
     if((a>y)!==(b>y))hits.push(v[i]+(v[n]-v[i])*(y-a)/(b-a))
    }
    hits.sort((a,b)=>a-b)
    for(let i=1;i<hits.length;i+=2)for(let t=Math.ceil(hits[i-1]);t<=Math.floor(hits[i]);t++)dot(c,t,y)
   }
   l(c,1,...v,v[0],v[1])
 }

 function finish(){
  const rim=Buffer.from(pixels)
  for(let m=0;m<rim.length;m++)if(pixels[m]!==16){
   for(const i of [-65,-64,-63,-1,1,63,64,65])if(pixels[m+i]===16){parts[m+i]=id.outline;rim[m+i]=K}
  }
  let x0=64,y0=64,x1=0,y1=0
  for(let i=0;i<rim.length;i++)if(rim[i]!==16){
   const u=i%64,v=i>>6
   x0=Math.min(x0,u);y0=Math.min(y0,v);x1=Math.max(x1,u);y1=Math.max(y1,v)
  }
  const w=x1-x0+1,h=y1-y0+1,xm=(48-w)>>1,ym=(48-h)>>1
  if(Math.max(w,h)>45||Math.min(w,h)<=0)throw Error([row.noun,j,w,h])
  const o=Buffer.alloc(48*48,16),p=Buffer.alloc(48*48)
  for(let v=0;v<h;v++)for(let u=0;u<w;u++){
   const a=(v+y0)*64+u+x0,b=(v+ym)*48+u+xm
   o[b]=rim[a];p[b]=parts[a]
  }
  // Sample sign-specific contour points through the center, on foreground pixels.
  const first=(f,t)=>{for(let i=0;i<48;i++){const [u,v]=f(i,t);if(o[v*48+u]!==16)return [u,v]}throw Error(row.noun)}
  const anchors={center:[23.5,23.5],gripLeft:first(u=>[u,24]),gripRight:first(u=>[47-u,24]),gripBottom:first(v=>[24,47-v]),top:first(v=>[24,v])}
  return {pixels:o,parts:p,bbox:[xm,ym,xm+w,ym+h],anchors}
 }
 const pick=(...args)=>args[j]
 function spots(c,...v){for(let i=0;i<v.length;i+=2)dot(c,v[i],v[i+1])}
 function leaf(u,v,dx,dy,w=4){
   tag('leaf')
   const off=Math.hypot(dx,dy),a=-dy*w/off,b=dx*w/off
   p(N,u,v,u+dx*.48+a,v+dy*.48+b,u+dx,v+dy,u+dx*.41-a,v+dy*.41-b)
   p(L,u,v,u+dx*.48+a,v+dy*.48+b,u+dx,v+dy,u+dx*.49-a*.7,v+dy*.49-b*.7)
   p(G,u,v,u+dx*.47+a*.94,v+dy*.47+b*.94,u+dx,v+dy)
   l(L,1,u,v,u+dx*.69,v+dy*.69)
 }
 function ball(c,u,v,a,b=a){
   const [shadow,base,lit,gleam]=c
   e(shadow,u,v,a,b);e(base,u-.6,v-1,a-.8,b-1.2)
   e(lit,u-a*.24,v-b*.28,a*.6,b*.57)
   l(gleam,1,u-a*.67,v-b*.35,u-a*.43,v-b*.58,u-a*.25,v-b*.63)
 }
 return {row,j,tag,p,l,e,d:dot,finish,pick,spots,leaf,ball}
}
export const wine=[S,B,R,P],sun=[R,O,Y,F],ripe=[N,L,G,Y],jam=[K,S,V,U],ice=[N,A,C,I],caramel=[B,R,O,Y],toast=[B,O,Y,F]
