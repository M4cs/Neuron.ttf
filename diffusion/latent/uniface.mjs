// Training-only auxiliary labels. Track the pigment role independently
// from its palette value, so the head representation can transfer a hue.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {examples} from '../caststudy/split.mjs'
import {motion,legacy} from '../caststudy/motion.mjs'
import {portrait} from '../caststudy/portraits.mjs'
import {plane} from '../detailstudy/draw.mjs'
const read=f=>fs.readFileSync(new URL(f,import.meta.url))
const src=read('detail/unibank/split.json')
const ids=new Set(JSON.parse(src).index.cast.train)
const out=new URL('detail/uniface/',import.meta.url)
fs.mkdirSync(out,{recursive:true})
const labels=[],data=[],tones={}
for(const r of examples()){
  if(!ids.has(r.id))continue
  assert.equal(r.split,'train')
  const b=motion(r)
  tones[r.color]=b.ink
  if(legacy(r.actor))continue
  const u=plane(),v=plane()
  const centered={...b,cx:24,cy:24,hx:0,hy:0}
  portrait(u,centered)
  portrait(v,{...centered,ink:[16,17,18,19],eye:20})
  assert(u.seg.equals(v.seg))
  const z=Buffer.alloc(96*96,21)
  for(let j=0;j<128;j++)for(let i=0;i<192;i++){
    const k=j*192+i
    if(u.seg[k]){
      assert(i<96&&j<96)
      const ink=v.pixels[k]
      assert.equal(ink===20?b.eye:ink>=16?b.ink[ink-16]:ink,u.pixels[k])
      z[j*96+i]=ink
    }
  }
  data.push(z)
  labels.push({id:r.id,design:r.design,actor:r.actor,book:Number(b.book),color:r.color,eye:b.eye})
}
const x=Buffer.concat(data)
const sha=b=>createHash('sha256').update(b).digest('hex')
const doc={labels,tones,paint:sha(x),split:sha(src)}
fs.writeFileSync(new URL('roles.u8',out),x)
fs.writeFileSync(new URL('roles.json',out),JSON.stringify(doc,null,2)+'\n')
console.log(labels.length,'centered role labels',doc.paint,Object.keys(tones))
