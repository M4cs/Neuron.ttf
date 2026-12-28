import {file,plan} from './plan.mjs'
import fs from 'node:fs'
import {deflateSync} from 'node:zlib'
const palette=[...plan.palette,[247,239,218]]
function u32(n){const v=Buffer.alloc(4);v.writeUInt32BE(n>>>0);return v}
function crc(b){
 let n=-1
 for(const q of b){n^=q;for(let j=0;j<8;j++)n=(n>>>1)^(-(n&1)&0xedb88320)}
 return n^-1
}
function png(name,w,h,bytes){
 const group=(t,b)=>{const data=Buffer.concat([Buffer.from(t),b]);return Buffer.concat([u32(b.length),data,u32(crc(data))])}
 fs.writeFileSync(file(name+'.png'),Buffer.concat([
  Buffer.from('89504e470d0a1a0a','hex'),group('IHDR',Buffer.concat([u32(w),u32(h),Buffer.from([8,2,0,0,0])])),
  group('IDAT',deflateSync(bytes,{level:8})),group('IEND',Buffer.alloc(0))]))
}
function plots(name,tiles,nx,rect,z){
 const [x0,y0,cw,ch]=rect,w=nx*cw*z,h=Math.ceil(tiles.length/nx)*ch*z
 const data=Buffer.alloc((w*3+1)*h)
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){
   const u=Math.floor(x/z),v=Math.floor(y/z),ix=Math.floor(v/ch)*nx+Math.floor(u/cw)
   const p=(v%ch+y0)*48+u%cw+x0,n=tiles[ix]?.[p]??16,k=y*(w*3+1)+1+x*3
   let color=palette[n]
   if(n===16&&(Math.floor(v/ch)+Math.floor(u/cw))%2===1)color=[233,222,198]
   data[k]=color[0];data[k+1]=color[1];data[k+2]=color[2]
 }
 png(name,w,h,data)
}


const key=process.argv.includes('--ramen')?'ramen':process.argv.includes('--extras')?'extras':'props'
const source=(process.argv.includes('--preview')?'sample-':'out-')+key
const bank=fs.readFileSync(file(source+'/objects.u8')),tiles=[]
for(let i=0;i<bank.length;i+=48*48)tiles.push(bank.subarray(i,i+48*48))
plots(key,tiles,key!=='props'?4:12,[0,0,48,48],key!=='props'?4:2)
for(let i=0;i<tiles.length;i+=24)plots(key+'-'+(i/24+1),tiles.slice(i,i+24),4,[0,0,48,48],4)
