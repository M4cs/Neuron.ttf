import fs from 'node:fs'
import {createHash} from 'node:crypto'
import {fileURLToPath} from 'node:url'
import assert from 'node:assert/strict'
import {plan,freeze,examples,roles,id,palette,sha} from './split.mjs'
import {draw} from './render.mjs'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const audit=process.argv.includes('--audit'),check=process.argv.includes('--check'),active=!audit&&!check
const hashFile=path=>{
 const h=createHash('sha256'),fd=fs.openSync(path,'r'),buf=Buffer.alloc(1<<20)
 let n
 while((n=fs.readSync(fd,buf,0,buf.length,null)))h.update(buf.subarray(0,n))
 fs.closeSync(fd)
 return h.digest('hex')
}
const timestamps=performance.now(),counts={}
function pipeline(s){
 const W=96*s,H=64*s,F=s*s,suffix=s===1?'':'2x',dest='out'+suffix,stage='pending'+suffix
 const names=['scenes.u8','masks.u8','parts.u8','rows.jsonl','palette.json'],files={},scenes=new Set(),defects={},metrics={},occluded={}
 if(active){assert(!fs.existsSync(dest),'Use --check to verify existing outputs');fs.mkdirSync(stage,{recursive:true})}
 for(const k of names)files[k]={sum:createHash('sha256'),fd:active?fs.openSync(stage+'/'+k,'w'):null}
 function add(k,x){files[k].sum.update(x);if(active)assert.equal(fs.writeSync(files[k].fd,x),Buffer.byteLength(x))}
 add('palette.json',JSON.stringify(palette)+'\n')
 function metric(name,v){
   const q=metrics[name]??={n:0,min:Infinity,max:-Infinity,total:0}
   q.n++;q.total+=v;q.min=Math.min(q.min,v);q.max=Math.max(q.max,v)
 }
 function scene(row) {
  const fail=k=>{const v=defects[k]??={count:0,examples:[]};v.count++;if(v.examples.length<5)v.examples.push(row.id)}
  const stages={},a=row.action
  const rendered=draw(row,s,(phase,surface)=>{
   if(phase==='gear'||phase==='beforeDoor'||phase==='farLeg')stages[phase]=Buffer.from(surface.seg)
  })
  const {mask,parts,img,details:r}=rendered
  const digest=sha(img)
  if(scenes.has(digest))fail('duplicate')
  scenes.add(digest)
  const before=(v,k)=>v[r.facing==='right'?k+W-1-2*(k%W):k]
  const at=(label,fn,rad=0)=>{
    const [x,y]=r.anchors[label].map(Math.floor)
    let n=0
    for(let j=y-s*rad;j<y+s*(rad+1);j++)for(let i=x-s*rad;i<x+s*(rad+1);i++)n+=+fn(j*W+i)
    return n
  }
  let left=W,top=H,right=-1,bottom=-1,actors=0,items=0,clipped=[]
  for(let k=0;k<mask.length;k++){
   if(parts[k]>=plan.parts.length||img[k]>15||roles[parts[k]]!==mask[k])throw Error('bad labels')
   const tag=mask[k]
   if(tag!==1&&tag!==2)continue
   const x=k%W,y=(k/W)|0
   if(tag===1){
    actors++
    if(x<left)left=x
    if(x>right)right=x
    if(y<top)top=y
    if(y>bottom)bottom=y
   }else items++
   if(x===0||x===W-1||y===0||y===H-1)clipped.push(parts[k])
  }
  for(const h of new Set(clipped))fail('border '+a+' '+plan.parts[h])
  metric(a+' actor',actors);metric(a+' gear',items)
  r.actorBounds=[left,top,right,bottom]
  for(const k of ['hip','nearFoot','farFoot','neck','eye','farGrip','nearGrip',...plan.endpoints[a]])if(!r.anchors[k])fail('missing '+k)
  for(const k of ['nearGrip','farGrip']){
    const covered=at(k,i=>roles[before(stages.gear,i)]===2&&parts[i]===id.hand,1)
    metric(a+' grip',covered)
    if(covered===0)fail(a+' empty grip '+k)
    if(at(k,i=>parts[i]===id.hand)!==F)fail(a+' missing grip '+k)
    if(at(k,i=>mask[i]===2,5)===0)fail(a+' detached '+k)
  }
  if(at('eye',i=>parts[i]===id.eye)!==F)fail(a+' hidden eye')
  for(const k of r.hidden){
   const target=r.action==='driving'?stages.beforeDoor:stages.farLeg
   const valid=at(k,i=>roles[before(target,i)]===1&&mask[i]===2)
   metric(a+' occluded '+k,valid)
   if(valid!==F)fail(a+' invalid depth '+k)
  }
  for(const k of plan.endpoints[a]){
   const visible=at(k,i=>mask[i]===2)
   metric(k+' visible',visible)
   if(visible!==F)occluded[k]=(occluded[k]||0)+1
  }
  add('scenes.u8',img);add('masks.u8',mask);add('parts.u8',parts);add('rows.jsonl',JSON.stringify(r)+'\n')
  return rendered
 }
 function finish(n){
  const hashes={}
  for(const [k,f] of Object.entries(files)){
   if(active)fs.closeSync(f.fd)
   hashes[k]=f.sum.digest('hex')
   if(!audit)assert.equal(hashFile((active?stage:dest)+'/'+k),hashes[k])
  }
  for(const m of Object.values(metrics))m.mean=m.total/m.n
  const data={shape:[n,H,W],scale:s,dtype:'uint8',selection:freeze.selection,plan:freeze.source,split:counts,segmentation:plan.masks,
    palette,parts:plan.parts,roles:[...roles],uniqueImages:scenes.size,metrics,defects,endpointOcclusions:occluded,hashes}
  console.log(s,scenes.size,occluded,defects)
  if(check)assert.deepEqual(data,JSON.parse(fs.readFileSync(dest+'/manifest.json')))
  if(active)fs.writeFileSync(stage+'/manifest.json',JSON.stringify(data,null,2)+'\n')
  return data
 }
 return {scene,finish,dest,stage}
}
const one=pipeline(1),two=pipeline(2)
let n=0,mixed=0,miss=0
for(const row of examples()){
 counts[row.split]=(counts[row.split]||0)+1
 const a=one.scene(row),b=two.scene(row)
 for(const [k,[x,y]] of Object.entries(a.details.anchors)){
    const [u,v]=b.details.anchors[k]
    assert.equal(2*x+.5,u);assert.equal(2*y+.5,v)
 }
 for(let y=0;y<64;y++)for(let x=0;x<96;x++){
   const k=y*96+x,h=2*(y*192+x),c=a.img[k],u=b.img[h],v=b.img[h+1],p=b.img[h+192],q=b.img[h+193]
   mixed+=+(u!==v||u!==p||u!==q)
   miss+=(c!==u)+(c!==v)+(c!==p)+(c!==q)
 }
 n++
}
assert.deepEqual(counts,plan.expected)
const lo=one.finish(n),hi=two.finish(n)
const result={selection:freeze.selection,n,native:lo.hashes,high:hi.hashes,mixedCellRate:mixed/(n*6144),nearestError:miss/(n*24576)}
console.log(result,Math.round(performance.now()-timestamps),'ms')
if(check)assert.deepEqual(result,JSON.parse(fs.readFileSync('paired.json')))
if(active){
 assert.deepEqual(lo.defects,{});assert.deepEqual(hi.defects,{})
 for(const m of [one,two])fs.renameSync(m.stage,m.dest)
 fs.writeFileSync('paired.json',JSON.stringify(result,null,2)+'\n')
}
