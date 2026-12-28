// Decode the numerical latent grid through exactly the same 4x4 tile book.
import fs from 'node:fs'
import {inflateRawSync} from 'node:zlib'
import {fileURLToPath} from 'node:url'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {panel} from '../caststudy/sheet.mjs'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const bytes=fs.readFileSync('sample.npz'),meta=JSON.parse(fs.readFileSync('sample.json'))
assert.equal(createHash('sha256').update(bytes).digest('hex'),meta.sample)
assert.equal(bytes.readUInt32LE(0),0x04034b50)
assert.equal(bytes.toString('utf8',30,30+bytes.readUInt16LE(26)),'z.npy')
const raw=inflateRawSync(bytes.subarray(30+bytes.readUInt16LE(26)+bytes.readUInt16LE(28)))
const header=10+raw.readUInt16LE(8)
assert(raw.toString('ascii',10,header).includes("'<u2'"))
const z=new Uint16Array(raw.buffer,raw.byteOffset+header,(raw.length-header)/2)
const book=fs.readFileSync('../latent/detail/wide/decoder.u8')
const rows=fs.readFileSync('plans.jsonl','utf8').trim().split('\n').map(v=>JSON.parse(v))
assert.equal(z.length,rows.length*2*1536)
function decode(c,style,digit,version,tape=0){
 const row=rows.findIndex(r=>r.case===c&&r.design===style&&r.digit===digit&&r.version===version)
 assert(row>=0)
 const i=(2*row+tape)*1536,img=Buffer.alloc(192*128)
 for(let j=0;j<1536;j++){
   const off=16*z[i+j]
   assert(off+16<=book.length)
   for(let y=0;y<4;y++)book.copy(img,4*(j%48)+(4*Math.floor(j/48)+y)*192,off+4*y,off+4*y+4)
 }
 return {img}
}
fs.mkdirSync('pilot',{recursive:true})
const examples=panel(5,6,2,4),trade=panel(5,6,2,4)
for(let i=0;i<3;i++)for(let d=0;d<10;d++)examples.add(i*10+d,decode([0,1,4][i],0,d,'projected'),2)
for(let i=0;i<2;i++)for(let j=0;j<3;j++)for(let d=0;d<5;d++)trade.add(15*i+5*j+d,decode(i,0,d,['authored','projected','stretch'][j]),2)
examples.save('ten');trade.save('trade')
