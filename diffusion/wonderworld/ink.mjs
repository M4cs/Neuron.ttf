// Independent indexed rasterizers. Coordinates describe a 192 by 128 stage.
// Every primitive resolves directly on the selected lattice, including the 96 by 64 pass.
export const palette=[[23,20,38],[56,50,81],[116,73,151],[187,131,217],[119,56,70],[222,87,72],[255,150,84],[255,210,119],[255,241,201],[23,75,99],[37,138,150],[99,206,191],[182,231,219],[82,132,78],[178,207,95],[250,148,171]]
export const parts='sky star nebula sun moon planet cloud ridge water wave tree leaf rock house roof light wood tower cable ground grass coral ray turret bridge window reflection boat beacon rain fog flower comet road arch ruin sand sign wall path stream gate reef island waterfall pier constellation'.split(' ')
export const depth=['sky','distance','midground','support','foreground']
export const part=Object.fromEntries(parts.map((k,i)=>[k,i]))
export function mix(n){n=Math.imul(n^(n>>>16),0x7feb352d);n=Math.imul(n^(n>>>15),0x846ca68b);return (n^(n>>>16))>>>0}
export function random(seed,salt=0){
 let j=mix(seed+Math.imul(salt,0x369dea0f))
 const f=()=>{j=(j+0x9e3779b9)>>>0;return mix(j)/4294967296}
 const i=(a,b)=>Math.floor(f()*(b-a+1))+a
 const pick=x=>x[Math.floor(f()*x.length)]
 return {f,i,pick}
}
export function create(row,scale=2){
 if(scale!==1&&scale!==2)throw Error('Choose a native scale')
 const hi=scale===2,out=hi?1:2,u=1/out,W=96*scale,H=64*scale,N=W*H
 const img=Buffer.alloc(N,0),masks=Buffer.alloc(N),labels=Buffer.alloc(N),overlay=Buffer.alloc(N)
 let z=0,s=0,b=0
 const q=x=>Math.round(x*u)
 function mark(depth,name){
    if(part[name]===undefined||depth<0||depth>4)throw Error('Incorrect layer '+name)
    z=depth;s=part[name]
 }
 function prop(fn){
    if(!row.prop)return
    const oldZ=z,oldS=s
    b=1;fn();b=0;z=oldZ;s=oldS
 }
 function dot(c,x,y){
    if(x<0||x>=W||y<0||y>=H)return
    const k=y*W+x
    img[k]=c;masks[k]=z;labels[k]=s;overlay[k]=b
 }
 const d=(c,x,y)=>dot(c,q(x),q(y))
 function span(c,x,y,r){
    if(y<0||y>=H||r<0||x>=W)return
    let left=y*W+Math.max(0,x),right=y*W+Math.min(r,W-1)
    for(;left<=right;++left){img[left]=c;masks[left]=z;labels[left]=s;overlay[left]=b}
 }
 function r(c,x,y,w,h=1){
    const a=q(x),e=Math.max(a,q(x+w)-1),v=Math.max(0,q(y)),last=Math.min(H-1,Math.max(q(y),q(y+h)-1))
    for(let j=v;j<=last;j++)span(c,a,j,e)
 }
 function e(c,x,y,a,t=a){
    x=q(x);y=q(y);a=Math.max(0,q(a));t=Math.max(0,q(t))
    for(let j=-t;j<=t;j++){
      const v=Math.round(a*Math.sqrt(Math.max(0,1-j*j/((t+.15)*(t+.15)))))
      span(c,x-v,y+j,x+v)
    }
 }
 function l(c,w,...a){
    const k=Math.max(1,q(w)),o=Math.floor(k/2),m=k-o
    let x=q(a[0]),y=q(a[1])
    for(let j=2;j<a.length;j+=2){
      const tx=q(a[j]),ty=q(a[j+1])
      const dx=Math.abs(tx-x),dy=-Math.abs(ty-y),sx=x<tx?1:-1,sy=y<ty?1:-1
      if(dx>2048||dy< -2048||!Number.isFinite(dx+dy))throw Error('invalid geometry')
      let f=dx+dy
      for(;;){
        if(k===1)dot(c,x,y)
        else for(let v=y-o;v<y+m;v++)span(c,x-o,v,x+m-1)
        if(x===tx&&y===ty)break
        const g=2*f
        if(g>=dy){f+=dy;x+=sx}
        if(g<=dx){f+=dx;y+=sy}
      }
    }
 }
 function p(c,...points){
   const a=points.map(q),cross=[]
   let t=H,h=-1
   for(let i=1;i<a.length;i+=2){t=Math.min(t,a[i]);h=Math.max(h,a[i])}
   for(let y=Math.max(t,0);y<=Math.min(H-1,h);y++){
      cross.length=0
      for(let i=0,j=a.length-2;i<a.length;j=i,i+=2){
        const x1=a[i],y1=a[i+1],x2=a[j],y2=a[j+1]
        if((y1<=y&&y2>y)||(y2<=y&&y1>y))cross.push(Math.round(x1+(x2-x1)*(y-y1)/(y2-y1)))
      }
      cross.sort((a,b)=>a-b)
      for(let i=1;i<cross.length;i+=2)span(c,cross[i-1],y,cross[i])
   }
 }
 const rng=n=>random(row.seed,n)
 function bands(...list){
   for(let j=0;j<list.length;j+=2)r(list[j+1],0,list[j],192,(j+2>=list.length?128:list[j+2])-list[j])
 }
 function star(x,y,a=1,c=8,edge=12){
   r(edge,x-a,y,2*a+1);r(edge,x,y-a,1,2*a+1);d(c,x,y)
   if(a>2){r(c,x-1,y,3);r(c,x,y-1,1,3);d(edge,x-a-2,y);d(edge,x+a+2,y)}
 }
 const g={W,H,hi,q,u,out,row,img,masks,parts:labels,overlay,mark,prop,d,dot,span,r,e,l,p,bands,rng,star,anchors:{},features:{}}
 return g
}
