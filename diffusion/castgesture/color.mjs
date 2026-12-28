// Exact one-variable interventions on original geometry, for evaluation only.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import {fileURLToPath} from 'node:url'
import {createHash} from 'node:crypto'
import {examples} from '../caststudy/split.mjs'
import {render} from '../caststudy/render.mjs'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const selected=Array.from(examples()).filter(r=>r.actor==='robot'&&['red','bronze'].includes(r.color))
const results={rows:selected.length,scales:{}}
const hash=v=>createHash('sha256').update(v).digest('hex')
for(const s of [1,2]) {
  const source=fs.openSync('../caststudy/'+(s===1?'out':'out2x')+'/scenes.u8','r')
  const bytes=6144*s*s,ref=Buffer.alloc(bytes)
  const sums={}
  for(const row of selected) {
    const a=render({...row,color:'bronze'},s),b=render({...row,color:'red'},s)
    assert.equal(fs.readSync(source,ref,0,bytes,row.id*bytes),bytes)
    assert(ref.equals(row.color==='bronze'?a.img:b.img))
    assert(a.mask.equals(b.mask))
    let changes=0,actor=0,gear=0
    for(let i=0;i<bytes;i++) {
      actor+=+(a.mask[i]===1)
      if(a.img[i]!==b.img[i]){
        assert.equal(a.img[i],8);assert.equal(b.img[i],7);assert([1,2].includes(a.mask[i]));gear+=+(a.mask[i]===2)
        changes++
      }
    }
    for(const key of ['all',row.split,row.design,row.action,row.split+'/'+row.design]) {
      const v=sums[key]??={n:0,changes:0,actor:0,gear:0,little:0,min:Infinity,max:0}
      v.n++;v.gear+=gear;v.changes+=changes;v.actor+=actor;v.little+=+(changes===0)
      v.min=Math.min(v.min,changes);v.max=Math.max(v.max,changes)
    }
  }
  fs.closeSync(source)
  for(const v of Object.values(sums)){
    v.per_frame=v.changes/v.n;v.fraction=v.changes/(v.n*bytes);v.actor_fraction=(v.changes-v.gear)/v.actor
  }
  results.scales[s]=sums
  console.log(s,sums.all,sums.test_action)
}
results.ids=hash(JSON.stringify(selected.map(r=>r.id)))
fs.writeFileSync('color.json',JSON.stringify(results,null,2)+'\n')
