import assert from 'node:assert/strict'
import fs from 'node:fs'
import {crc32,deflateSync} from 'node:zlib'
import {fileURLToPath} from 'node:url'
import {examples,palette} from '../designstudy/split.mjs'
import {render} from '../designstudy/render.mjs'
import {draw,W,H} from './draw.mjs'

function word(i) { const bytes=Buffer.alloc(4); bytes.writeUInt32BE(i); return bytes }
function chunk(tag,bytes) {
  const data=Buffer.concat([Buffer.from(tag),bytes])
  return Buffer.concat([word(bytes.length),data,word(crc32(data))])
}
function sheet(cols,rows,zoom=2,gap=6) {
  const w=W*zoom, h=H*zoom
  const width=(2*w+3*gap)*cols-gap, height=(h+2*gap)*rows
  const data=Buffer.alloc((width+1)*height,0)
  function place(i,colors,isHigh) {
    const fromX=(i%cols)*(2*w+3*gap)+gap+(isHigh?w+gap:0)
    const fromY=Math.floor(i/cols)*(h+gap*2)+gap
    const scale=isHigh?zoom:zoom*2, stride=w/scale
    for (let y=0; y<h; y++) for (let x=0; x<w; x++) {
      const at=(fromY+y)*(width+1)+1+fromX+x
      data[at]=colors[Math.floor(y/scale)*stride+Math.floor(x/scale)]
    }
  }
  function save(path) {
    const ihdr=Buffer.concat([word(width),word(height),Buffer.from([8,3,0,0,0])])
    fs.writeFileSync(path,Buffer.concat([Buffer.from('89504e470d0a1a0a','hex'),
      chunk('IHDR',ihdr),chunk('PLTE',Buffer.from(palette.flat())),
      chunk('IDAT',deflateSync(data)),chunk('IEND',Buffer.alloc(0))]))
  }
  return {place,save}
}
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
fs.mkdirSync('pilot',{recursive:true})
const ids=[0,480,929,1686,2724,3948,4601,7104,8198,8811,10332,11519]
const panel=sheet(2,6,2), colors=[], masks=[], rows=[]
let different=0,mixed=0
for (const row of examples()) {
  if (!ids.includes(row.id)) continue
  const hi=draw(row), lo=render(row)
  assert.deepEqual(hi.anchors,lo.details.anchors)
  panel.place(rows.length,lo.img,false)
  panel.place(rows.length,hi.img,true)
  rows.push(row); colors.push(hi.img); masks.push(hi.mask)
  for(let y=0; y<H; y+=2) for(let x=0; x<W; x+=2) {
    const k=y*W+x, a=hi.img[k], b=hi.img[k+1], c=hi.img[k+W], d=hi.img[k+W+1]
    const base=lo.img[(y/2)*(W/2)+x/2]
    mixed+=+(a!==b || a!==c || a!==d)
    different+=(a!==base)+(b!==base)+(c!==base)+(d!==base)
  }
}
assert.deepEqual(rows.map(r=>r.id),ids)
panel.save('pilot/compare.png')
fs.writeFileSync('pilot/scenes.u8',Buffer.concat(colors))
fs.writeFileSync('pilot/masks.u8',Buffer.concat(masks))
fs.writeFileSync('pilot/ids.json',JSON.stringify(ids)+'\n')
console.log({ids,mixed:mixed*4/(W*H*ids.length),different:different/(W*H*ids.length)})
