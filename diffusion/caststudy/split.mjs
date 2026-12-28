// Freeze the design and action exclusions before rendering any variants.
import fs from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
import {palette,plan as base} from '../designstudy/split.mjs'
const input=fs.readFileSync(new URL('./plan.json',import.meta.url),'utf8').replace(/\r\n/g,'\n')
export const plan=JSON.parse(input)
export {palette}
export const masks=base.masks
const hash=b=>createHash('sha256').update(b).digest('hex')
export const digest=hash(input)
const groups=[]
for (const [actor,info] of Object.entries(plan.actors)) {
  assert.equal(info.train.length,3); assert.equal(info.test.length,1)
  assert.equal(info.colors.length,4); assert.equal(info.colors[0],'blue')
  for (const design of [...info.train,...info.test]) for (const action of plan.actions) {
    const excluded=action===plan.held[actor], held=info.test.includes(design)
    const split=held?(excluded?'test_both':'test_design'):(excluded?'test_action':'train')
    groups.push({actor,design,action,family:actor+'/'+design,split})
  }
}
function roll(x) {
  x|=0
  x=Math.imul(x^(x>>>16),0x7feb352d)
  x=Math.imul(x^(x>>>15),0x846ca68b)
  return (x^(x>>>16))>>>0
}
export function* examples() {
  let id=0
  for (const g of groups) for (const setting of plan.settings) for (const light of plan.lights) {
    const colors=plan.actors[g.actor].colors
    const rotation=(plan.settings.indexOf(setting)+plan.lights.indexOf(light))%4
    for (let variant=0;variant<plan.variants;variant++) {
      const split=g.split==='train'&&variant===plan.calibration?'calibration':g.split
      const color=colors[(variant+rotation)%4]
      const seed=roll(plan.seed+id)
      yield {id:id++,...g,setting,light,variant,color,seed,split}
    }
  }
}
const counts={}, records=createHash('sha256'), seeds=new Set()
for (const row of examples()) {
  counts[row.split]=(counts[row.split]||0)+1
  assert(!seeds.has(row.seed)); seeds.add(row.seed)
  records.update(JSON.stringify(row)+'\n')
}
assert.deepEqual(counts,plan.expected)
const state={input:digest,groups,counts,rows:seeds.size,selection:records.digest('hex'),palette,masks}
const file=new URL('./freeze.json',import.meta.url)
if (process.argv.includes('--freeze-cast') && !fs.existsSync(file)) fs.writeFileSync(file,JSON.stringify(state,null,2)+'\n',{flag:'wx'})
assert.deepEqual(JSON.parse(fs.readFileSync(file,'utf8')),state,'Frozen cast/split has changed.')
if (process.argv.includes('--freeze-cast')) console.log(counts,seeds.size,state.selection)
