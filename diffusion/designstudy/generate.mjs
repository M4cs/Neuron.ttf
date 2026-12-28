import assert from 'node:assert/strict'
import fs from 'node:fs'
import {createHash} from 'node:crypto'
import {plan,examples,palette,units,digest} from './split.mjs'
import {render} from './render.mjs'
import {board} from './board.mjs'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const check=process.argv.includes('--check')
const write=process.argv.includes('--write')
assert(!(write&&check))
const hashes=fs.readFileSync('freeze.json','utf8')
assert.deepEqual(JSON.parse(hashes),{input:digest,groups:units,counts:plan.expected})
const seen=new Set(),locations=new Set(),fams=new Set(),seeds=new Set(),test=[]
const stats={},limits={},count={},issues={},problems=[],out={}
const track=(k,v,i)=>{
 if(!stats[k])stats[k]={min:Infinity,max:-Infinity,total:0,n:0}
 const q=stats[k]
 if(v<q.min){q.min=v;q.minId=i}
 if(v>q.max){q.max=v;q.maxId=i}
 q.total+=v;q.n++
}
const note=(name,id)=>{
 if(!issues[name])issues[name]=[]
 issues[name].push(id)
 if(problems.length<16&&!problems.includes(id))problems.push(id)
}
function distance(mask,x,y,m=2){
 for(let k=0;k<=13;k++){
  for(let u=x-k;u<=x+k;u++)for(let v=y-k;v<=y+k;v++){
   if(u>=0&&u<96&&v>=0&&v<64&&mask[u+96*v]===m)return k
  }
 }
 return 14
}
const files=['scenes.u8','masks.u8','rows.jsonl','palette.json']
for(const name of files){
 if(write)fs.mkdirSync('out/candidate',{recursive:true})
 out[name]={hash:createHash('sha256'),fd:write?fs.openSync('out/candidate/'+name,'w'):null}
}
function append(name,bytes){
 const {hash,fd}=out[name]
 hash.update(bytes)
 if(write)fs.writeSync(fd,bytes)
}
append('palette.json',JSON.stringify(palette)+'\n')
const started=performance.now()
let n=0
for(const row of examples()){
 const {img,mask,details:m}=render(row),id=n++
 assert(m.id===id)
 const hash=createHash('sha256').update(img).digest('hex')
 assert(!seen.has(hash),'duplicate '+id);seen.add(hash)
 assert(!seeds.has(m.seed));seeds.add(m.seed)
 count[m.split]=(count[m.split]||0)+1
 const triple=[m.actor,m.action,m.setting].join('/')
 if(m.split==='train'){locations.add(triple);fams.add(m.family)}
 else test.push([triple,m.family,m.split])
 const colors=new Uint16Array(16),layers=new Uint16Array(4)
 let top=64,bot=-1,left=96,right=-1,ptop=64,pbot=-1,pleft=96,pright=-1
 for(let j=0;j<img.length;j++){
   const k=mask[j]
   assert(img[j]<16&&k<4)
   colors[img[j]]++;layers[k]++
   if(k===1){
    const y=j/96|0,x=j%96
    top=Math.min(top,y);bot=Math.max(bot,y);left=Math.min(left,x);right=Math.max(right,x)
   }else if(k===2){
    ptop=Math.min(ptop,j/96|0);pbot=Math.max(pbot,j/96|0)
    pleft=Math.min(pleft,j%96);pright=Math.max(pright,j%96)
   }
 }
 for(const [k,v] of Object.entries({top,bot,left,right,ptop,pbot,pleft,pright,colors:colors.filter(z=>z>0).length,actor:layers[1],props:layers[2]}))track(k,v,id)
 if(top<1||bot>62||left<1||right>94)note('actor edge '+m.action,id)
 if(ptop<1||pbot>62||pleft<1||pright>94)note('prop edge '+m.action,id)
 const {eye,nearGrip,farGrip,rodTip,float,hip,wingRoot}=m.anchors
 assert(eye&&nearGrip&&farGrip&&hip)
 for(const [x,y] of [eye,farGrip,nearGrip]){
   if(mask[y*96+x]!==1)note('arm or eye hidden '+m.action,id)
 }
 if(m.action==='fishing'){
   for(const [x,y] of [rodTip,float])if(mask[y*96+x]!==2)note('rod hidden',id)
   if(float[1]<=m.horizon)note('float above water',id)
 }
 if(m.action!=='flying'){
  for(const [side,[x,y]] of [['far',farGrip],['near',nearGrip]]){
   const gap=distance(mask,x,y)
   track(m.action+' '+side+' grip',gap,id)
   if(gap>5)note(m.action+' '+side+' grip',id)
  }
 }else{
  const gap=distance(mask,...wingRoot)
  track('wing root',gap,id)
  if(gap>7)note('wings detached',id)
 }
 m.actorBounds=[left,top,right,bot]
 append('scenes.u8',img);append('masks.u8',mask);append('rows.jsonl',JSON.stringify(m)+'\n')
 if(n%2880===0)console.log(n,'examples,',Math.round(performance.now()-started),'ms')
}
for(const obj of Object.values(out))if(write)fs.closeSync(obj.fd)
assert.deepEqual(count,plan.expected)
for(const [triple,family,split] of test){
 assert.equal(!fams.has(family),['test_design','test_both'].includes(split))
 assert.equal(!locations.has(triple),['test_combo','test_both'].includes(split))
}
for(const q of Object.values(stats)){
 q.mean=Number((q.total/q.n).toFixed(3));delete q.total
}
const defects=Object.fromEntries(Object.entries(issues).map(([k,v])=>[k,{n:v.length,examples:v.slice(0,6)}]))
const manifest={shape:[n,64,96],dtype:'uint8',palette,segmentation:plan.masks,split:count,plan:digest,uniqueImages:seen.size,uniqueSeeds:seeds.size,hashes:{},statistics:stats,defects}
for(const [name,obj] of Object.entries(out)){
 const h=obj.hash.digest('hex')
 manifest.hashes[name]=h
 if(check)assert.equal(createHash('sha256').update(fs.readFileSync('out/'+name)).digest('hex'),h)
}
console.log('Distribution',count)
console.table(stats)
console.log('Flagged',defects)
if(problems.length){
 fs.mkdirSync('out',{recursive:true})
 const sample=board(4,4,3)
 for(const row of examples())if(problems.includes(row.id))sample.add(problems.indexOf(row.id),render(row).img)
 sample.save('out/review.png')
}
if(write){
 assert.equal(problems.length,0,'Review frame and contact constraints')
 fs.writeFileSync('out/candidate/manifest.json',JSON.stringify(manifest,null,2)+'\n')
 for(const name of [...files,'manifest.json']){
   const dest='out/'+name
   assert(!fs.existsSync(dest),'Release exists, use --check or a fresh directory.')
 }
 for(const name of [...files,'manifest.json'])fs.renameSync('out/candidate/'+name,'out/'+name)
}
if(check)assert.deepEqual(JSON.parse(fs.readFileSync('out/manifest.json')),manifest)
console.log('Array digests',manifest.hashes)
