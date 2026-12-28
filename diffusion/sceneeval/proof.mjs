// Offline direct diagnostic renders of captured palette tensors.
import fs from 'node:fs'
import {createHash} from 'node:crypto'
import {fileURLToPath} from 'node:url'
import assert from 'node:assert/strict'
import {panel} from '../caststudy/sheet.mjs'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const stages=['teacher','quantized','balanced','additive']
const base='../latent/detail/overland/panel-'
const sha=v=>createHash('sha256').update(v).digest('hex')
function read(k,s){
 const path=base+k+'/'+s*96+'/'
 const manifest=JSON.parse(fs.readFileSync(base+k+'/checks.json'))
 const metadata=fs.readFileSync(path+'rows.jsonl')
 assert.equal(sha(metadata),manifest.selection)
 const rows=metadata.toString('utf8').trim().split('\n').map(x=>JSON.parse(x))
 const fields=fs.readFileSync(path+'scenes.u8')
 assert.equal(sha(fields),s===1?manifest.small:manifest.high)
 const n=s*s*6144
 assert.equal(fields.length,n*rows.length)
 return i=>({id:i,row:rows[i],img:fields.subarray(i*n,i*n+n)})
}
fs.mkdirSync('pilot',{recursive:true})
const index=[0,432,1008,720],summary={stages,index,rows:[],robot:[1008,1009,1010,1012,1022]}
for(const s of [1,2]){
 const selected=stages.map(k=>read(k,s)),full=panel(4,index.length,4,5)
 for(const [i,id] of index.entries()){
  if(s===2)summary.rows.push(selected[0](id).row)
  for(const [j,lookup] of selected.entries()){
    const pic=lookup(id)
    assert.deepEqual(pic.row,selected[0](id).row)
    full.add(i*4+j,pic,s)
  }
 }
 full.save('comparison-'+s)
 const zoom=panel(4,summary.robot.length,3,5)
 const anchors=fs.readFileSync(base+'teacher/plan.jsonl','utf8').trim().split('\n').map(x=>JSON.parse(x))
 for(const [i,id] of summary.robot.entries()){
   const [x,y]=anchors[id].anchors.handlebar
   for(const [j,f] of selected.entries()){
     const a=f(id).img,img=Buffer.alloc(96*64)
     for(let v=0;v<64;v++)for(let u=0;u<96;u++){
       const xx=x*s+Math.floor((u-48)*s/4),yy=y*s+Math.floor((v-32)*s/4)
       assert(xx>=0&&xx<96*s&&yy>=0&&yy<64*s)
       img[v*96+u]=a[yy*96*s+xx]
     }
     zoom.add(i*4+j,{img})
   }
 }
 zoom.save('handlebars-'+s)
}
const style=read('style',2),styles=panel(5,6,2,4)
summary.style=[0,1,2]
for(const [j,caseId] of summary.style.entries()){
 for(let digit=0;digit<10;digit++)styles.add(10*j+digit,style(caseId*30+digit),2)
}
styles.save('styles')
fs.writeFileSync('pilot/selection.json',JSON.stringify(summary,null,2)+'\n')
