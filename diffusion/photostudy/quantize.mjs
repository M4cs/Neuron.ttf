import fs from 'node:fs'
import assert from 'node:assert/strict'
import sharp from 'sharp'
import {json,write,digest} from './sources.mjs'

export const W=192,H=128,N=W*H
const S=4,SW=S*W,SH=S*H
export const palette=json('../latent/detail/cast/codec.json').palette
assert.equal(palette.length,16)
const tr=Float64Array.from({length:256},(_,k)=>{
 const c=k/255
 return c<=.04045?c/12.92:((c+.055)/1.055)**2.4
})
const cube=t=>t>(6/29)**3?Math.cbrt(t):t/(3*(6/29)**2)+4/29
export function lab(R,G,B){
 const r=tr[R],g=tr[G],b=tr[B]
 const X=cube((.4124564*r+.3575761*g+.1804375*b)/.95047)
 const Y=cube(.2126729*r+.7151522*g+.072175*b)
 const Z=cube((.0193339*r+.119192*g+.9503041*b)/1.08883)
 return [116*Y-16,500*(X-Y),200*(Y-Z)]
}
const colors=palette.map(rgb=>lab(...rgb))
function near(l,a,b){
 let d=Infinity,i=-1
 for(let j=0;j<16;j++){
  const v=colors[j]
  const dd=(l-v[0])**2+(a-v[1])**2+(b-v[2])**2
  if(dd<d){i=j;d=dd}
 }
 return i
}
export function rgb(row){
 const buf=Buffer.alloc(3*N)
 for(let i=0;i<N;i++){const c=palette[row[i]];buf[3*i]=c[0];buf[3*i+1]=c[1];buf[3*i+2]=c[2]}
 return buf
}
export async function sourceImage(source){
 const picture=fs.readFileSync('cache/'+source.id+'.jpg')
 assert.equal(digest(picture),source.imageSha256)
 const {width,height}=await sharp(picture).metadata()
 const f=Math.floor(Math.min(width/3,height/2))
 const bounds={left:Math.floor((width-3*f)/2),top:Math.floor((height-2*f)/2),width:3*f,height:2*f}
 const crop=await sharp(picture).extract(bounds).resize(SW,SH,{kernel:'lanczos3'}).removeAlpha().raw().toBuffer()
 assert.equal(crop.length,SW*SH*3)
 return {crop,bounds,width,height}
}
function prepare(img){
 const features=new Float32Array(img.length),center=new Float64Array(5*N),sum=new Uint32Array(3*N)
 for(let y=0;y<SH;y++)for(let x=0;x<SW;x++){
   const i=y*SW+x,p=(y>>2)*W+(x>>2),r=img[3*i],g=img[3*i+1],b=img[3*i+2]
   const [l,a,c]=lab(r,g,b)
   features[3*i]=l;features[3*i+1]=a;features[3*i+2]=c
   sum[3*p]+=r;sum[3*p+1]+=g;sum[3*p+2]+=b
   center[5*p]+=l/16;center[5*p+1]+=a/16;center[5*p+2]+=c/16
 }
 const simple=Buffer.alloc(N)
 for(let p=0;p<N;p++){
   const avg=j=>Math.round(sum[3*p+j]/16)
   simple[p]=near(...lab(avg(0),avg(1),avg(2)))
   center[5*p+3]=p%W+.5;center[5*p+4]=(p/W|0)+.5
 }
 return {features,center,simple}
}
function refine(features,center,iterations=5){
 // Inspired by Gerstner et al. A fixed shared palette replaces their
 // adaptive annealed palette. The output cell grid never changes size.
 const sums=new Float64Array(6*N),next=new Float64Array(5*N)
 const edge=Buffer.alloc(N)
 const compact=39**2
 for(let pass=0;pass<iterations;pass++){
   sums.fill(0)
   for(let y=0;y<SH;y++)for(let x=0;x<SW;x++){
    const k=(y*SW+x)*3,u=(x+.5)/4,v=(y+.5)/4,row=y>>2,col=x>>2
    const l=features[k],a=features[k+1],b=features[k+2]
    let best=Infinity,winner=-1
    for(let j=Math.max(0,row-1);j<=Math.min(H-1,row+1);j++)for(let i=Math.max(0,col-1);i<=Math.min(W-1,col+1);i++){
      const id=(j*W+i)*5
      const d=(center[id]-l)**2+(center[id+1]-a)**2+(center[id+2]-b)**2+
        compact*((center[id+3]-u)**2+(center[id+4]-v)**2)
      if(d<best){best=d;winner=j*W+i}
    }
    const p=6*winner
    sums[p]+=l;sums[p+1]+=a;sums[p+2]+=b;sums[p+3]+=u;sums[p+4]+=v;sums[p+5]++
   }
   for(let i=0;i<N;i++){
     let count=sums[i*6+5]
     for(let c=0;c<5;c++)next[5*i+c]=count?sums[6*i+c]/count:center[5*i+c]
   }
   for(let i=0;i<N;i++){
     const p=i*5,x=i%W,y=i/W|0,neighbors=[]
     if(x)neighbors.push(i-1)
     if(x+1<W)neighbors.push(i+1)
     if(y)neighbors.push(i-W)
     if(y+1<H)neighbors.push(i+W)
     let ax=0,ay=0,v=1,l=next[p],a=next[p+1],b=next[p+2]
     for(const q of neighbors){
       const j=q*5,d=(next[p]-next[j])**2+(next[p+1]-next[j+1])**2+(next[p+2]-next[j+2])**2
       const f=.26*Math.exp(-d/180)
       v+=f;l+=next[j]*f;a+=next[j+1]*f;b+=next[j+2]*f
       ax+=next[j+3];ay+=next[j+4]
     }
     l/=v;a/=v;b/=v
     const best=near(l,a,b),mapped=colors[best],coupling=.2+.1*pass
     edge[i]=best
     center[p]=l*(1-coupling)+mapped[0]*coupling
     center[p+1]=a*(1-coupling)+mapped[1]*coupling
     center[p+2]=b*(1-coupling)+mapped[2]*coupling
     center[p+3]=.60*next[p+3]+.40*ax/neighbors.length
     center[p+4]=.60*next[p+4]+.40*ay/neighbors.length
   }
 }
 return edge
}
export async function quantize(source){
 const {crop,bounds,width,height}=await sourceImage(source)
 const {simple,features,center}=prepare(crop)
 const edge=refine(features,center)
 return {simple,edge,width,height,bounds}
}
export function metadata(photo,i,bounds,mode,actor='rider'){
 return {index:i,id:photo.slug+'-'+mode+'-'+actor,source:photo.openID,split:'eval_only',
         actor,action:photo.slug==='polo'?'playing bicycle polo':'riding a bicycle',
         mode,width:W,height:H,crop:bounds,rights:'../rights.json',sourceTitle:photo.title,author:photo.author,license:photo.license,page:photo.page}
}
export function save(name,rows,maps,masks){
 const dir='out/'+name
 fs.mkdirSync(dir,{recursive:true})
 const emit=(key,bytes)=>{
   const file=dir+'/'+key
   if(fs.existsSync(file)&&fs.readFileSync(file).equals(bytes))return
   fs.writeFileSync(file,bytes)
 }
 const data=Buffer.concat(maps)
 assert(data.length===rows.length*N&&data.every(v=>v<16))
 emit('scenes.u8',data)
 emit('rows.jsonl',Buffer.from(rows.map(r=>JSON.stringify(r)).join('\n')+'\n'))
 const rec={name,count:rows.length,shape:[rows.length,H,W],sha256:digest(data)}
 if(masks){
   const labels=Buffer.concat(masks)
   assert(labels.length===data.length&&labels.every(v=>v<=2))
   emit('masks.u8',labels);rec.maskSha256=digest(labels)
 }
 return rec
}
if(import.meta.url.endsWith('/'+process.argv[1]?.split(/[\\/]/).at(-1))){
 const names=['simple','edge'],photos=json('out/rights.json').photos
 const data=[]
 for(const photo of photos)data.push(await quantize(photo))
 write('out/palette.json',palette)
 for(const name of names){
   const rows=photos.map((photo,i)=>metadata(photo,i,data[i].bounds,name))
   console.log(save(name,rows,data.map(x=>x[name])))
 }
}
