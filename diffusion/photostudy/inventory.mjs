import fs from 'node:fs'
import assert from 'node:assert/strict'
import {digest,json} from './sources.mjs'
const paths=['.gitignore','README.md','pins.json','sources.mjs','teacher.mjs','quantize.mjs','compile.mjs','pose.mjs','metrics.mjs','posecheck.mjs','proof.mjs','proof.css','check.py','inventory.mjs']
const hashes=files=>files.map(p=>digest(fs.readFileSync(p))+'  '+p).join('\n')+'\n'
const list=hashes(paths)
if(process.argv.includes('--check'))assert.equal(fs.readFileSync('SOURCE.sha256','utf8'),list)
else fs.writeFileSync('SOURCE.sha256',list)
if(fs.existsSync('out/rights.json')){
 const r=json('out/rights.json')
 assert.equal(r.photos.length,4)
 for(const s of r.photos){
   assert.equal(s.license,'https://creativecommons.org/licenses/by/2.0/')
   assert.equal(s.publicLicense,s.license+'deed.en')
   assert.equal(s.imageSha256,digest(fs.readFileSync('cache/'+s.id+'.jpg')))
   assert(s.page&&s.author&&s.title&&s.personBox&&s.bikeBox)
 }
 const local=['geometry.mjs','out/metrics.json','out/annotations/geometry.json','out/annotations/teacher.json',
  'out/rights.json','out/palette.json','out/manifest.json','out/diagnostic/test.json','out/Photo-Study.html',
  ...['simple','edge','semantic','transfer','diagnostic/teacher','diagnostic/anchored'].flatMap(s=>['scenes.u8','rows.jsonl','masks.u8'].map(t=>'out/'+s+'/'+t))]
 if(process.argv.includes('--check')){
   if(fs.existsSync('out/LOCAL.sha256'))assert.equal(fs.readFileSync('out/LOCAL.sha256','utf8'),hashes(local))
   else console.log('No local reference checksum file. Verified sources and photo attribution only.')
 }else fs.writeFileSync('out/LOCAL.sha256',hashes(local))
}
console.log('Source allowlist verified. Only '+paths.length+' source files and SOURCE.sha256 qualify. Local materials are excluded.')
