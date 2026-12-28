// Build native and independently sampled paired targets. To verify without
// writing, load the existing files and replay every draw and diagnostic.
import fs from 'node:fs'
import {fileURLToPath} from 'node:url'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {plan,palette,masks,examples,digest} from './split.mjs'
import {render} from './render.mjs'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const check=process.argv.includes('--check'), summary=process.argv.includes('--audit')
assert(!(check&&summary))
const filename=['scenes.u8','masks.u8','rows.jsonl','palette.json']
const body=['hip','neck','eye','nearGrip','farGrip','nearFoot','farFoot']
const hash=x=>createHash('sha256').update(x).digest('hex')
function diskHash(path) {
  const h=createHash('sha256'),f=fs.openSync(path,'r'),buf=Buffer.alloc(1<<20)
  let n
  while((n=fs.readSync(f,buf,0,buf.length,null))) h.update(buf.subarray(0,n))
  fs.closeSync(f)
  return h.digest('hex')
}
function writer(scale) {
  const suffix=scale===1?'':'2x', out='out'+suffix, staging='candidate'+suffix
  const W=96*scale,H=64*scale, active=!check&&!summary
  if(active) {
    assert(!fs.existsSync(out),'Output exists. Use --check.')
    fs.mkdirSync(staging,{recursive:true})
  }
  const files={}, seen=new Set(), stats={}, problems={}, occlusions={}
  for (const name of filename) files[name]={sum:createHash('sha256'),fd:active?fs.openSync(staging+'/'+name,'w'):null}
  function append(name,bytes) {
    files[name].sum.update(bytes)
    if(active) assert.equal(fs.writeSync(files[name].fd,bytes),Buffer.byteLength(bytes))
  }
  append('palette.json',JSON.stringify(palette)+'\n')
  function issue(reason,id) {
    const descriptor=problems[reason]??={n:0,examples:[]}
    descriptor.n++
    if(descriptor.examples.length<8) descriptor.examples.push(id)
  }
  function markStats(name,v,id) {
    const item=stats[name]??={n:0,total:0,min:Infinity,max:-Infinity}
    item.n++; item.total+=v
    if (v<item.min) { item.min=v;item.minId=id }
    if (v>item.max) { item.max=v;item.maxId=id }
  }
  function field(seg,xy,tag) {
    const x=Math.floor(xy[0]), y=Math.floor(xy[1])
    for(let j=y;j<y+scale;j++)for(let i=x;i<x+scale;i++)if(seg[j*W+i]!==tag)return false
    return true
  }
  function frame(row) {
    const id=row.id, action=row.action, isCar=action==='driving', special=isCar||action==='playing keys'
    const watch=(phase,s,b)=>{
      // Both interventions have known visibility ordering in the source
      // drawing. Measure it without giving these labels to the font.
      if (phase==='gear') {
        for (const [dx,dy] of b.hands) {
          let overlap=0
          for (let j=(b.cy+dy-1)*scale;j<(b.cy+dy+2)*scale;j++)
            for (let i=(b.cx+dx-1)*scale;i<(b.cx+dx+2)*scale;i++) overlap+=+(s.seg[j*W+i]===2)
          markStats(action+' gear under grip',overlap,id)
          if(!overlap) issue('empty grip before '+action,id)
        }
      } else if (phase==='beforeDoor') {
        for (const key of ['hip','nearFoot','farFoot']) {
          const q=s.anchors[key].map(x=>scale*x+(scale-1)/2)
          if(!field(s.seg,q,1)) issue('body absent before door '+key,id)
        }
      }
    }
    const {img,mask,details:r}=render(row,scale,special?watch:undefined)
    const digest=hash(img)
    if (seen.has(digest)) issue('duplicate scene',id)
    seen.add(digest)
    for (const key of [...body,...plan.endpoints[action]]) assert(r.anchors[key],key+' missing on '+id)
    let left=W,right=-1,top=H,bottom=-1,edge=0,actor=0,gear=0
    for (let k=0;k<img.length;k++) {
      const tag=mask[k]
      if (tag>3 || img[k]>15) throw Error('invalid index on '+id)
      if (tag===1) {
        const x=k%W,y=(k/W)|0
        actor++;left=Math.min(left,x);right=Math.max(right,x);top=Math.min(top,y);bottom=Math.max(bottom,y)
      } else if (tag===2) {
        gear++
        if(k%W===0 || k%W===W-1 || k<W || k>=W*(H-1))edge++
      }
    }
    if(!gear || !actor) issue('missing subject or gear '+action,id)
    if(left===0 || right===W-1 || top===0 || bottom===H-1) issue('actor border '+action+' '+r.design,id)
    if(edge) issue('gear border '+action,id)
    markStats(action+' actor pixels',actor,id);markStats(action+' gear pixels',gear,id)
    for(const k of ['nearGrip','farGrip','eye']) if(!field(mask,r.anchors[k],1)) issue('hidden '+action+' '+k,id)
    for(const key of plan.endpoints[action]) {
      if(!field(mask,r.anchors[key],2)) {
        occlusions[key]=(occlusions[key]||0)+1
        if(special || action==='fishing') issue('hidden item '+key,id)
      }
    }
    if(isCar) for(const key of ['door','hip','nearFoot','farFoot']) if(!field(mask,r.anchors[key],2)) issue('door missed '+key,id)
    const fly=action==='flying'
    for(const key of fly?['wingRoot']:['nearGrip','farGrip']) {
      const [x,y]=r.anchors[key], radius=(fly?7:5)*scale
      let gap=Infinity
      for (let j=Math.max(0,Math.ceil(y-radius));j<=Math.min(H-1,y+radius);j++)
        for(let i=Math.max(0,Math.ceil(x-radius));i<=Math.min(W-1,x+radius);i++)
          if(mask[j*W+i]===2)gap=Math.min(gap,Math.max(Math.abs(x-i),Math.abs(y-j)))
      if(!Number.isFinite(gap)) issue('detached '+action+' '+key,id)
      else markStats(action+' '+key+' distance',gap/scale,id)
    }
    r.actorBounds=[left,top,right,bottom]
    append('scenes.u8',img);append('masks.u8',mask);append('rows.jsonl',JSON.stringify(r)+'\n')
    return {img,details:r}
  }
  function finish(n) {
    const hashes={}
    for (const [name,obj] of Object.entries(files)) {
      if(active) fs.closeSync(obj.fd)
      hashes[name]=obj.sum.digest('hex')
      if(!summary) assert.equal(diskHash((check?out:staging)+'/'+name),hashes[name],name)
    }
    for(const q of Object.values(stats)) { q.mean=Number((q.total/q.n).toFixed(4));delete q.total }
    const manifest={shape:[n,H,W],dtype:'uint8',plan:digest,palette,segmentation:masks,split:counts,
      uniqueImages:seen.size,blueByActor:blue,scale,statistics:stats,endpointOcclusions:occlusions,defects:problems,hashes}
    console.log(out,manifest.shape,hashes['scenes.u8'],occlusions,problems)
    if(check)assert.deepEqual(JSON.parse(fs.readFileSync(out+'/manifest.json')),manifest)
    if(active) fs.writeFileSync(staging+'/manifest.json',JSON.stringify(manifest,null,2)+'\n')
    return manifest
  }
  return {out,staging,frame,finish}
}
const one=writer(1),two=writer(2),counts={},blue={},t=performance.now()
let n=0,mixed=0,different=0
for (const row of examples()) {
  assert.equal(n++,row.id)
  counts[row.split]=(counts[row.split]||0)+1
  if(row.color==='blue') blue[row.actor]=(blue[row.actor]||0)+1
  const l=one.frame(row), h=two.frame(row)
  for(const [key,[x,y]] of Object.entries(l.details.anchors)) {
    const [u,v]=h.details.anchors[key]
    assert(u===x*2+.5 && v===y*2+.5)
  }
  for(let y=0;y<64;y++)for(let x=0;x<96;x++) {
    const i=y*96+x,j=2*(y*192+x),v=l.img[i]
    const a=h.img[j],b=h.img[j+1],c=h.img[j+192],d=h.img[j+193]
    mixed+=+(a!==b||a!==c||a!==d)
    different+=(v!==a)+(v!==b)+(v!==c)+(v!==d)
  }
  if(n%4608===0)console.log(n,'pairs',Math.round(performance.now()-t),'ms')
}
assert.deepEqual(counts,plan.expected)
assert(Object.values(blue).every(x=>x===1152))
const a=one.finish(n),b=two.finish(n)
const result={native:a.hashes,high:b.hashes,mixedCellRate:mixed/(n*6144),nearestError:different/(n*24576)}
console.log(result)
if(check)assert.deepEqual(JSON.parse(fs.readFileSync('paired.json')),result)
if(!summary&&!check) {
  for(const m of [a,b])assert.deepEqual(m.defects,{},'Fix defects before releasing candidate.')
  for(const x of [one,two])fs.renameSync(x.staging,x.out)
  fs.writeFileSync('paired.json',JSON.stringify(result,null,2)+'\n')
}
