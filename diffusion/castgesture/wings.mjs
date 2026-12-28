// Evaluation-only controls. These test whether a reader can recognize
// shifted or absent wings, including on a held-out actor family.
import fs from 'node:fs'
import {fileURLToPath} from 'node:url'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
import {examples} from '../caststudy/split.mjs'
import {motion} from '../caststudy/motion.mjs'
import {figure} from '../caststudy/figures.mjs'
import {plane} from '../designstudy/ink.mjs'
import {plane as high} from '../detailstudy/draw.mjs'
import {setting} from '../designstudy/shores.mjs'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const train=process.argv.includes('--train')
const prefix=train?'train-wings':'wings'
const rows=Array.from(examples()).filter(r=>r.action==='flying'&&(train?r.split==='train':['calibration','test_action'].includes(r.split)))
const out={ids:rows.map(r=>r.id),offsets:[0,14,128],scales:{}}
for(const s of [1,2]) {
  const path=prefix+'-'+s+'.u8'
  const fd=fs.openSync(path,'w'),hash=createHash('sha256')
  const ref=fs.openSync('../caststudy/'+(s===1?'out':'out2x')+'/scenes.u8','r')
  const bytes=s*s*6144,frame=Buffer.alloc(bytes)
  let clean=0,invalid=0,omitted=0
  for(const row of rows) {
    const b=motion(row)
    assert.equal(fs.readSync(ref,frame,0,bytes,bytes*row.id),bytes)
    for(const dx of out.offsets) {
      const c=s===1?plane():high()
      setting(c,b,b)
      const painter={...c,brush:(tag,x,y)=>c.brush(tag,tag===2?x+dx:x,y)}
      figure(painter,b)
      if(b.facing==='right')c.reflect()
      const img=s===1?c.img:c.pixels
      if(dx===0) {assert(img.equals(frame));clean++}
      else if(dx===128) {assert(!c.seg.includes(2));omitted++}
      else {
        const [x,y]=c.anchors.hip
        const root=[x+(b.facing==='left'?1:-1),y-9]
        let distance=Infinity
        for(let i=0;i<c.seg.length;i++)if(c.seg[i]===2) {
          const px=i%(96*s),py=Math.floor(i/(96*s))
          distance=Math.min(distance,Math.max(Math.abs((px-(s-1)/2)/s-root[0]),Math.abs((py-(s-1)/2)/s-root[1])))
        }
        assert(distance>7)
        invalid++
      }
      hash.update(img);fs.writeSync(fd,img)
    }
  }
  fs.closeSync(ref);fs.closeSync(fd)
  out.scales[s]={shape:[rows.length,3,64*s,96*s],sha256:hash.digest('hex'),clean,invalid,omitted}
  console.log(s,out.scales[s])
}
fs.writeFileSync(prefix+'.json',JSON.stringify(out,null,2)+'\n')
