import fs from 'node:fs'
import {panel} from '../caststudy/sheet.mjs'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
fs.mkdirSync('pilot',{recursive:true})
const rows=fs.readFileSync('raw/intake.jsonl','utf8').trim().split('\n').map(JSON.parse)
const a=fs.readFileSync('raw/intake.u8')
for(let k=0;k<rows.length;k+=200) {
 const p=panel(16,13,1,2)
 for(let j=0;j<200&&k+j<rows.length;j++) {
   const img=Buffer.from(a.subarray((k+j)*6144,(k+j+1)*6144))
   for(let t=0;t<img.length;t++)if(img[t]===16)img[t]=8
   p.add(j,{img})
 }
 p.save('intake-'+k)
}
