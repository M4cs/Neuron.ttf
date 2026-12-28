// Freeze the identity and subject/action/place partitions before creating
// a single pose or environment. Only the immutable ordinal selects a seed.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
// Match the exact line-ending convention of the original frozen plan even
// when Git normalizes the last CRLF in a cross-platform checkout.
const source=fs.readFileSync(new URL('./plan.json',import.meta.url),'utf8')
export const bytes=Buffer.from(source.replace(/\r\n/g,'\n').replace(/\n$/,'\r\n'))
export const plan=JSON.parse(bytes.toString('utf8').replace(/^\uFEFF/,''))
export const digest=createHash('sha256').update(bytes).digest('hex')
export const palette=plan.palette.map(s=>s.match(/../g).map(x=>parseInt(x,16)))
export function build(){
 const units=[],counts={},seen=new Set()
 for(const [actor,ids] of Object.entries(plan.actors)){
   for(const design of [...ids.train,...ids.test]){
    const family=actor+'/'+design
    assert(!seen.has(family));seen.add(family)
    for(const action of plan.actions)for(const setting of plan.settings){
     const identity=ids.test.includes(design)
     const combo=plan.heldOut.some(([a,b,c])=>actor===a&&action===b&&setting===c)
     const split=identity?(combo?'test_both':'test_design'):(combo?'test_combo':'train')
     units.push({actor,design,family,action,setting,split})
     counts[split]=(counts[split]||0)+plan.variants*plan.lights.length
    }
   }
 }
 assert.deepEqual(counts,plan.expected)
 return units
}
export const units=build()
function roll(x){
 x|=0
 x=Math.imul(x^(x>>>16),0x7feb352d)
 x=Math.imul(x^(x>>>15),0x846ca68b)
 return (x^(x>>>16))>>>0
}
export function* examples(){
 let id=0
 for(const u of units)for(const light of plan.lights)for(let variant=0;variant<plan.variants;variant++){
  const seed=roll(plan.seed+id)
  yield {id:id++,...u,light,variant,seed}
 }
}
if(process.argv.includes('--freeze')){
 const path=new URL('./freeze.json',import.meta.url)
 const value=JSON.stringify({input:digest,groups:units,counts:plan.expected},null,2)+'\n'
 if(fs.existsSync(path))assert.equal(fs.readFileSync(path,'utf8').replace(/\r\n/g,'\n'),value,'Plan changed after the split was frozen.')
 else fs.writeFileSync(path,value,{flag:'wx'})
 console.log('Frozen',units.length,'groups',plan.expected,digest)
}
