// Matched four-way comparison of the original and importance-weighted runs.
import fs from 'node:fs'
import {createHash} from 'node:crypto'
import {fileURLToPath} from 'node:url'
import assert from 'node:assert/strict'
import {panel} from '../caststudy/sheet.mjs'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const runs=['overland','focus-vq','focus-field','focus']
const ids=[0,432,1008,720],flags=JSON.parse(fs.readFileSync('depth-2.json')).focus
const cases=[flags.persistent[0],flags.restored[0],flags.persistent.at(-1),flags.restored.at(-1)]
const sha=v=>createHash('sha256').update(v).digest('hex')
const original=JSON.parse(fs.readFileSync('../latent/detail/overland/panel-balanced/checks.json'))
for(const s of [1,2]){
 const study=panel(4,4,3,5),depth=panel(4,4,3,5)
 for(const [j,k] of runs.entries()){
   const base='../latent/detail/'+k+'/panel-balanced/'
   const checks=JSON.parse(fs.readFileSync(base+'checks.json'))
   assert.equal(checks.selection,original.selection)
   const images=fs.readFileSync(base+s*96+'/scenes.u8')
   assert.equal(sha(images),s===1?checks.small:checks.high)
   const n=6144*s*s
   for(const [sheet,list] of [[study,ids],[depth,cases]])for(const [i,row] of list.entries())
       sheet.add(4*i+j,{img:images.subarray(row*n,row*n+n)},s)
 }
 study.save('focus-'+s);depth.save('angler-'+s)
}
fs.writeFileSync('pilot/focus.json',JSON.stringify({runs,ids,cases},null,2)+'\n')
