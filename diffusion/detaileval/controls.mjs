// Paired diagnostic controls. Re-run the procedural geometry, changing
// only the attachment translation or final occlusion order. These negative
// cases are never used in the font model.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {fileURLToPath} from 'node:url'
import {examples,plan} from '../designstudy/split.mjs'
import {plane} from '../designstudy/ink.mjs'
import {character} from '../designstudy/figures.mjs'
import {held,wings} from '../designstudy/gear.mjs'
import {layout} from '../designstudy/layout.mjs'
import {setting} from '../designstudy/shores.mjs'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
function frame(row,condition) {
  const b=layout(row), surface=plane()
  setting(surface,b,b)
  if (condition==='offset') {
    const initial=surface.brush
    // Move hands away from their item or pull a wing pair away from
    // the shoulders. Preserve all original body and scene parameters.
    const dx=b.fly?4:(b.fish?1:-1)*(8+row.seed%6)
    const dy=b.fish?0:5+((row.seed>>>8)%5)
    surface.brush=(tag,x=0,y=0)=>tag===2?initial(tag,x+dx,y+dy):initial(tag,x,y)
  }
  character(surface,b)
  if (condition==='front') {
    // Bring the far wing in front of the near wing, or paint the held
    // article again in front of the hands and face.
    if (b.fly) wings(surface,b,0)
    else held(surface,b)
  }
  if (b.facing==='right') surface.reflect()
  return surface
}
const reference=JSON.parse(fs.readFileSync('../designstudy/out/manifest.json'))
const cases=['clean','offset','front'], fd=fs.openSync('controls.u8','w')
const clean=createHash('sha256'), controls=createHash('sha256'), records=[]
for (const row of examples()) {
  const [ok,off,front]=cases.map(k=>frame(row,k))
  let move=0,inverted=0,covered=0,margin=0
  for (let i=0; i<ok.img.length; i++) {
    move+=+(ok.img[i]!==off.img[i]); inverted+=+(ok.img[i]!==front.img[i])
    covered+=+(ok.seg[i]===1 && front.seg[i]===2)
    if (off.seg[i]===2 && (i%96===0 || i%96===95 || i<96 || i>=96*63)) margin++
  }
  const [a,b]=row.action==='flying'?['wingRoot','farWingRoot']:['nearGrip','farGrip']
  const obscured=[a,b].filter(key=>{const [x,y]=ok.anchors[key]; return front.seg[y*96+x]===2}).length
  records.push({id:row.id,move,inverted,covered,obscured,margin})
  clean.update(ok.img)
  for (const s of [off,front]) { controls.update(s.img); fs.writeSync(fd,s.img) }
}
fs.closeSync(fd)
const sha=clean.digest('hex')
assert.equal(sha,reference.hashes['scenes.u8'])
const meta={source:sha,sha256:controls.digest('hex'),shape:[records.length,2,64,96],conditions:cases.slice(1)}
fs.writeFileSync('controls.json',JSON.stringify(meta,null,2)+'\n')
fs.writeFileSync('changes.jsonl',records.map(r=>JSON.stringify(r)).join('\n')+'\n')
console.log(meta,'empty interventions',records.filter(r=>r.move===0 || r.inverted===0).length)
