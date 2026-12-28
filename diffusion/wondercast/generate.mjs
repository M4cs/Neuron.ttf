import assert from 'node:assert/strict'
import fs from 'node:fs'
import {fileURLToPath} from 'node:url'
import {createHash} from 'node:crypto'
import {plan,freeze,examples,id,roles,palette,sha} from './split.mjs'
import {checks} from './checks.mjs'
import {draw} from './render.mjs'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const root='out2x',stage='pending2x',check=process.argv.includes('--check'),audit=process.argv.includes('--audit')
const write=!(check||audit),started=performance.now()
if(write){
 assert(!fs.existsSync(root),'Use --check to verify a previously rendered dataset.')
 fs.mkdirSync(stage,{recursive:true})
}
const files={},hashes={}
for(const k of ['idx.u8','parts.u8','masks.u8','rows.jsonl','palette.json'])files[k]={fd:write?fs.openSync(stage+'/'+k,'w'):null,sum:createHash('sha256')}
function add(k,v){
 files[k].sum.update(v)
 if(write)assert.equal(fs.writeSync(files[k].fd,v),Buffer.byteLength(v))
}
function fileHash(path){
 const fd=fs.openSync(path,'r'),chunk=Buffer.allocUnsafe(1<<20),sum=createHash('sha256')
 let n
 while((n=fs.readSync(fd,chunk,0,chunk.length,null)))sum.update(chunk.subarray(0,n))
 fs.closeSync(fd)
 return sum.digest('hex')
}
add('palette.json',JSON.stringify(palette)+'\n')
const W=192,H=128,n=W*H,groups={},designs=new Set(),tuples=new Set(),counts={},pairs={},issues={},metrics={},styles={}
const distinct=new Set(),geometry=new Map(),controlGroups=new Map()
let mirrors=0,paintCounterfactuals=0,frames=0
function score(k,v){
 const item=metrics[k]??={n:0,min:Infinity,max:-Infinity,total:0}
 item.n++;item.min=Math.min(item.min,v);item.max=Math.max(item.max,v);item.total+=v
}
const triple=r=>[r.actor,r.action,r.object].join('/')
for(const r of examples())if(r.split==='train'){designs.add(r.source);tuples.add(triple(r))}
for(const r of examples()){
 assert.equal(r.id,frames++)
 assert.equal(['test_action','test_both'].includes(r.split),!tuples.has(triple(r)))
 assert.equal(['test_design','test_both'].includes(r.split),!designs.has(r.source))
 const fail=k=>{const q=issues[k]??={n:0,ids:[]};q.n++;if(q.ids.length<5)q.ids.push(r.id)}
 counts[r.split]=(counts[r.split]??0)+1
 const set=groups[triple(r)]??={}
 set[r.split]=(set[r.split]??0)+1
 let before
 const result=draw(r,(_,s)=>{before=Buffer.from(s.seg)})
 const {idx,parts,mask,details:d,anchors:a}=result
 const {tests,stats,bounds}=checks(r,result,before)
 const digest=sha(idx)
 if(distinct.has(digest))fail('duplicate')
 distinct.add(digest)
 for(const [k,v] of Object.entries(tests)){
  if(!v)fail(r.action+' '+k)
  score(r.action+' '+k,v)
 }
 for(const [k,v] of Object.entries(stats))score(r.action+' '+k,v)
 for(const k of ['hip','neck','face','eye','farElbow','nearElbow','farShoulder','nearShoulder','nearGrip','farGrip','nearFoot','farFoot']){
  assert(a[k],'Missing anchor '+k)
  const [x,y]=a[k]
  assert(Number.isInteger(x)&&x>0&&x<95&&Number.isInteger(y)&&y>0&&y<63,'Invalid anchor '+k)
 }
 const geomKey=[r.source,r.action,r.gesture].join('/')
 const normalized=JSON.stringify(Object.fromEntries(Object.entries(a).map(([k,[x,y]])=>[k,[r.facing==='right'?95-x:x,y]])))
 if(geometry.has(geomKey))assert.equal(geometry.get(geomKey),normalized)
 else geometry.set(geomKey,normalized)
 const both=r.source+'/'+r.action
 if(!controlGroups.has(both))controlGroups.set(both,new Set())
 controlGroups.get(both).add(normalized)
 const transform=r.id-32
 if(r.facing==='left')pairs[r.id]={idx,parts,split:r.split}
 else{
  const ref=pairs[transform]
  assert.equal(ref.split,r.split)
  for(let j=0;j<n;j++){
   const q=j+W-1-2*(j%W)
   if(ref.idx[q]!==idx[j]||ref.parts[q]!==parts[j])throw Error('Invalid mirror '+r.id)
  }
  delete pairs[transform]
  mirrors++
 }
 if(r.action==='painting'){
  const key=[r.source,r.variant].join('/')
  const canvases=styles[key]??={wizard:0,landscape:0}
  canvases[d.canvas]++
  const alt=draw({...r,canvas:d.canvas==='wizard'?'landscape':'wizard'})
  assert.deepEqual(a,alt.anchors)
  assert.deepEqual(mask,alt.mask)
  const x0=Math.min(a.paintTL[0],a.paintBR[0]),x1=Math.max(a.paintTL[0],a.paintBR[0])
  const y0=a.paintTL[1],y1=a.paintBR[1]
  let difference=0
  for(let j=0;j<n;j++)if(idx[j]!==alt.idx[j]||parts[j]!==alt.parts[j]){
   difference++
   const x=(j%W)>>1,y=(j/W)>>1
   if(x<x0||x>x1||y<y0||y>y1||mask[j]!==2)throw Error('Off-canvas change '+r.id)
  }
  assert(difference>0)
  score('canvas swap pixels',difference);paintCounterfactuals++
 }
 add('idx.u8',idx);add('parts.u8',parts);add('masks.u8',mask)
 add('rows.jsonl',JSON.stringify({...d,bounds,idxSHA256:digest})+'\n')
}
assert.deepEqual(counts,plan.expected)
assert.equal(mirrors,frames/2)
assert.equal(Object.keys(pairs).length,0)
for(const [key,v] of Object.entries(styles))assert.deepEqual(v,{wizard:2,landscape:2},key)
for(const [key,g] of controlGroups)assert.equal(g.size,8,key)
for(const q of Object.values(metrics))q.mean=q.total/q.n
for(const [k,v] of Object.entries(files)){
 if(write)fs.closeSync(v.fd)
 hashes[k]=v.sum.digest('hex')
 if(!audit)assert.equal(fileHash((check?root:stage)+'/'+k),hashes[k])
}
const manifest={version:1,shape:[frames,H,W],dtype:'uint8',scale:2,anchorSpace:[96,64],boundsSpace:[192,128],
 palette,transparent:16,parts:plan.parts,roles:[...roles],masks:plan.masks,plan:freeze.plan,selection:freeze.selection,
 counts,groups,designs:designs.size,tuples:tuples.size,unique:distinct.size,canonicalPoseRows:geometry.size,
 geometricGroups:controlGroups.size,verifiedMirrors:mirrors,balancedCanvasGroups:Object.keys(styles).length,
 matchedCanvasSwaps:paintCounterfactuals,issues,metrics,hashes}
console.log(JSON.stringify({frames,counts,unique:distinct.size,mirrors,paintCounterfactuals,issues,ms:Math.round(performance.now()-started)}))
assert.deepEqual(issues,{})
if(write){
 fs.writeFileSync(stage+'/manifest.json',JSON.stringify(manifest,null,2)+'\n')
 fs.renameSync(stage,root)
}
if(check)assert.deepEqual(manifest,JSON.parse(fs.readFileSync(root+'/manifest.json')))
