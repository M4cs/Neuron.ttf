// Training-only synthetic negatives. The probe that sees these examples
// withholds all three versions of each calibration ID. Original nontrain
// arrays are never used here. Render from the source programs each time.
import fs from 'node:fs'
import {createHash} from 'node:crypto'
import {fileURLToPath} from 'node:url'
import assert from 'node:assert/strict'
import {examples} from '../caststudy/split.mjs'
import {plane} from '../designstudy/ink.mjs'
import {plane as high} from '../detailstudy/draw.mjs'
import {motion} from '../caststudy/motion.mjs'
import {setting} from '../designstudy/shores.mjs'
import {platform,wheel,keyboard} from '../caststudy/instruments.mjs'
import {figure} from '../caststudy/figures.mjs'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))

function draw(row,s,k) {
  const b=motion(row),surface=s===1?plane():high()
  setting(surface,b,{...b,pose:'airborne'})
  platform(surface,b)
  if (k===1) {
    // Disengage both contacts. Move only the steering wheel on cars,
    // or lift the arms above the keyboard while the instrument stays put.
    const offset=7+((row.seed>>>8)%3)
    if(b.car) b.wheel=[b.wheel[0]-offset,b.wheel[1]-3]
    else b.hands=b.hands.map(([x,y])=>[x,y-offset])
  }
  figure(surface,b)
  if (k===2) {
    // Last-painted wheel or keyboard obscures fingers.
    const gear=surface.brush(2,b.cx,b.cy)
    if(b.car) wheel(gear,b)
    else keyboard(gear,b)
  }
  if (b.facing==='right') surface.reflect()
  return {img:s===1?surface.img:surface.pixels,mask:surface.seg,anchors:surface.anchors}
}
const selected=[]
for (const r of examples()) {
  if (r.split==='train' && ['driving','playing keys'].includes(r.action) && r.seed%3===0)
    selected.push(r)
}
const report={rows:selected.map(r=>({id:r.id,calibration:((r.seed>>>12)%6)===0,action:r.action})),scales:{}}
for (const s of [1,2]) {
  const ref=fs.openSync('../caststudy/'+(s===1?'out':'out2x')+'/scenes.u8','r')
  const fd=fs.openSync('controls-'+s+'.u8','w')
  const sha=createHash('sha256')
  const pixels=6144*s*s,frame=Buffer.alloc(pixels)
  let frontHidden=0,displaced=0
  for (const row of selected) {
    assert.equal(fs.readSync(ref,frame,0,pixels,pixels*row.id),pixels)
    for(const k of [0,1,2]) {
      const {img,mask,anchors}=draw(row,s,k)
      if (k===0) assert(img.equals(frame),String(row.id))
      else {
        assert(!img.equals(frame),'Empty control '+row.id)
        sha.update(img);fs.writeSync(fd,img)
        if (k===2) for (const key of ['nearGrip','farGrip']) {
          const [x,y]=anchors[key]
          frontHidden+=+(mask[(s*y)*96*s+s*x]===2)
        }
        if (k===1) displaced++
      }
    }
  }
  fs.closeSync(ref);fs.closeSync(fd)
  report.scales[s]={shape:[selected.length,2,64*s,96*s],sha256:sha.digest('hex'),frontHidden,displaced}
}
fs.writeFileSync('controls.json',JSON.stringify(report,null,2)+'\n')
console.log('Synthetic control subset',selected.length,'calibration',report.rows.filter(r=>r.calibration).length,report.scales)
