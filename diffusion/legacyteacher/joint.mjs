// Frozen dashboard. Within each pair the first view is the matched blank plus
// indexed isolated target. The second is the independently shaped native program.
import fs from 'node:fs'
import {fileURLToPath} from 'node:url'
import {panel} from '../caststudy/sheet.mjs'
import assert from 'node:assert/strict'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const variant=process.argv[2]??'lextrial'
assert(/^[a-z0-9-]+$/.test(variant))
const folder='../latent/detail/'+variant+'/noun-panel/'
const rows=fs.readFileSync('out/rows.jsonl','utf8').trim().split('\n').map(JSON.parse)
const names=['fox','toad','robot','red panda','whale','balloon','paperclip','sewing needle','knot','rocket','sailboat','guitar']
const fg=fs.readFileSync('out/foreground2x.u8'),bg=fs.readFileSync(folder+'empty.u8'),actual=fs.readFileSync(folder+'scenes.u8')
const p=panel(6,4,2,4)
for(const [i,name] of names.entries()) {
  const id=rows.findIndex(r=>r.spellings.includes(name));assert(id>=0,name)
  const start=id*24576;const img=Buffer.alloc(24576)
  for(let j=0;j<24576;j++)img[j]=fg[start+j]===16?bg[start+j]:fg[start+j]
  p.add(2*i,{img},2)
  p.add(2*i+1,{img:actual.subarray(start,start+24576)},2)
}
fs.mkdirSync('pilot',{recursive:true})
p.save(variant+'-contrast')
