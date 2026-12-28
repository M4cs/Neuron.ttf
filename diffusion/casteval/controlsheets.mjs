// Lossless diagnostic PNGs of the offline source and reconstruction arrays.
// Only controls use this encoder. Both free samples remain real font text.
import fs from 'node:fs'
import {crc32,deflateSync} from 'node:zlib'
import {fileURLToPath} from 'node:url'
import {palette} from '../caststudy/split.mjs'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const int=x=>{const b=Buffer.alloc(4);b.writeUInt32BE(x);return b}
function chunk(kind,data) {
  const buf=Buffer.concat([Buffer.from(kind),data])
  return Buffer.concat([int(data.length),buf,int(crc32(buf))])
}
const [scale,...frames]=process.argv.slice(2).map(Number)
const w=96*scale,h=64*scale,n=w*h
const out={}
for (const kind of ['replay','replayed']) {
  const bytes=fs.readFileSync(kind+'-'+scale+'.u8')
  out[kind]=frames.map(i=>{
    const data=Buffer.alloc((w+1)*h)
    for(let y=0;y<h;y++)bytes.copy(data,y*(w+1)+1,i*n+y*w,i*n+(y+1)*w)
    const header=Buffer.concat([int(w),int(h),Buffer.from([8,3,0,0,0])])
    return Buffer.concat([Buffer.from('89504e470d0a1a0a','hex'),chunk('IHDR',header),
      chunk('PLTE',Buffer.from(palette.flat())),chunk('IDAT',deflateSync(data)),chunk('IEND',Buffer.alloc(0))]).toString('base64')
  })
}
process.stdout.write(JSON.stringify(out))
