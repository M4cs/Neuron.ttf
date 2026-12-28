// Original integer-mask brushes. All offsets use the native 192 grid around (96,48).
import {id} from './plan.mjs'
export const [K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P]=Array.from({length:16},(_,i)=>i)
export const fur={
 white:[N,I,F,F,F],black:[K,S,N,I,I],brown:[S,B,R,O,Y],golden:[B,O,Y,F,F],red:[B,R,O,Y,F],
 blue:[N,A,C,I,I],green:[N,L,G,Y,F],purple:[S,V,U,P,I],pink:[B,P,Y,F,F],silver:[S,N,I,F,F]
}
export function brush(row){
 const x=96,y=48,pixels=Buffer.alloc(192*128,16),parts=Buffer.alloc(pixels.length)
 const j=row.layout,[dark,base,lit,hi,bib]=fur[row.furColor]
 const anchors={face:[48,24],neck:[48,33]}
 function at(key,u,v){anchors[key]=[(x+u)/2,(y+v)/2]}
 let field=id.head
 function tag(name){if(!id[name])throw Error(name);field=id[name]}
 function dot(c,u,v){
   const i=(y+Math.round(v))*192+x+Math.round(u)
   if(Math.abs(u)>70||Math.abs(v)>45||c<0||c>15||!Number.isInteger(c))throw Error([row.id,u,v,c])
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
   for(const i of [-193,-192,-191,-1,1,191,192,193])if(pixels[m+i]===16){parts[m+i]=id.outline;rim[m+i]=K}
  }
  return {pixels:rim,parts,anchors}
 }
 tag('neck')
 p(dark,-8,7,10,6,10,14,7,19,-6,19,-8,15)
 p(base,-7,9,8,8,6,18,0,19,-6,18)
 p(lit,-6,13,0,15,-2,18,-6,17)
 tag('head')
 return {row,j,pixels,parts,anchors,tag,at,p,l,e,d:dot,finish,dark,base,lit,hi,bib,
   pick:(...args)=>args[j]}
}
export function head(g,w=19,h=16,y=-1,x=0){
 const {tag,e,p,dark,base,lit,hi}=g
 tag('head')
 e(dark,x,y,w,h)
 e(base,x-.5,y-1,w-1.3,h-1.2)
 e(lit,x-3,y-3,w-4,h-4)
 p(base,x+w-5,y-7,x+w-2,y-1,x+w-4,y+7,x+7,y+h-3,x-7,y+h-3,x+3,y+8,x+w-7,y+2)
 g.l(hi,1,x-10,y-h+5,x-4,y-h+3,x+1,y-h+3)
}
export function eye(g,x,r=4.5,h=5.5,iris=A,tilt=0){
 const {tag,e,p,d,l,at}=g
 tag('eye');at(x>0?'nearEye':'farEye',x,0)
 if(x>0)at('eye',x,0)
 if(g.row.sleeping){
  const m=Math.round(x),a=Math.round(r)
  l(g.hi,1,m-a,-1,m-2,2,m+2,2,m+a,-1)
  l(K,2,m-a,-2,m-2,0,m+1,0,m+a-1,-2)
  return
 }
 e(K,x,0,r+.9,h+1)
 e(F,x,0,r-.05,h-.35)
 const u=x-.65
 e(iris,u,.4,r-1,h-1)
 e(K,u,-.2,r-1.65,h-1.7)
 l(K,1,x-r,-h+1+tilt,x-1,-h-1,x+r-1,-h+1-tilt,x+r+1,-h+1-tilt)
 if(r>4){e(F,x-1.7,-2,1.12,1.1);d(I,x-.5,-2)}else l(F,1,x-2,-2,x-1,-2)
 d(iris===A||iris===N?C:Y,x+1,Math.floor(h-1.5))
 if(r>4.5)d(F,x+1,2)
}
export function eyes(g,far=-11,near=5,w=4.5,h=5.5,iris=A){
 // Keep both rounded contours within the space above the muzzle and paws.
 eye(g,Math.max(-11,far),w-.8,Math.min(4.7,h-.45),iris,0)
 eye(g,Math.min(4,near),w,Math.min(5.4,h),iris,g.j===2?1:0)
}
export function brow(g,x,y,shade=K,tilt=0){
 if(g.row.sleeping)return
 g.tag('brow');g.l(shade,2,x-3,y+1+tilt,x,y,x+3,y+1-tilt)
}
export function nose(g,x,y,w=4,h=3,c=K){
 g.tag('nose');g.at('nose',x,y)
 g.p(c,x-w,y-1,x-w+2,y-h+1,x+w-1,y-h+1,x+w,y,x+1,y+h,x-1,y+h,x-w,y)
 g.l(c===K?N:P,1,x-w+2,y-h+2,x+1,y-h+2);g.d(F,x-w+2,y-h+2)
}
export function grin(g,x,y,n=1){
 const {tag,p,l,e}=g
 tag('mouth')
 if(n===1&&!g.row.sleeping){
   p(K,x-3,y,x+1,y+1,x+6,y-1,x+4,y+3,x+1,y+4,x-2,y+2)
   e(P,x+1,y+3,2,1)
 }else if(n===2){
   l(K,1,x-5,y,x-3,y+1,x-1,y,x,y-1,x+2,y+1,x+5,y,x+6,y-1)
 }else l(K,1,x-4,y-1,x-2,y+1,x+3,y+1,x+6,y-1)
}
export function ear(g,side,ox,oy,tx,ty,w=7,inside=P){
 const {tag,p,l,dark,base,lit,hi}=g
 const x=side*ox,u=side*tx,s=side*w
 tag('ear');g.at(side<0?'farEar':'nearEar',u,ty)
 p(dark,x-s,oy+5,x-s,oy-3,u-side*3,ty+1,u,ty,u+side*2,ty+1,x+s,oy-4,x+s,oy+2,x,oy+6)
 p(base,x-s+side,oy+2,u-side*2,ty+2,u,ty+1,x+s-side,oy-3,x+s-side,oy+2)
 p(inside,x-s*.55,oy+2,u,ty+5,x+s*.55,oy-3,x+s*.45,oy+2)
 l(hi,1,x-s+side,oy-1,u-side*2,ty+3)
 l(dark,1,x+s*.45,oy,x+s*.2,oy-2,x+s*.5,oy-3)
}
export function lock(g,x,y,c=F,flip=1){
 g.tag('mane')
 const d=flip
 g.p(g.dark,x-7*d,y+3,x-4*d,y-3,x+4*d,y-6,x+2*d,y-3,x+8*d,y-4,x+4*d,y+1,x+1*d,y+4,x-1*d,y+1,x-6*d,y+5)
 g.p(c,x-6*d,y+2,x-3*d,y-2,x+2*d,y-4,x,y-1,x+5*d,y-2,x+1*d,y+2,x-1*d,y)
}
export function whisker(g,x,y,side,c=S){
 g.tag('whisker');for(let n=-1;n<=1;n++)g.l(c,1,x,y+n*2,x+side*(n?8:10),y+n*5)
}
