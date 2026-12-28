// Verify the standing contract and projected grip/seat anchors against the
// single premeasured training-only mean. No actor targets are loaded here.
import fs from 'node:fs'
import {fileURLToPath} from 'node:url'
import assert from 'node:assert/strict'
import {trainee} from './mounts.mjs'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const read=p=>JSON.parse(fs.readFileSync('out/'+p+'.json'))
const designs=read('subjects84'),vehicles=read('vehicles84'),mounts=read('mounts')
assert.deepEqual(vehicles,designs.slice(0,3))
assert.equal(designs.length,32)
let minInk=9999
for(const row of designs){
 const [width,p,raw]=row.shape
 assert.equal(width,84)
 assert(p.length===7&&p.every(ink=>ink.length===3&&ink.every(c=>Number.isInteger(c)&&c>=0&&c<=255)))
 const src=Buffer.from(raw,'base64'),counts=Array(8).fill(0)
 assert.equal(src.length,84*84)
 for(const n of src){assert(n<8);counts[n]++}
 minInk=Math.min(minInk,...counts)
 assert(Math.min(...counts)>=16)
 const values=p.map(([r,g,b])=>r*.26+g*.57+b*.17)
 assert(Math.max(...values)-Math.min(...values)>132)
}
const errors=[]
for(const [i,m] of mounts.entries()){
 assert.equal(m.name,vehicles[i].name)
 const bytes=Buffer.from(vehicles[i].shape[2],'base64')
 const expected=Object.entries(trainee)
 const [x0,y0,x1,y1]=m.steering
 for(const [key,p] of expected){
  const [x,y]=m[key]
  const [ax,ay,as]=m.a,[bx,by,bs]=m.b
  const vx=42+(ax-bx)*84*1.5/(bs*.873)+(p[0]-42)*as/bs
  const vy=42+(ay-by)*84/(bs*.873)+(p[1]-42)*as/bs
  const residual=Math.hypot(vx-x,vy-y)
  assert(residual<.15)
  errors.push(residual)
  if(key!=='hip')assert(x>=x0&&x<=x1&&y>=y0&&y<=y1)
  let closest=999
  for(let j=0;j<bytes.length;j++)if(bytes[j])closest=Math.min(closest,Math.hypot(x-(j%84+.5),y-((j/84|0)+.5)))
  assert(closest<2.0,m.name+' '+key+' '+closest)
 }
}
console.log('Verified',designs.length,'indexed artworks, minimum ink count',minInk)
console.log('Verified',errors.length,'training-mean anchors. Maximum box quantization displacement',Math.max(...errors).toFixed(4),'source cells.')
