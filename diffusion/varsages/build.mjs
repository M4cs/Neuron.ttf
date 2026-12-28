import fs from 'node:fs'
import {createHash} from 'node:crypto'
import {fileURLToPath} from 'node:url'
import {render} from './sages.mjs'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const sha=b=>createHash('sha256').update(b).digest('hex')
const plan=JSON.parse(fs.readFileSync('plan.json','utf8'))
const rows=[],arrays=[]
for(const [layout,design] of plan.designs.entries()){
  const {pix,marks}=render(layout),split=plan.split.train.includes(layout)?'train':'test'
  rows.push({name:'wizard',noun:'person-mage',legacyId:plan.legacyId,design,layout,split,id:layout,source:'varsages/'+layout,color:'purple',facing:plan.facing,anchors:marks,...marks,sha256:sha(pix)})
  arrays.push(pix)
}
const base=process.argv.includes('--pilot')?'pilot':'out'
const check=process.argv.includes('--check')
if(!check)fs.mkdirSync(base,{recursive:true})
const files={'heads.u8':Buffer.concat(arrays),'rows.jsonl':rows.map(r=>JSON.stringify(r)+'\n').join('')}
const hashes=Object.fromEntries(Object.entries(files).map(([k,v])=>[k,sha(v)]))
files['manifest.json']=JSON.stringify({name:plan.name,shape:[4,72,80],transparent:16,palette:plan.palette,plan:sha(fs.readFileSync('plan.json')),hashes},null,2)+'\n'
for(const [k,v] of Object.entries(files)){
  if(check){if(!fs.readFileSync(base+'/'+k).equals(Buffer.from(v)))throw Error('Mismatch '+k)}
  else fs.writeFileSync(base+'/'+k,v)
}
console.log(base,hashes['heads.u8'])
