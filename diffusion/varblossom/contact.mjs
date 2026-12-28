// Train-only numerical contact sheets for local segmentation review.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import {deflateSync} from 'node:zlib'
const root='E:/Glyphs/Neuron-Research/',source=root+'flowers',home=root+'blossom'
const folder=process.argv[2]??'pilot'
if(!['stemstudy','stems','pilot','first','final','full','v2','ring','adds','.','clean'].includes(folder))throw Error(folder)
const loc=home+'/'+folder
const pixel=source+'/pixels.npy'
const read=k=>JSON.parse(fs.readFileSync(k,'utf8'))
function npy(k,stride){
 const fd=fs.openSync(k,'r'),h=Buffer.alloc(12);fs.readSync(fd,h,0,h.length,0)
 if(h[0]!==147||h.subarray(1,6).toString()!=='NUMPY')throw Error(k)
 const off=h[6]===1?10+h.readUInt16LE(8):12+h.readUInt32LE(8)
 return index=>{const b=Buffer.alloc(stride);assert(fs.readSync(fd,b,0,b.length,off+index*stride)===stride);return b}
}
const all=read(source+'/rows.json')
const X=npy(pixel,128*192*3)
const sketch=folder==='pilot',stems=folder==='stems'||folder==='stemstudy'
const B=stems?npy(loc+'/bloom.npy',128*192):null
const A=npy(loc+'/'+(sketch?'masks':'alpha')+'.npy',128*192)
const rows=sketch?read(loc+'/rows.json'):fs.readFileSync(loc+'/ranked.jsonl','utf8').trim().split('\n').map(s=>JSON.parse(s))
const cats=['sunflowers','daisy','dandelion','roses','tulips']
function u32(n){const v=Buffer.alloc(4);v.writeUInt32BE(n>>>0);return v}
function crc(b){
 let n=-1
 for(const q of b){n^=q;for(let j=0;j<8;j++)n=(n>>>1)^(-(n&1)&0xedb88320)}
 return n^-1
}
function png(name,w,h,bytes){
 const group=(t,b)=>{const data=Buffer.concat([Buffer.from(t),b]);return Buffer.concat([u32(b.length),data,u32(crc(data))])}
 fs.writeFileSync(loc+'/'+name+'.png',Buffer.concat([
  Buffer.from('89504e470d0a1a0a','hex'),group('IHDR',Buffer.concat([u32(w),u32(h),Buffer.from([8,2,0,0,0])])),
  group('IDAT',deflateSync(bytes,{level:8})),group('IEND',Buffer.alloc(0))]))
}

function render(name,list,cols,scale,mode){
 const pair=mode==='pair',rect=mode==='full'||stems
 const tw=rect?192*(pair?2:1):scale*(pair?2:1),th=rect?128:scale
 const W=cols*tw,H=th*Math.ceil(list.length/cols)
 const bytes=Buffer.alloc((W*3+1)*H)
 for(let slot=0;slot<list.length;slot++){
  const q=list[slot];assert(q.split==='train'&&all[q.index].split==='train'&&all[q.index].category===q.category)
  const x=X(q.index),a=A(q.maskIndex),b=stems?B(q.maskIndex):null
  const sx=(slot%cols)*tw,sy=Math.floor(slot/cols)*th
  const zoom=q.radius/(.392*scale)
  for(let y=0;y<th;y++)for(let u=0;u<tw;u++){
   const v=u%scale
   const ix=rect?u%192:Math.round(q.cx+(v-.5*(scale-1))*zoom)
   const iy=rect?y:Math.round(q.cy+(y-.5*(scale-1))*zoom)
   const inside=ix>=0&&iy>=0&&ix<192&&iy<128
   const j=iy*192+ix
   const alpha=inside?(sketch?a[j]:stems&&mode!=='mask'?Math.max(.52*b[j],a[j])/255:a[j]/255):0
   const point=(y+sy)*(W*3+1)+1+(u+sx)*3
   for(let c=0;c<3;c++){
    const wall=[28,30,41][c],p=inside?x[j*3+c]:wall
    bytes[point+c]=mode==='mask'?Math.round(alpha*255):(pair&&u<scale)||(rect&&!pair)?p:Math.round(p*alpha+wall*(1-alpha))
   }
  }
 }
 png(name,W,H,bytes)
}
function choose(n,which,variant){
 return cats.filter(c=>rows.some(r=>r.category===c)).flatMap(c=>{
  const q=rows.filter(r=>r.category===c).sort((a,b)=>b.score-a.score)
  if(which==='fence')return q.slice(-n)
  if(which==='quant')return Array.from({length:n},(_,i)=>q[Math.floor((q.length-1)*i/(n-1))])
  return q.slice(which,which+n)
 })
}
const req=process.argv[3]??'pair',pos=process.argv[4]??'0'
const which=pos==='fence'||pos==='quant'?pos:Number(pos)
const side=stems?192:req==='pair'?112:req==='full'?192:108
const count=stems?(req==='pair'?3:6):req==='pair'?6:req==='full'?7:12
const tiles=stems&&pos!=='all'?rows.sort((a,b)=>b.score-a.score).slice(which,which+count*5):pos==='all'?rows:pos.startsWith('page')?rows.slice(Number(pos.slice(4))*count*5,(Number(pos.slice(4))+1)*count*5):choose(count,which)
render(req+'-'+pos,tiles,count,side,req)
console.log(req,pos,tiles.length)
