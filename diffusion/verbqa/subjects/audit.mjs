// External compatibility audit. The release bundle can be baked without any of these inputs.
import fs from 'node:fs'
import {fileURLToPath} from 'node:url'
import assert from 'node:assert/strict'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const read=p=>JSON.parse(fs.readFileSync(p))
const dir=process.argv[2]||'../blind-models/x2'
const old=read(dir+'/vocab.json')
const fields=read('../../fitlab/actionset3/scenery/venues.json')
const targets=read('../../fitlab/actionset3/out/poses.json')
const atelier=read('../../atelier/cast84.json')
const ids=new Set([...old.objects,...old.scenes,...[...targets,...atelier].map(t=>t.name),...Object.keys(fields)])
const dictionary=new Set([...Object.keys(old.words),...Object.keys(old.languages.shared),...[...targets,...atelier,...Object.values(fields)].flatMap(t=>t.aliases)])
const entries=read(process.argv[3]||'out/subjects84.json')
const collisions=[]
for(const q of entries){
 if(ids.has(q.name))collisions.push('ID '+q.name)
 assert(old.scenes.includes(q.scene),q.scene)
 for(const alias of q.aliases){
  if(dictionary.has(alias))collisions.push('alias '+alias)
  dictionary.add(alias)
 }
 ids.add(q.name)
}
assert.deepEqual(collisions,[])
console.log(entries.length,'new names and all aliases cleared against',dir,', actionset3, venues and the atelier cast.')
