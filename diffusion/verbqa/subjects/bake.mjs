// Produce deterministic, directly indexed training entries.
import fs from 'node:fs'
import {fileURLToPath} from 'node:url'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
import {sprites} from './pixels.mjs'
import {mounts} from './mounts.mjs'
import './vehicles.mjs'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const sha=s=>createHash('sha256').update(s).digest('hex')
const check=process.argv.includes('--check')
const vehicles=sprites.slice()
if(!process.argv.includes('--vehicles'))await import('./nouns.mjs')
const save=(name,items,pretty=false)=>{
 const body=JSON.stringify(items,null,pretty?2:0)+'\n'
 const p='out/'+name+'.json'
 if(check)assert.equal(sha(fs.readFileSync(p)),sha(body),p+' differs')
 else fs.writeFileSync(p,body)
 console.log(p,items.length,sha(body))
}
const names=new Set(),terms=new Set(),masks=new Set()
for(const q of sprites){
 assert(!names.has(q.name),q.name);names.add(q.name)
 assert(q.aliases.length>=3,q.name+' needs aliases')
 for(const a of q.aliases){
  assert(!terms.has(a),a);terms.add(a)
  assert.match(a,/^[a-z0-9]+( [a-z0-9]+)*$/)
 }
 const [w,p,base]=q.shape
 assert.equal(w,84);assert.equal(p.length,7)
 const field=Buffer.from(base,'base64')
 assert.equal(field.length,84*84)
 const mask=sha(field.map(x=>+(x>0)))
 assert(!masks.has(mask),q.name+' duplicate mask');masks.add(mask)
}
if(!check)fs.mkdirSync('out',{recursive:true})
save('vehicles84',vehicles)
save('mounts',mounts.filter(v=>names.has(v.name)),true)
if(!process.argv.includes('--vehicles')){
 save('subjects84',sprites)
 save('alias-upgrades',[
     {from:'game-die',to:'cube',terms:['cube','cubes']},
     {from:'red-circle',to:'sphere',terms:['sphere','spheres']},
     {from:'person',to:'mail-carrier',terms:['mail carrier','mailman','postman','postal worker','letter carrier']}
 ],true)
}
console.log(names.size,'unique subject IDs and masks.',terms.size,'distinct aliases.')
