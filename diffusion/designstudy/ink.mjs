// A native 96 × 64 indexed drawing surface with synchronized visible masks.
// Coordinates identify pixel centers. Winding is irrelevant for scan conversion.
export const W=96,H=64
export const [K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P]=Array.from({length:16},(_,n)=>n)
export function stream(seed,tag){
 let state=(seed^Math.imul(0x9e3779b9,tag+1))>>>0||1
 function rand(){
  state^=state<<13;state^=state>>>17;state^=state<<5
  return (state>>>0)/4294967296
 }
 function int(a,b){return a+Math.floor(rand()*(b-a+1))}
 function pick(list){return list[Math.floor(rand()*list.length)]}
 function chance(p=.5){return rand()<p}
 return {rand,int,pick,chance}
}
export function plane(){
 const img=Buffer.alloc(W*H),seg=Buffer.alloc(W*H)
 const anchors={}
 const point=(label,x,y)=>anchors[label]=[Math.round(x),Math.round(y)]
 function brush(mask,dx=0,dy=0){
  function dot(c,x,y){
   x=Math.round(x)+dx;y=Math.round(y)+dy
   if(x>=0&&x<W&&y>=0&&y<H){
    const j=y*W+x;img[j]=c;seg[j]=mask
   }
  }
  function r(c,x0,y0,x1,y1){
   x0=Math.max(0,Math.round(x0)+dx);x1=Math.min(W-1,Math.round(x1)+dx)
   y0=Math.max(0,Math.round(y0)+dy);y1=Math.min(H-1,Math.round(y1)+dy)
   if(x0>x1||y0>y1)return
   if(x1-x0>9){
     for(let y=y0;y<=y1;y++){
      img.fill(c,y*W+x0,y*W+x1+1);seg.fill(mask,y*W+x0,y*W+x1+1)
     }
   }else for(let y=y0;y<=y1;y++)for(let i=y*W+x0;i<=y*W+x1;i++){img[i]=c;seg[i]=mask}
  }
  function e(c,x,y,rx,ry=rx){
   for(let j=Math.ceil(y-ry);j<=y+ry;j++){
     const span=rx*Math.sqrt(Math.max(0,1-((j-y)/ry)**2))
     r(c,Math.ceil(x-span),j,Math.floor(x+span),j)
   }
  }
  function l(c,w,...xy){
    const o=(w-1)>>1
    for(let i=2;i<xy.length;i+=2){
      const a=xy[i-2],b=xy[i-1],u=xy[i]-a,v=xy[i+1]-b,n=Math.max(1,Math.ceil(Math.abs(u)),Math.ceil(Math.abs(v)))
      for(let j=0;j<=n;j++){
        const x=a+u*j/n-o,y=b+v*j/n-o
        if(w===1)dot(c,x,y)
        else r(c,x,y,x+w-1,y+w-1)
      }
    }
  }
  function p(c,...v){
   let lo=H,hi=-H
   for(let i=1;i<v.length;i+=2){lo=Math.min(lo,v[i]);hi=Math.max(hi,v[i])}
   for(let y=Math.ceil(lo);y<=hi;y++){
    const a=[]
    for(let i=0;i<v.length;i+=2){
      const j=(i+2)%v.length,x0=v[i],x1=v[j],y0=v[i+1],y1=v[j+1]
      if((y0<=y&&y1>y)||(y1<=y&&y0>y))a.push(x0+(y-y0)*(x1-x0)/(y1-y0))
    }
    a.sort((a,b)=>a-b)
    for(let m=0;m<a.length-1;m+=2)r(c,Math.ceil(a[m]),y,Math.floor(a[m+1]),y)
   }
   l(c,1,...v,v[0],v[1])
  }
  function sparkle(c,x,y,s=1){
   r(c,x-s,y,x+s,y);r(c,x,y-s,x,y+s)
  }
  function stroke(c,w,...xy){
   l(K,w+2,...xy);l(c,w,...xy)
  }
  function oval(c,x,y,u,v=u){
   e(K,x,y,u+1,v+1);e(c,x,y,u,v)
  }
  function fill(c,...xy){
   l(K,3,...xy,xy[0],xy[1]);p(c,...xy)
  }
  function mark(key,x,y){point(key,dx+x,dy+y)}
  return {d:dot,r,e,l,p,stroke,oval,fill,sparkle,mark,dx,dy}
 }
 function reflect(){
  for(let y=0;y<H;y++){img.subarray(y*W,(y+1)*W).reverse();seg.subarray(y*W,(y+1)*W).reverse()}
  for(const q of Object.values(anchors))q[0]=W-1-q[0]
 }
 return {img,seg,brush,anchors,point,reflect}
}
