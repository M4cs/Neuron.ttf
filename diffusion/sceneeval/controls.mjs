// Generate diagnostic intervention scenes by changing the vector program.
// Never alter an image raster or add a new palette entry. The clean replay
// must match the frozen source arrays exactly. No held groups are drawn.
import fs from 'node:fs'
import {fileURLToPath} from 'node:url'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {gzipSync} from 'node:zlib'
import {examples,plan,roles} from '../scenestudy/split.mjs'
import {compile,draw} from './vectors.mjs'
import {panel} from '../caststudy/sheet.mjs'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const records=Array.from(examples()).filter(r=>['train','calibration'].includes(r.split))
const train=records.filter(r=>r.split==='train'),cal=records.filter(r=>r.split==='calibration')
assert.equal(train.length,1728);assert.equal(cal.length,216)
const proof=panel(4,3,4,5)
const selected=plan.actions.map(k=>cal.find(r=>r.action===k&&r.light==='sunset').id)
const summary={order:['clean','offset','front','depth'],train:train.map(r=>r.id),calibration:cal.map(r=>r.id),cases:selected,scales:{}}
const protocol=JSON.parse(fs.readFileSync('protocol.json')),extra={}
const digest=buf=>createHash('sha256').update(buf).digest('hex')
for(const s of [1,2]){
 const targets=Buffer.alloc(train.length*4*s*s*6144),landmarks=Buffer.alloc(train.length*4*22)
 let ti=0,li=0
 const n=s*s*6144,ref=Buffer.alloc(n)
 const source=fs.openSync('../scenestudy/'+(s===1?'out':'out2x')+'/scenes.u8','r')
 const out=fs.openSync('controls-'+s+'.u8','w'),hash=createHash('sha256')
 const report=summary.scales[s]={shape:[train.length+cal.length,3,64*s,96*s],actions:{}}
 for(const row of [...train,...cal]) {
  assert(plan.held[row.actor]!==row.action&&plan.actors[row.actor].train.includes(row.design))
  assert.equal(fs.readSync(source,ref,0,n,n*row.id),n)
  const q=report.actions[row.action]??={n:0,offset:0,front_count:0,depth_changed:0}
  const vectors=compile(row)
  const frames=vectors.map(v=>draw(v,row,s))
  if(row.split==='train'){
   const keys=[...protocol.anchors.slice(0,-2),...plan.endpoints[row.action]]
   for(const f of frames){
     for(let j=0;j<f.parts.length;j++)targets[ti++]=protocol.source_part_to_category[f.parts[j]]
     for(const k of keys){
       const [x,y]=f.anchors[k]
       assert(x>=0&&y>=0&&x<96&&y<64)
       landmarks[li++]=x;landmarks[li++]=y
     }
   }
  }
  assert(frames[0].img.equals(ref),String(row.id))
  q.n++
  for(const k of [1,2,3]){
   assert(!frames[k].img.equals(ref))
   hash.update(frames[k].img);fs.writeSync(out,frames[k].img)
  }
  for(const key of ['nearGrip','farGrip']){
   const [x,y]=frames[0].anchors[key],[u,v]=frames[1].anchors[key]
   assert(Math.abs(u-x)>=7)
   q.offset++
   if(roles[frames[2].parts[(y*s)*96*s+x*s]]===2)q.front_count++
  }
  let changed=0
  for(let k=0;k<n;k++){
   const a=roles[frames[0].parts[k]],b=roles[frames[3].parts[k]]
   if((a===2&&b===1)||(a===1&&b===3))changed++
  }
  assert(changed>0,String(row.id));q.depth_changed++
  if(s===2&&selected.includes(row.id)){
    const i=selected.indexOf(row.id)
    for(let j=0;j<4;j++)proof.add(4*i+j,frames[j],s)
  }
 }
 fs.closeSync(out);fs.closeSync(source)
 report.sha256=hash.digest('hex')
 assert.equal(ti,targets.length);assert.equal(li,landmarks.length)
 extra[s]={masks:digest(targets),points:digest(landmarks),train:train.length}
 fs.writeFileSync('targets-'+s+'.gz',gzipSync(targets,{level:2}))
 fs.writeFileSync('anchors-'+s+'.gz',gzipSync(landmarks,{level:2}))
 console.log(s,report)
}
fs.mkdirSync('pilot',{recursive:true});proof.save('interventions')
fs.writeFileSync('controls.json',JSON.stringify(summary,null,2)+'\n')
fs.writeFileSync('labels.json',JSON.stringify(extra,null,2)+'\n')
