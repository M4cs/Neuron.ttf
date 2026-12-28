import fs from 'node:fs'
import {crc32,deflateSync} from 'node:zlib'
import {palette} from './split.mjs'
const int=x=>{const b=Buffer.alloc(4);b.writeUInt32BE(x);return b}
function chunk(kind,data) {
  const buf=Buffer.concat([Buffer.from(kind),data])
  return Buffer.concat([int(data.length),buf,int(crc32(buf))])
}
export function panel(cols,rows,zoom=3,gap=5) {
  const w=96*zoom,h=64*zoom,width=(w+gap)*cols+gap,height=(h+gap)*rows+gap
  const data=Buffer.alloc((width+1)*height)
  function add(i,r,scale=1) {
    const x0=gap+(i%cols)*(w+gap),y0=gap+Math.floor(i/cols)*(h+gap)
    for(let y=0;y<h;y++)for(let x=0;x<w;x++)
      data[(y0+y)*(width+1)+1+x0+x]=r.img[Math.floor(y*scale/zoom)*scale*96+Math.floor(x*scale/zoom)]
  }
  function save(name) {
    fs.writeFileSync('pilot/'+name+'.png',Buffer.concat([Buffer.from('89504e470d0a1a0a','hex'),
      chunk('IHDR',Buffer.concat([int(width),int(height),Buffer.from([8,3,0,0,0])])),
      chunk('PLTE',Buffer.from(palette.flat())),chunk('IDAT',deflateSync(data)),chunk('IEND',Buffer.alloc(0))]))
  }
  return {add,save}
}
