import {plane} from '../detailstudy/draw.mjs'
import {id} from './index.mjs'
export {K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P} from '../designstudy/ink.mjs'
export function surface(){
 const s=plane()
 s.pixels.fill(16)
 function part(k,x=0,y=0){
   const n=id[k]
   if(!n)throw new Error('Unknown visible part '+k)
   const g=s.brush(n,x,y)
   // Hairlines sweep one high-resolution sample around a geometric center.
   g.hair=(c,...xy)=>{
     for(let i=2;i<xy.length;i+=2){
       const u=xy[i-2],v=xy[i-1],dx=xy[i]-u,dy=xy[i+1]-v
       const n=Math.max(1,Math.ceil(Math.max(Math.abs(dx),Math.abs(dy))*2))
       for(let j=0;j<=n;j++){
         const a=Math.round(2*(x+u+dx*j/n)+.5),b=Math.round(2*(y+v+dy*j/n)+.5)
         if(a>=0&&a<192&&b>=0&&b<128){const q=b*192+a;s.pixels[q]=c;s.seg[q]=id[k]}
       }
     }
   }
   g.pin=(c,u,v)=>g.e(c,u,v,.55,.55)
   return g
 }
 const clear=(x,y,r)=>s.brush(0).e(16,x,y,r)
 return {part,idx:s.pixels,parts:s.seg,reflect:s.reflect,clear}
}
