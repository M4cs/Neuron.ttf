// Synthetic training distribution for the first codec test. Only indexed
// art and the fitted pose map are inputs here. No sprite, coordinates,
// reconstruction or source image is accepted by the font compiler.
import fs from 'node:fs'
import {fileURLToPath} from 'node:url'
import {createHash} from 'node:crypto'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const read=path=>JSON.parse(fs.readFileSync(path))
const rgb=('130f27 241936 392447 563151 894362 b85169 ec6877 ff9672 ffc071 fff1b1 fff9e6 d1d6de 8999b4 515774 28274a 1a2042 '+
 '152f5c 234797 386dcd 53acf3 87f0f0 164859 217781 37aba2 a4dc83 412336 733538 b75937 f19443 981735 eb3245 ff7954').split(' ')
const palette=rgb.map(s=>[...Buffer.from(s,'hex')])
const near=([r,g,b])=>palette.map(([x,y,z])=>(r-x)**2+1.3*(g-y)**2+(b-z)**2).reduce((a,v,i)=>a.d<v?a:{i,d:v},{d:Infinity}).i
const figures=Object.fromEntries([...read('../atelier/cast84.json'),...read('../verbqa/subjects/out/vehicles84.json')].map(({name,shape:[n,pal,arr]})=>
  [name,{n,ink:[-1,...pal.map(near)],raw:Buffer.from(arr,'base64')}]))
const motion=read('../atelier/motion.json'),delta=Buffer.from(motion.fields.learned,'base64')
const fit=read('../contactlearn/riders.json'),mounts=read('../verbqa/subjects/out/mounts.json')
const xi=(i,j,k)=>delta.readInt16LE(4*(84*j+i)+2*k)/motion.units
const M=96,H=64,S=M*H
let randstate=10101
const next=()=>{randstate=(Math.imul(randstate,1664525)+1013904223)>>>0;return (randstate>>>4)/268435456}
const pick=n=>Math.floor(n*next())
const int=Math.round,abs=Math.abs
const actors=['toad','fox','cat','robot']
const verbs=['driving a car','riding a motorcycle','on a journey']
const keys=actors.flatMap(actor=>verbs.map((action,i)=>({actor,action,prompt:'a '+actor+' '+action,kind:i})))
const days=['mesa','fir','downtown','coast','snow','islands']
const ramps=[
 [3,5,6,7,8,9,3,2,15,0],[16,17,18,19,20,10,17,16,21,0],
 [15,14,3,4,6,7,4,3,14,0],[16,18,19,20,10,9,23,22,21,0],
 [17,18,19,11,10,10,12,13,14,15],[4,6,7,8,9,10,17,16,15,0]
]
const canvas=Buffer.alloc(S),layer=Buffer.alloc(S)
function fill(x,y,w,h,i){
 for(let b=Math.max(0,y);b<Math.min(H,y+h);b++)canvas.fill(i,b*M+Math.min(M,Math.max(0,x)),b*M+Math.max(0,Math.min(x+w,M)))
}
function point(x,y,i){if(x>=0&&x<M&&y>=0&&y<H)canvas[y*M+x]=i}
function disc(cx,cy,r,k){
 for(let y=-r;y<=r;y++){const u=Math.floor(Math.sqrt(r*r-y*y));fill(cx-u,cy+y,2*u+1,1,k)}
}
function background(scene,side,drive){
 const g=ramps[scene],sky=drive?43:48
 const glare=side?72:22
 for(let y=0;y<H;y++)fill(0,y,M,1,g[Math.min(4,Math.floor((y+6)*.106))])
 for(let j=0;j<30;j++){
  const x=pick(96),y=pick(17)
  point(x,y,g[pick(2)+2])
 }
 const cx=glare+pick(5)-2,cy=15+pick(3)
 disc(cx,cy,scene===1?8:11,g[5])
 if(scene===1)disc(cx-4,cy-2,7,g[1])
 for(let j=0;j<6;j++){
   const x=pick(122)-18,y=4+pick(21)
   fill(x,y,4+pick(14),1,g[Math.min(4,Math.floor((y+5)*.106)+1)])
 }
 for(let j=0;j<3;j++){
   const y0=22+j*7
   let p=pick(5)
   for(let x=0;x<M;x++){
     const y=y0+int(6*Math.sin(x*(.079+j*.02)+scene+j*.87)+3.3*Math.sin(x*.245+scene*.6+j*.44)+(p-2)*.5)
     fill(x,y,1,H,g[6+j])
     if((scene===4||scene===0)&&j===0)fill(x,y,1,2+pick(2),scene===4?10:7)
     if(pick(7)===1)p=pick(5)
   }
 }
 if(scene===2){
   for(let x=-3;x<96;){
     const w=5+pick(6),h=8+pick(18)
     fill(x,sky-h,w,h,14);fill(x+2,sky-h-2,w-4,2,14)
     if(pick(3)<1)fill(x+3,sky-h-6,1,6,14)
     for(let y=sky-h+2;y<sky-1;y+=3)for(let a=x+1;a<x+w-1;a+=3)point(a,y,[7,9,4,3,19][pick(5)])
     x+=w+1
   }
 }else if([1,4].includes(scene)){
   for(let x=0;x<99;x+=3+pick(7)){
     const h=11+pick(19)
     for(let a=0;a<h;a++){
        let w=Math.floor(a*.18+(a%5)*.5)-1
        w=Math.max(0,w)
        fill(x-w,sky-h+a,w*2+1,1,g[9])
     }
   }
 }else if([3,5].includes(scene)){
    fill(0,32,M,sky-32,g[scene===3?6:7])
    for(let y=33;y<sky;y+=2){
       fill(glare-4-pick(5),y,7+pick(10),1,g[4])
       for(let j=0;j<7;j++)fill(pick(M),y,1+pick(5),1,g[scene===3?7:1])
    }
 }
 fill(0,sky-1,M,H-sky+1,g[9])
 if(drive){
    fill(0,sky,M,1,scene===1?22:5);fill(0,sky+3,M,1,13)
    fill(0,sky+4,M,H,14)
    for(let x=pick(8)-7;x<96;x+=22)fill(x,H-4,12,2,scene===1?11:9)
 }else{
    for(let j=0;j<50;j++){
       let x=pick(M),y=sky+pick(H-sky)
       fill(x,y,1+pick(7),1,g[8]); if(x<27||x>67)point(x,y-1,[9,7,23,30][pick(4)])
    }
 }
}
function subject(key,frame,code,flip,seat,variant) {
 const {raw,ink,n}=figures[key]
 const [cx,cy,z]=frame, R=fit[key.slice(6)]
 const sensor=H*.873*z/1000
 for(let y=0;y<H;y++)for(let x=0;x<M;x++){
    let a=((flip?M-1-x:x)+.5-cx*M*.001)/sensor,b=(y+.5-cy*H*.001)/sensor
    if(abs(a)>.57||abs(b)>.57)continue
    if(seat){
        const [ax,ay,bx,by,s]=R
        a=(ax-.5)*1.5/.873+(a-(bx-.5)*1.5/.873)/s
        b=(ay-.5)/.873+(b-(by-.5)/.873)/s
    }
    let u=(a+.5)*n,v=(b+.5)*n
    if(seat&&u>=0&&v>=0&&u<n&&v<n){
       const ix=Math.floor(u),iy=Math.floor(v)
       u+=xi(ix,iy,0);v+=xi(ix,iy,1)
    }
    if(u<0||v<0||u>=n||v>=n)continue
    const q=raw[Math.floor(v)*n+Math.floor(u)]
    if(!q)continue
    let k=ink[q]
    if(key==='vintage-roadster'&&q>=5) k=[[29,30,31],[16,18,19],[21,22,23],[26,28,9],[29,30,31],[17,19,20]][variant][q-5]
    if(key.includes('toad'))k=[0,0,17,26,27,19,8,9][q]
    if(key.includes('fox'))k=[0,0,25,26,22,27,28,9][q]
    canvas[y*M+x]=k
    layer[y*M+x]=code
 }
}
const out=process.argv[2]||'pilot',n=Number(process.argv[3]||40)
if(!Number.isInteger(n)||n<4||n>2048)throw Error('bad view count')
fs.mkdirSync(out,{recursive:true})
const scenes=fs.openSync(out+'/scenes.u8','w'),masks=fs.openSync(out+'/masks.u8','w')
const rows=[]
for(const [j,key] of keys.entries())for(let variant=0;variant<12;variant++)for(let rep=0;rep<n;rep++){
 const {actor,action,prompt,kind}=key
 const seed=(0x970d2bb3+Math.imul(104729,rows.length+1))>>>0
 randstate=seed
 layer.fill(0)
 const scene=variant>>1,flip=!!(variant&1)
 background(scene,flip,kind!==2)
 if(kind===2){
    fill(24,55,48,3,14)
    subject('explorer-'+actor,[500,501,955],1,flip,false,scene)
 }else{
    const m=mounts[kind===0?0:2]
    fill(11,53,74,3,0)
    for(const side of [...m.order].reverse()){
       if(side===0)subject('craft-'+actor,m.a,1,flip,true,scene)
       else subject(m.name,m.b,2,flip,false,scene)
    }
 }
 fs.writeSync(scenes,canvas);fs.writeSync(masks,layer)
 rows.push({id:rows.length,split:rep<n*.8?'train':'test',actor,action,prompt,family:'pilot',setting:days[scene],facing:flip?'right':'left',seed})
}
fs.closeSync(scenes);fs.closeSync(masks)
fs.writeFileSync(out+'/rows.jsonl',rows.map(k=>JSON.stringify(k)).join('\n')+'\n')
fs.writeFileSync(out+'/palette.json',JSON.stringify(palette)+'\n')
const hash=path=>createHash('sha256').update(fs.readFileSync(path)).digest('hex')
const files=['rows.jsonl','palette.json','scenes.u8','masks.u8']
fs.writeFileSync(out+'/inputs.json',JSON.stringify(Object.fromEntries(files.map(f=>[f,hash(out+'/'+f)])),null,2)+'\n')
console.log(rows.length,'views',keys.length,'prompts',hash(out+'/scenes.u8'))
