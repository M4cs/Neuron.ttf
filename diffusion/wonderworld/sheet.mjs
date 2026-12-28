import fs from 'node:fs'
import {deflateSync} from 'node:zlib'
import {palette} from './ink.mjs'
const crcTable=Uint32Array.from({length:256},(_,x)=>{for(let i=0;i<8;i++)x=x&1?0xedb88320^(x>>>1):x>>>1;return x>>>0})
function u32(n){const b=Buffer.alloc(4);b.writeUInt32BE(n>>>0);return b}
function chunk(name,data){
 const p=Buffer.concat([Buffer.from(name),data])
 let crc=0xffffffff
 for(const v of p)crc=crcTable[(crc^v)&255]^(crc>>>8)
 return Buffer.concat([u32(data.length),p,u32(~crc)])
}
export function png(path,w,h,pix,pal=palette){
 const out=Buffer.alloc((w+1)*h)
 for(let j=0;j<h;j++)pix.copy(out,j*(w+1)+1,j*w,j*w+w)
 const header=Buffer.concat([u32(w),u32(h),Buffer.from([8,3,0,0,0])])
 fs.writeFileSync(path,Buffer.concat([Buffer.from([137,80,78,71,13,10,26,10]),chunk('IHDR',header),chunk('PLTE',Buffer.from(pal.flat())),chunk('IDAT',deflateSync(out,{level:9})),chunk('IEND',Buffer.alloc(0))]))
}
export function sheet(path,items,cols=3,zoom=2,gap=6){
 const w=cols*(192*zoom+gap)+gap,h=Math.ceil(items.length/cols)*(128*zoom+gap)+gap
 const data=Buffer.alloc(w*h,16)
 for(const [i,b] of items.entries()){
    const x=gap+(i%cols)*(192*zoom+gap),y=gap+Math.floor(i/cols)*(128*zoom+gap)
    const s=zoom*(192/b.W)
    for(let j=0;j<b.H;j++)for(let k=0;k<b.W;k++)
     for(let dy=0;dy<s;dy++){
       const t=(y+j*s+dy)*w+x+k*s
       data.fill(b.img[j*b.W+k],t,t+s)
     }
 }
 png(path,w,h,data,[...palette,[9,8,20]])
}
