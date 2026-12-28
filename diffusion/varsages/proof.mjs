// Numerical proof rasterizer. Draw the validated grid of glyph inks exactly.
// No game logic, denoising, or prompt interpretation occurs in this file.
import fs from 'node:fs'
import {crc32,deflateSync} from 'node:zlib'
import assert from 'node:assert/strict'
const base=process.argv.includes('--pilot')?'pilot':'out'
const data=fs.readFileSync(base+'/heads.u8')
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
function proof(name,labels,raw,width,height,scale,cols,back){
 const step=width*scale+12,down=height*scale+38,w=step*cols+12,h=down*Math.ceil(labels.length/cols)+12
 const buffer=Buffer.alloc((w*3+1)*h)
 const paper=[246,243,232],line=[39,32,57],accent=[167,65,29]
 function box(x,y,u,v,c){
   for(let j=y;j<y+v;j++)for(let i=x;i<x+u;i++){
     const at=j*(3*w+1)+3*i+1
     buffer[at]=c[0];buffer[at+1]=c[1];buffer[at+2]=c[2]
   }
 }
 function label(x,y,str,c){
   for(const ch of str.toUpperCase()){
     glyphs[ch].forEach((r,j)=>{for(let i=0;i<5;i++)if(r&(16>>i))box(x+i*2,y+j*2,2,2,c)})
     x+=12
   }
 }
 box(0,0,w,h,paper)
 for(const [i,txt] of labels.entries()){
   const x=12+step*(i%cols),y=12+down*Math.floor(i/cols)
   label(x,y+3,txt,i===3?accent:line)
   box(x,y+26,width*scale,height*scale,back)
   for(let j=0;j<height;j++)for(let k=0;k<width;k++){
     const n=raw[(i*height+j)*width+k]
     if(n<16)box(x+k*scale,y+26+j*scale,scale,scale,palette[n])
   }
 }
 const hdr=Buffer.concat([u32(w),u32(h),Buffer.from([8,2,0,0,0])])
 fs.writeFileSync(base+'/'+name+'.png',Buffer.concat([Buffer.from('89504e470d0a1a0a','hex'),chunk('IHDR',hdr),chunk('IDAT',deflateSync(buffer)),chunk('IEND',Buffer.alloc(0))]))
}
proof('heads',rows.map(r=>r.design+(r.split==='test'?' / Held':'')),data,80,72,4,4,[58,61,88])
if(process.argv.includes('--poses')){
 const obj=JSON.parse(fs.readFileSync(0,'utf8'))
 for(const q of obj)proof(q.name,q.labels,Buffer.from(q.data,'base64'),q.w,q.h,q.scale,q.cols,[199,220,218])
}
