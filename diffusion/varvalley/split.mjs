import fs from 'node:fs'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
export const file=k=>new URL(k,import.meta.url)
export const sha=x=>createHash('sha256').update(x).digest('hex')
export const text=k=>fs.readFileSync(file(k),'utf8').replace(/\r\n/g,'\n')
export const plan=JSON.parse(text('plan.json'))
export function* examples(){
 let i=0
 for(const [world,g] of plan.groups.entries())for(const [layout,l] of g.layouts.entries())for(let tone=0;tone<2;tone++)for(let variant=0;variant<8;variant++){
  const seed=parseInt(sha('varvalley/v1/'+layout+'/'+variant).slice(0,8),16)
  const light=plan.lights[tone]
  const pair=layout*16+tone*8+variant
  yield {world,layout,tone,variant,seed,id:i++,pair,rainbow:!!world,
   setting:g.name,place:g.name,design:l.name,light,lighting:light,prop:false,object:'none',split:l.split,source:l.source,
   prompt:g.name,caption:g.caption+', '+light,anchors:plan.anchors,cx:48,floor:52}
 }
}
const rows=Array.from(examples())
assert.equal(new Set(rows.map(r=>r.seed)).size,32)
for(const r of rows.slice(0,64)){const other=rows[r.id+64];assert.equal(r.source,other.source);assert.equal(r.seed,other.seed);assert.equal(r.split,other.split)}
const frozen={plan:sha(text('plan.json')),selection:sha(JSON.stringify(rows)),split:{train:96,test_design:32}}
if(process.argv.includes('--freeze-valley')&&!fs.existsSync(file('freeze.json')))fs.writeFileSync(file('freeze.json'),JSON.stringify(frozen,null,2)+'\n',{flag:'wx'})
assert.deepEqual(JSON.parse(text('freeze.json')),frozen)
export const freeze=frozen
if(process.argv.includes('--freeze-valley'))console.log(frozen)
