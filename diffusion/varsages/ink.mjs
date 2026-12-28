// Original integer-grid curves at native 192 × 128. No picture input.
export const [K,S,V,U,B,R,O,Y,F,N,A,C,I,L,G,P]=Array.from({length:16},(_,i)=>i)
export const W=80,H=72,Z=16
function scan(path){
 if(Array.isArray(path))return path
 const parts=path.match(/[CQLMZ]|-?\d+(?:\.\d+)?/g),a=[]
 let i=0
 while(i<parts.length){
   const t=parts[i++]
   if(t==='Z')break
   if(t==='M'||t==='L')continue
   if(t!=='Q'&&t!=='C'){a.push(+t,+parts[i++]);continue}
   const u=a.at(-2),v=a.at(-1)
   const j=+parts[i++],k=+parts[i++],m=+parts[i++],n=+parts[i++],c=t==='C'
   const x=c?+parts[i++]:m,y=c?+parts[i++]:n
   const steps=Math.max(6,Math.ceil((Math.hypot(u-j,v-k)+Math.hypot(j-m,k-n)+(c?Math.hypot(m-x,n-y):0))*.7))
   for(let s=1;s<=steps;s++){
     const q=s/steps,h=1-q
     if(c)a.push(h*h*h*u+3*h*h*q*j+3*h*q*q*m+q*q*q*x,h*h*h*v+3*h*h*q*k+3*h*q*q*n+q*q*q*y)
     else a.push(h*h*u+2*h*q*j+q*q*x,h*h*v+2*h*q*k+q*q*y)
   }
 }
 return a
}
export function art(){
 const pix=Buffer.alloc(W*H,Z),marks={},detail={}
 let dx=0,dy=0,limit=null
 function d(c,x,y){
   x=Math.round(x+dx);y=Math.round(y+dy)
   if(x<0||x>=W||y<0||y>=H)throw Error('outside canvas '+x+' '+y)
   const pos=y*W+x
   if(!limit||limit[pos])pix[pos]=c
 }
 function shift(x,y,fn){dx+=x;dy+=y;fn();dx-=x;dy-=y}
 function clip(cols,fn){const prev=limit;limit=pix.map(v=>cols.includes(v)?1:0);fn();limit=prev}
 function e(c,x,y,r,s=r){
   for(let j=Math.ceil(y-s);j<=Math.floor(y+s);j++){
     const t=r*Math.sqrt(Math.max(0,1-((j-y)/s)**2))
     for(let i=Math.ceil(x-t);i<=x+t;i++)d(c,i,j)
   }
 }
 function p(c,path){
   const a=scan(path),ys=a.filter((v,i)=>i%2),n=a.length
   if(a.some(x=>!Number.isFinite(x))||n%2)throw Error('bad path '+path)
   for(let j=Math.ceil(Math.min(...ys));j<=Math.max(...ys);j++){
     const xs=[],v=j+.01
     for(let h=0;h<n;h+=2){
       const t=(h+2)%n
       if((a[h+1]>v)!==(a[t+1]>v))xs.push(a[h]+(a[t]-a[h])*(v-a[h+1])/(a[t+1]-a[h+1]))
     }
     xs.sort((x,y)=>x-y)
     for(let h=0;h<xs.length;h+=2)for(let i=Math.ceil(xs[h]);i<xs[h+1];i++)d(c,i,j)
   }
 }
 function l(c,w,path){
   const a=scan(path)
   for(let i=2;i<a.length;i+=2){
     const u=a[i-2],v=a[i-1],xx=a[i]-u,yy=a[i+1]-v
     const n=Math.max(1,Math.ceil(Math.max(Math.abs(xx),Math.abs(yy))*1.5))
     for(let t=0;t<=n;t++){
       const x=u+xx*t/n,y=v+yy*t/n
       if(w<=1)d(c,x,y)
       else e(c,x,y,w*.51)
     }
   }
 }
 function mark(key,x,y){marks[key]=[Math.round((x+dx)/2)*2,Math.round((y+dy)/2)*2]}
 function outline(){
   const a=Buffer.from(pix)
   for(let j=1;j<H-1;j++)for(let i=1;i<W-1;i++){
     const q=j*W+i
     if(a[q]===Z&&(a[q-1]<Z||a[q+1]<Z||a[q-W]<Z||a[q+W]<Z))pix[q]=K
   }
 }
 return {pix,d,e,l,p,shift,clip,outline,marks,mark,detail}
}
