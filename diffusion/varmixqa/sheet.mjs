// Numerical proof rasterizer. Draw the validated grid of glyph inks exactly.
// No game logic, denoising, or prompt interpretation occurs in this file.
import fs from 'node:fs'
import {crc32,deflateSync} from 'node:zlib'
import assert from 'node:assert/strict'
const data=JSON.parse(fs.readFileSync(0,'utf8'))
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
function sheet(file,rows,k){
 const pad=18,step=192*k,top=54,hi=128*k+47,W=3*step+pad*4,H=top+rows.length*hi
 const bg=[246,244,237],dark=[27,29,39],accent=[189,59,27]
 const stride=1+3*W,bytes=Buffer.alloc(stride*H)
 function put(x,y,col){const i=y*stride+1+x*3;bytes[i]=col[0];bytes[i+1]=col[1];bytes[i+2]=col[2]}
 function rect(x,y,w,h,col){for(let j=y;j<y+h;j++)for(let i=x;i<x+w;i++)put(i,j,col)}
 function text(x,y,str,col=dark,z=2){
  assert(x+str.length*6*z<=W)
  for(const ch of str.toUpperCase()){
   glyphs[ch].forEach((r,j)=>{for(let i=0;i<5;i++)if(r & (16>>i))rect(x+i*z,y+j*z,z,z,col)})
   x+=6*z
  }
 }
 rect(0,0,W,H,bg)
 rect(0,0,W,top-8,dark)
 data.headers.forEach((tag,i)=>text(pad+(step+pad)*i,17,tag,bg))
 rows.forEach(({text:prompt,frames},i)=>{
  const y=top+hi*i
  text(pad,y+9,String(i+1).padStart(2,'0'),accent)
  text(pad+42,y+9,prompt)
  frames.forEach((frame,s)=>{
   const w=192,h=128,scale=k
   if(!frame){
    const x=pad+(pad+step)*s
    rect(x,y+34,step,128*scale,[228,222,206])
    text(x+18,y+34+64*scale-20,'Older Cast driver',dark)
    text(x+18,y+34+64*scale+8,'No matched source',accent)
    return
   }
   const raw=Buffer.from(frame,'base64')
   assert.equal(raw.length,w*h*3)
   for(let j=0;j<h;j++)for(let i=0;i<w;i++){
    const a=(j*w+i)*3
    rect(pad+(pad+step)*s+i*scale,y+34+j*scale,scale,scale,raw.subarray(a,a+3))
   }
  })
 })
 const head=Buffer.concat([u32(W),u32(H),Buffer.from([8,2,0,0,0])])
 fs.writeFileSync(file+'.png',Buffer.concat([Buffer.from('89504e470d0a1a0a','hex'),chunk('IHDR',head),chunk('IDAT',deflateSync(bytes,{level:9})),chunk('IEND',Buffer.alloc(0))]))
}
sheet(data.name,data.rows,2)
