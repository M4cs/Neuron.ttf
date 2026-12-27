// Native embedded bitmap strike for photographs and transparent sprites.
// Each image is a normal sbix glyph. State and placement still use GSUB/GPOS.
import {invariant,Bytes} from './binary.mjs'

const raw=txt=>{
  if(typeof Buffer!=='undefined')return Uint8Array.from(Buffer.from(txt,'base64'))
  const bin=atob(txt),data=new Uint8Array(bin.length)
  for(let i=0;i<data.length;i++)data[i]=bin.charCodeAt(i)
  return data
}
function sizeOf(data){
 const d=new DataView(data.buffer,data.byteOffset,data.length)
 if(data.length>32&&d.getUint32(0)===0x89504e47&&d.getUint32(4)===0x0d0a1a0a&&d.getUint32(12)===0x49484452){
    return {format:'png ',w:d.getUint32(16),h:d.getUint32(20)}
 }
 if(data.length>32&&d.getUint16(0)===0xffd8){
    for(let p=2;p<data.length-10;){
       if(data[p++]!==255)break
       while(data[p]===255)p++
       const op=data[p++]
       if([192,193,194].includes(op)){
          return {format:'jpg ',w:d.getUint16(p+5),h:d.getUint16(p+3)}
       }
       const len=d.getUint16(p)
       if(len<2||op===0xda||op===0xd9)break
       p+=len
    }
 }
 throw Error('Expected a PNG or JPEG sprite')
}
export function bitmap(src,name){
 invariant(typeof src==='string'&&src.length<=12000000,'Choose a base64 PNG or JPEG up to 9 MB for '+name)
 const bytes=raw(src),{w,h,format}=sizeOf(bytes)
 invariant(w>0&&h>0&&w<=6144&&h<=2048&&w*h<=5000000,'Sprite dimensions are outside the limit for '+name)
 return {w,h,format,bytes}
}
export function strike(images,n,em){
 const records=new Bytes(),out=new Bytes()
 out.u16(1).u16(1).u32(1).u32(12).u16(em).u16(72)
 const first=4+(n+1)*4
 for(let g=0;g<n;g++){
    out.u32(first+records.length)
    const image=images.get(g)
    if(image)records.u16(0).u16(em-image.h).tag(image.format).blob(image.bytes)
 }
 out.u32(first+records.length)
 return out.blob(records.finish()).finish()
}

// A small indexed PNG writer for code-created HUD layers on a bitmap stage.
// PNG chunk CRC and zlib framing use the standard byte layout.
const lookup=Uint32Array.from({length:256},(_,x)=>{
  for(let k=0;k<8;k++)x=x&1?(x>>>1)^0xedb88320:x>>>1
  return x
})
function chunk(png,name,payload){
 const b=new Bytes().tag(name).blob(payload).finish()
 let crc=0xffffffff
 for(const x of b)crc=lookup[(crc^x)&255]^(crc>>>8)
 png.u32(payload.length).blob(b).u32(~crc)
}
function zlibRaw(plain){
 const b=new Bytes()
 b.u8(120).u8(1)
 let a=1,c=0
 for(let i=0;i<plain.length;i+=65535){
    const piece=plain.subarray(i,i+65535),m=piece.length
    b.u8(i+m===plain.length?1:0).u8(m).u8(m>>8).u8(~m).u8((~m)>>8).blob(piece)
    for(const val of piece){a=(a+val)%65521;c=(c+a)%65521}
 }
 return b.u32((c<<16)|a).finish()
}
export function hudPNG(width,rects){
 let w=width,h=1
 const palette=new Map([['#00000000',0]])
 for(const [x,y,a,b,col] of rects){
    w=Math.max(w,x+a);h=Math.max(h,y+b)
    if(!palette.has(col))palette.set(col,palette.size)
 }
 invariant(palette.size<=256,'A generated bitmap layer needs 255 colours or fewer')
 const bits=palette.size<=2?1:palette.size<=4?2:palette.size<=16?4:8
 const stride=1+Math.ceil(w*bits/8)
 const rows=new Uint8Array(stride*h),mask=(1<<bits)-1
 for(const [x,y,a,b,col] of rects){
    const n=palette.get(col)
    for(let j=y;j<y+b;j++)for(let i=x;i<x+a;i++){
       const offset=j*stride+1+Math.floor(i*bits/8),shift=8-bits-(i*bits%8)
       rows[offset]=(rows[offset]&~(mask<<shift))|(n<<shift)
    }
 }
 const rgb=new Bytes(),alpha=new Bytes()
 for(const s of palette.keys()){
    const value=Number.parseInt(s.slice(1,7),16)
    rgb.u8(value>>>16).u8(value>>>8).u8(value)
    alpha.u8(s.length===9?Number.parseInt(s.slice(-2),16):255)
 }
 const png=new Bytes().u32(0x89504e47).u32(0x0d0a1a0a)
 chunk(png,'IHDR',new Bytes().u32(w).u32(h).u8(bits).u8(3).zero(3).finish())
 chunk(png,'PLTE',rgb.finish())
 chunk(png,'tRNS',alpha.finish())
 chunk(png,'IDAT',zlibRaw(rows))
 chunk(png,'IEND',new Uint8Array())
 return {w,h,format:'png ',bytes:png.finish()}
}
