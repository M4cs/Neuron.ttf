// Numerical proof rasterizer. Draw the validated grid of glyph inks exactly.
// No game logic, denoising, or prompt interpretation occurs in this file.
import fs from 'node:fs'
import {crc32,deflateSync} from 'node:zlib'
import assert from 'node:assert/strict'
const base=process.argv.includes('--pilot')?'pilot':'out'
const data=fs.readFileSync(base+'/scenes.u8')
const rows=fs.readFileSync(base+'/rows.jsonl','utf8').trim().split('\n').map(JSON.parse)
const {palette}=JSON.parse(fs.readFileSync('plan.json','utf8'))
const glyphs={
 A:[14,17,17,31,17,17,17],B:[30,17,17,30,17,17,30],C:[15,16,16,16,16,16,15],D:[30,17,17,17,17,17,30],
 E:[31,16,16,30,16,16,31],F:[31,16,16,30,16,16,16],G:[15,16,16,23,17,17,15],H:[17,17,17,31,17,17,17],
 I:[31,4,4,4,4,4,31],J:[7,2,2,2,2,18,12],K:[17,18,20,24,20,18,17],L:[16,16,16,16,16,16,31],
 M:[17,27,21,21,17,17,17],N:[17,25,25,21,19,19,17],O:[14,17,17,17,17,17,14],P:[30,17,17,30,16,16,16],
 Q:[14,17,17,17,21,18,13],R:[30,17,17,30,20,18,17],S:[15,16,16,14,1,1,30],T:[31,4,4,4,4,4,4],
 U:[17,17,17,17,17,17,14],V:[17,17,17,17,17,10,4],W:[17,17,17,21,21,27,17],X:[17,17,10,4,10,17,17],
 Y:[17,17,17,10,4,4,4],Z:[31,1,2,4,8,16,31],
 0:[14,17,19,21,25,17,14],1:[4,12,4,4,4,4,14],2:[14,17,1,6,8,16,31],3:[30,1,1,14,1,1,30],
 4:[2,6,10,18,31,2,2],5:[31,16,16,30,1,1,30],6:[14,16,16,30,17,17,14],7:[31,1,2,4,8,8,8],
 8:[14,17,17,14,17,17,14],9:[14,17,17,15,1,1,14],
 ' ':[0,0,0,0,0,0,0],'.':[0,0,0,0,0,12,12],'/':[1,1,2,4,8,16,16],'-':[0,0,0,31,0,0,0]
}
const u32=v=>{const b=Buffer.alloc(4);b.writeUInt32BE(v);return b}
const chunk=(sig,b)=>{const a=Buffer.concat([Buffer.from(sig),b]);return Buffer.concat([u32(b.length),a,u32(crc32(a))])}
function proof(name,records,scale){
 const pad=12,width=144*scale,height=96*scale,w=4*width+5*pad,h=(height+28)*records.length/4+pad+30
 const buffer=Buffer.alloc((w*3+1)*h)
 const paper=[245,241,227],line=[39,32,57],accent=[169,64,37]
 function box(x,y,u,v,c){
   for(let j=y;j<y+v;j++)for(let i=x;i<x+u;i++){
     const k=j*(3*w+1)+3*i+1
     buffer[k]=c[0];buffer[k+1]=c[1];buffer[k+2]=c[2]
   }
 }
 function txt(x,y,s,c,z=1){
   for(const ch of s.toUpperCase()){
     glyphs[ch].forEach((r,j)=>{for(let i=0;i<5;i++)if(r&(16>>i))box(x+i*z,y+j*z,z,z,c)})
     x+=6*z
   }
 }
 box(0,0,w,h,paper);box(0,0,w,29,line)
 for(let j=0;j<4;j++)txt(pad+(width+pad)*j,10,j===3?'Held design':'Training '+(j+1),paper,scale)
 for(const [i,r] of records.entries()){
   const x=pad+(width+pad)*(i%4),y=36+Math.floor(i/4)*(28+height)
   txt(x,y,((r.name==='rhinoceros'?'rhino':r.name)+' / '+r.design).slice(0,Math.floor((width+pad-4)/6)),r.layout===3?accent:line)
   for(let v=32;v<128;v++)for(let u=24;u<168;u++){
     const c=data[24576*r.id+192*v+u]
     if(c<16)box(x+(u-24)*scale,y+13+(v-32)*scale,scale,scale,palette[c])
   }
 }
 const hdr=Buffer.concat([u32(w),u32(h),Buffer.from([8,2,0,0,0])])
 fs.writeFileSync(base+'/'+name+'.png',Buffer.concat([Buffer.from('89504e470d0a1a0a','hex'),chunk('IHDR',hdr),chunk('IDAT',deflateSync(buffer)),chunk('IEND',Buffer.alloc(0))]))
}
proof('gallery',rows,1)
for(let j=0;j<rows.length;j+=16)proof('sheet'+(j/16+1),rows.slice(j,j+16),2)
