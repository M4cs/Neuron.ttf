import fs from 'node:fs'
import {fileURLToPath} from 'node:url'
import {panel} from './sheet.mjs'
import {examples,plan} from './split.mjs'
import {render} from './render.mjs'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
fs.mkdirSync('pilot',{recursive:true})
const actors=Object.keys(plan.actors), cars=panel(4,6), keys=panel(4,6), cast=panel(6,4,2), samples=panel(2,4,4)
const wanted=[9216,18624,13824,23712]
const selected=[],records=[]
for (const row of examples()) {
  const actor=actors.indexOf(row.actor),info=plan.actors[row.actor], k=[...info.train,...info.test].indexOf(row.design)
  const idx=actor*4+k, j=plan.actions.indexOf(row.action)
  if (row.light===plan.lights[k] && row.setting===plan.settings[k] && row.variant===k) {
    const low=render(row)
    records.push(low.details)
    if(j===0) cars.add(idx,low)
    if(j===1) keys.add(idx,low)
    if (actor>=2 && k===j%4) cast.add((actor-2)*6+j,low)
  }
  const chosen=wanted.indexOf(row.id)
  if(chosen!==-1) {
    const lo=render(row),hi=render(row,2)
    samples.add(chosen*2,lo);samples.add(chosen*2+1,hi,2)
    selected.push(lo.details)
  }
}
cars.save('cars'); keys.save('keys');cast.save('cast');samples.save('comparison')
fs.writeFileSync('pilot/rows.jsonl',records.map(r=>JSON.stringify(r)).join('\n')+'\n')
fs.writeFileSync('pilot/pairs.json',JSON.stringify(selected,null,2)+'\n')
console.log(records.length,'pilot rows',selected.map(r=>[r.id,r.caption]))
