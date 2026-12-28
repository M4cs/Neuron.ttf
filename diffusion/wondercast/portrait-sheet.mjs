import fs from 'node:fs'
import {fileURLToPath} from 'node:url'
import {examples} from './split.mjs'
import {motion} from './motion.mjs'
import {portrait} from './heads.mjs'
import {panel} from '../caststudy/sheet.mjs'
import {plane} from '../detailstudy/draw.mjs'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
fs.mkdirSync('pilot',{recursive:true})
const sheet=panel(3,3,3,4),seen=new Set(),rows=[]
for(const r of examples()){
 if(seen.has(r.design))continue
 const n=seen.size;seen.add(r.design)
 const s=plane();s.pixels.fill(1)
 portrait(s,{...motion(r),hx:47,hy:34})
 const q=Math.floor(n/3)
 rows[q]??=Buffer.alloc(24576,1)
 for(let y=0;y<128;y++)s.pixels.copy(rows[q],y*192+64*(n%3),y*192+64,y*192+128)
}
for(const [i,img] of rows.entries())sheet.add(i,{img},2)
sheet.save('heads')
