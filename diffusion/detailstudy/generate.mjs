// Reproduce the paired high-resolution targets. The 96 x 64 renderer is
// invoked independently, after draw(), solely to verify native metadata
// and the frozen hashes. Its arrays never enter the high-resolution path.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {fileURLToPath} from 'node:url'
import {plan,palette,units,digest,examples} from '../designstudy/split.mjs'
import {render} from '../designstudy/render.mjs'
import {draw,W,H,center} from './draw.mjs'

process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const check=process.argv.includes('--check')
const names=['scenes.u8','masks.u8','rows.jsonl','palette.json']
const frozen=JSON.parse(fs.readFileSync('../designstudy/freeze.json','utf8'))
assert.deepEqual(frozen,{input:digest,groups:units,counts:plan.expected})
const reference={
  'scenes.u8':'ce608c8fb1de5495b2795f48657ef90415324ca8db81dccc316674f034669b06',
  'masks.u8':'d4d139e3cf7618d941ec4b2d5afd6ba6df612937e4a9b40bc7ee91dd8d5dc15f',
  'rows.jsonl':'b91d9db4fbf25b15269298ed38e58eeeabf4b6d1c66e6a36198a1380fa36a4d1',
  'palette.json':'a53a1da1e1aea9e4a2f7dfd4f6cbdbaf08cda6fce0f3c840bb0d5e569cc1b051'
}
const output='out', staging='building'
if (!check) {
  assert(!fs.existsSync(output),'Frozen output exists. Run node generate.mjs --check to reproduce and verify.')
  fs.mkdirSync(staging,{recursive:true})
}
const accum={}
for (const name of names) {
  accum[name]={native:createHash('sha256'),hi:createHash('sha256'),
    fd:check?null:fs.openSync(staging+'/'+name,'w')}
}
function record(name,hi,native) {
  const file=accum[name]
  file.hi.update(hi); file.native.update(native)
  if (!check) assert.equal(fs.writeSync(file.fd,hi),Buffer.byteLength(hi))
}
function checksum(path) {
  const hash=createHash('sha256'), fd=fs.openSync(path,'r'), buf=Buffer.alloc(2**20)
  let n
  while ((n=fs.readSync(fd,buf,0,buf.length,null))) hash.update(buf.subarray(0,n))
  fs.closeSync(fd)
  return hash.digest('hex')
}
function bounds(mask,width) {
  let x0=width, x1=-1, y0=mask.length/width, y1=-1
  for (let i=0; i<mask.length; i++) if (mask[i]===1) {
    const x=i%width, y=Math.floor(i/width)
    x0=Math.min(x0,x); x1=Math.max(x1,x); y0=Math.min(y0,y); y1=Math.max(y1,y)
  }
  assert(x1>=x0 && y1>=y0)
  return [x0,y0,x1,y1]
}
const pal=JSON.stringify(palette)+'\n'
record('palette.json',pal,pal)
const split={}, unique=new Set(), seeds=new Set(), start=performance.now()
let count=0
for (const row of examples()) {
  assert.equal(count++,row.id)
  const hi=draw(row), native=render(row), meta=native.details
  assert.deepEqual(hi.anchors,meta.anchors)
  assert.deepEqual(hi.sun,meta.sun)
  assert.equal(hi.horizon,meta.horizon)
  assert.equal(hi.img.length,W*H); assert.equal(hi.mask.length,W*H)
  for (let j=0; j<W*H; ++j) {
    if (hi.img[j]>=16 || hi.mask[j]>=4) throw Error('Invalid color or mask ID in sample '+row.id)
  }
  const hash=createHash('sha256').update(hi.img).digest('hex')
  assert(!unique.has(hash) && !seeds.has(row.seed),'Duplicate sample '+row.id)
  unique.add(hash); seeds.add(row.seed)
  split[meta.split]=(split[meta.split]||0)+1
  const anchors=Object.fromEntries(Object.entries(hi.anchors).map(([name,pair])=>[name,pair.map(center)]))
  meta.actorBounds=bounds(native.mask,W/2)
  const highMeta={...meta,anchors,sun:[center(hi.sun[0]),center(hi.sun[1]),2*hi.sun[2]],
    horizon:center(hi.horizon),actorBounds:bounds(hi.mask,W)}
  record('scenes.u8',hi.img,native.img)
  record('masks.u8',hi.mask,native.mask)
  record('rows.jsonl',JSON.stringify(highMeta)+'\n',JSON.stringify(meta)+'\n')
  if (count%2880===0) console.log(count,'frames in',Math.round(performance.now()-start),'ms')
}
assert.deepEqual(split,plan.expected)
const hashes={}
for (const [name,file] of Object.entries(accum)) {
  if (!check) fs.closeSync(file.fd)
  assert.equal(file.native.digest('hex'),reference[name],'Reference drift '+name)
  hashes[name]=file.hi.digest('hex')
  assert.equal(checksum((check?output:staging)+'/'+name),hashes[name],name+' differs on disk')
}
const manifest={shape:[count,H,W],dtype:'uint8',palette,segmentation:plan.masks,
  split,plan:digest,uniqueImages:unique.size,uniqueSeeds:seeds.size,
  coordinates:'anchors, sun center and horizon use 2*x + 0.5. Sun radius doubles. actorBounds are inclusive visible mask bounds.',
  reference,hashes}
if (check) assert.deepEqual(JSON.parse(fs.readFileSync(output+'/manifest.json')),manifest)
else {
  fs.writeFileSync(staging+'/manifest.json',JSON.stringify(manifest,null,2)+'\n')
  fs.renameSync(staging,output)
}
console.log(check?'Verified':'Created',manifest.shape,split,hashes)
