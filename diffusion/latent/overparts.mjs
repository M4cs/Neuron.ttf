// Training-only part supervision from original Overland paint operations.
// Per-stroke labels let hidden pixels supervise a part without teaching it the
// identity of the things that happen to occlude it. No raster is used at runtime.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import {plane} from '../detailstudy/draw.mjs'
import {actor} from '../scenestudy/figure.mjs'
import {motion} from '../scenestudy/motion.mjs'
import {world} from '../scenestudy/world.mjs'
import {plan,examples,freeze,id,sha} from '../scenestudy/split.mjs'
const out=new URL('detail/overparts/',import.meta.url)
fs.mkdirSync(out,{recursive:true})
const planeSize=192*128
const file=k=>new URL(k,out)
const src=k=>fs.readFileSync(new URL('../scenestudy/out2x/'+k,import.meta.url))
const original=src('scenes.u8'),seg=src('parts.u8')
const idx=JSON.parse(src('manifest.json')).hashes
assert.equal(sha(original),idx['scenes.u8'])
assert.equal(sha(seg),idx['parts.u8'])
const writes={}
function write(f,data){writes[f]??=fs.openSync(file(f),'w');fs.writeSync(writes[f],data)}
const groups=['farFoot','back','tail','jacket','controls','feet','arm','face','hub','hands','door']
const stats={}
for (const row of examples()){
 if (!['train','calibration'].includes(row.split))continue
 const b=motion(row),s=plane()
 world(s,b)
 const sky=Buffer.from(s.pixels),surfaces=groups.map(()=>plane())
 const top=plane(),state={phase:0,leg:0,arm:0,portrait:false}
 const gr=(key,dx,dy)=>{
  if (state.phase===4)return 'door'
  if (dx!==b.cx||dy!==b.cy){state.portrait=true;return 'face'}
  if (key===id.hand)return 'hands'
  if (state.portrait)return 'hub'
  if (key===id.leg)state.leg++
  if (key===id.leg||key===id.foot)return state.leg===1?'farFoot':'feet'
  if (key===id.fur)return 'tail'
  if (key===id.arm)state.arm++
  if (key===id.arm&&state.arm===2)return 'arm'
  if (key===id.scarf)state.phase=1
  if (key<id.wheels)return 'jacket'
  return state.phase===1?'controls':'back'
 }
 const proxy={...s,brush(key,dx=0,dy=0){
  const k=groups.indexOf(gr(key,dx,dy))
  assert(k>=0)
  const a=s.brush(key,dx,dy),extra=surfaces[k].brush(1,dx,dy),owner=top.brush(k+1,dx,dy)
  return Object.fromEntries(Object.entries(a).map(([t,f])=>[t,typeof f!=='function'?f:(...args)=>{
   extra[t](...args);owner[t](...args);return f(...args)
  }]))
 }}
 actor(proxy,b,event=>{if(event==='beforeDoor')state.phase=4})
 const {split}=row
 stats[split]??={count:0,depth:{},pixels:0}
 const st=stats[split]
 const joint=Buffer.alloc(planeSize*groups.length,16)
 for(let i=0;i<planeSize;i++){
  let a=sky[i],n=0
  const k=top.seg[i]-1
  for(let j=0;j<groups.length;j++){
   if(!surfaces[j].seg[i])continue
   n++
   joint[planeSize*j+i]=surfaces[j].pixels[i]
   if(j!==k){
    const d=st.depth[b.action]??={}
    d[groups[j]+'<'+groups[k]]=(d[groups[j]+'<'+groups[k]]??0)+1
   }
  }
  if(n){a=joint[k*planeSize+i];st.pixels++}
  if(a!==s.pixels[i])throw Error('part mismatch '+row.id+' '+i)
 }
 const tag={...b,anchors:s.anchors,sunX:b.sun[0],sunY:b.sun[1],radius:b.sun[2],floor:b.horizonLine}
 const line=JSON.stringify(tag)+'\n'
 if (b.facing==='right')s.reflect()
 const start=planeSize*row.id
 assert(s.pixels.equals(original.subarray(start,start+planeSize)))
 assert(s.seg.equals(seg.subarray(start,start+planeSize)))
 write(split+'.jsonl',line)
 write(split+'.u8',sky)
 write(split+'-layers.u8',joint)
 write(split+'-top.u8',top.seg)
 st.count++
}
for(const fd of Object.values(writes))fs.closeSync(fd)
const hashes=Object.fromEntries(Object.keys(writes).map(k=>[k,sha(fs.readFileSync(file(k)))]))
const schema={selection:freeze.selection,groups,stats,hashes}
fs.writeFileSync(file('manifest.json'),JSON.stringify(schema,null,2)+'\n')
console.log(schema.selection,stats.train.count,stats.calibration.count)
