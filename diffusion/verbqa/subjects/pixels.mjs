// Integer pixel tools. Coordinates denote cell indices, both ends inclusive.
// Seven authored inks share a transparent zero. No SVG rasterizer or antialias.
import assert from 'node:assert/strict'
export const N=84
export const sprites=[]
const byte=x=>Number.parseInt(x,16)
export function inks(list){
 const p=list.split(' ').map(v=>{assert.match(v,/^[0-9a-f]{6}$/);return v.match(/../g).map(byte)})
 assert.equal(p.length,7)
 return p
}
export function grid(){
 const a=Buffer.alloc(N*N)
 const at=(x,y)=> x<0||y<0||x>=N||y>=N?0:a[x+y*N]
 function d(k,x,y){if(x>=0&&y>=0&&x<N&&y<N)a[x+y*N]=k}
 function r(k,l,t,u,b){
  for(let y=t;y<=b;y++)for(let x=l;x<=u;x++)d(k,x,y)
 }
 function e(k,cx,cy,rx,ry=rx){
  for(let y=Math.ceil(cy-ry);y<=cy+ry;y++)for(let x=Math.ceil(cx-rx);x<=cx+rx;x++)
   if(((x-cx)/rx)**2+((y-cy)/ry)**2<=1)d(k,x,y)
 }
 function l(k,w,...xy){
  assert(xy.length>=4&&xy.length%2===0)
  const m=Math.floor((w-1)/2)
  for(let i=2;i<xy.length;i+=2){
   const x=xy[i-2],y=xy[i-1],dx=xy[i]-x,dy=xy[i+1]-y,n=Math.max(1,Math.abs(dx),Math.abs(dy))
   for(let j=0;j<=n;j++){
    const u=Math.round(x+dx*j/n)-m,v=Math.round(y+dy*j/n)-m
    r(k,u,v,u+w-1,v+w-1)
   }
  }
 }
 function p(k,...xy){
  assert(xy.length>=6&&xy.length%2===0)
  const ys=xy.filter((_,i)=>i%2)
  for(let y=Math.min(...ys);y<=Math.max(...ys);y++){
   const cuts=[]
   for(let i=0;i<xy.length;i+=2){
    const j=(i+2)%xy.length,x=xy[i],v=xy[i+1],xx=xy[j],vv=xy[j+1]
    if((v<=y&&y<vv)||(vv<=y&&y<v))cuts.push(x+(xx-x)*(y-v)/(vv-v))
   }
   cuts.sort((a,b)=>a-b)
   for(let i=0;i<cuts.length;i+=2)r(k,Math.ceil(cuts[i]),y,Math.floor(cuts[i+1]),y)
  }
  l(k,1,...xy,xy[0],xy[1])
 }
 function edge(k=1,w=1){
  for(let i=0;i<w;i++){
   const next=[]
   for(let y=0;y<N;y++)for(let x=0;x<N;x++)
    if(!at(x,y)&&(at(x-1,y)||at(x+1,y)||at(x,y+1)||at(x,y-1)))next.push(y*N+x)
   for(const j of next)a[j]=k
  }
 }
 function box(){
  let x0=N,y0=N,x1=0,y1=0
  for(let j=0;j<a.length;j++)if(a[j]){
   const x=j%N,y=j/N|0
   x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=Math.max(y1,y)
  }
  return [x0,y0,x1,y1]
 }
 function shift(dx,dy){
  const src=Buffer.from(a)
  a.fill(0)
  for(let y=0;y<N;y++)for(let x=0;x<N;x++)if(src[y*N+x])d(src[y*N+x],x+dx,y+dy)
 }
 return {a,d,r,e,l,p,at,edge,box,shift}
}
export function sprite(list,colors,scene,draw,category='Objects',{center=true,altitude=0}={}){
 const [name,...aliases]=list.split('|')
 assert.match(name,/^[a-z]+(?:-[a-z]+)*$/)
 const g=grid()
 draw(g)
 if(center){
  const [x,y,xx,yy]=g.box()
  g.shift(Math.round((83-x-xx)/2),Math.round((83-y-yy)/2))
 }
 const palette=typeof colors==='string'?inks(colors):colors
 assert.equal(palette.length,7)
 assert.equal(new Set(palette.map(p=>p.join(','))).size,7)
 assert.deepEqual([...new Set(g.a)].sort(),[0,1,2,3,4,5,6,7],name+' needs seven inks')
 sprites.push({name,aliases,category,scene,tier:1,altitude,source:'studio',shape:[84,palette,g.a.toString('base64')]})
}
