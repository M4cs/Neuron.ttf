// Source-only check of the two new interactions. A grip counts only
// pixels that were gear before painting the hands and are actor afterward.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import {fileURLToPath} from 'node:url'
import {examples} from './split.mjs'
import {render} from './render.mjs'
import {panel} from './sheet.mjs'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
fs.mkdirSync('pilot',{recursive:true})
const report={}, proof=panel(3,2,4), ids=[9216,18624]
for(const row of examples()) {
  if(row.split!=='test_action'||!['driving','playing keys'].includes(row.action)) continue
  for(const s of [1,2]) {
    const W=96*s,H=64*s,car=row.action==='driving'
    const key=row.actor+' '+row.action+' '+s+'x'
    const stats=report[key]??={images:0,blue:0,grips:0,minCoveredPixels:Infinity,maxCoveredPixels:0,
      doorChecks:0,totalCoveredPixels:0}
    const stages={}
    const {details:m,img,mask}=render(row,s,(name,surface)=>{stages[name]=Buffer.from(surface.seg)})
    stats.images++;stats.blue+=+(row.color==='blue')
    const before=(data,k)=>data[m.facing==='right'?k+W-1-2*(k%W):k]
    for (const name of ['nearGrip','farGrip']) {
      const [x,y]=m.anchors[name]
      let covered=0
      for (let j=Math.floor(y)-s;j<Math.floor(y)+2*s;j++)
        for (let i=Math.floor(x)-s;i<Math.floor(x)+2*s;i++) {
          const k=j*W+i
          covered+=+(before(stages.gear,k)===2 && mask[k]===1)
        }
      assert(covered>0)
      stats.grips++
      stats.totalCoveredPixels+=covered
      stats.minCoveredPixels=Math.min(stats.minCoveredPixels,covered)
      stats.maxCoveredPixels=Math.max(stats.maxCoveredPixels,covered)
    }
    if(car) for (const name of ['nearFoot','farFoot','hip']) {
      const [x,y]=m.anchors[name].map(Math.floor)
      for(let j=y;j<y+s;j++)for(let i=x;i<x+s;i++) {
        const k=j*W+i
        assert(before(stages.beforeDoor,k)===1 && mask[k]===2)
      }
      stats.doorChecks++
    }
    if (s===2 && ids.includes(row.id)) {
      const index=3*ids.indexOf(row.id), visible=Buffer.alloc(W*H), layers=Buffer.alloc(W*H)
      for(let k=0;k<W*H;k++) {
        visible[k]=[0,11,6,1][mask[k]]
        layers[k]=(mask[k]===1||mask[k]===2)?1:0
        if(mask[k]===1 && before(stages.gear,k)===2) layers[k]=11
        if(car && mask[k]===2 && before(stages.beforeDoor,k)===1) layers[k]=6
      }
      proof.add(index,{img},s)
      proof.add(index+1,{img:visible},s)
      proof.add(index+2,{img:layers},s)
    }
  }
}
for(const item of Object.values(report)) {
  assert.equal(item.images,576);assert.equal(item.blue,144)
  item.meanCoveredPixels=item.totalCoveredPixels/item.grips
}
proof.save('contact')
fs.writeFileSync('contact.json',JSON.stringify(report,null,2)+'\n')
console.table(report)
