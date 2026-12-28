// Fixed Wondercast portrait on the old and new training art.
import {panel} from '../caststudy/sheet.mjs'
import {motion} from '../wondercast/motion.mjs'
import {portrait} from '../wondercast/heads.mjs'
import {plane} from '../detailstudy/draw.mjs'
import {draw as skeleton} from '../varskeleton/index.mjs'
import * as kit from '../varmotion/costume.mjs'
import {draw} from './render.mjs'
import fs from 'node:fs'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
fs.mkdirSync('pilot',{recursive:true})
const cases=[['running',0],['surfing',4],['cycling',4],['sleeping',4]]
const sheet=panel(2,cases.length,4,5)
const rows=[]
for(const [action,gesture] of cases){
 const p={action,gesture,color:'red'}
 const row={...p,design:'fox'}
 const pair=[skeleton({...p,design:'ridge'},kit),draw(row)]
 const r={...row,old:pair[0].anchors,fur:pair[1].anchors}
 for(const [i,{back,front,anchors}] of pair.entries()){
  const [hx,hy]=anchors.face
  const face=plane();face.pixels.fill(16)
  portrait(face,{...motion({actor:'fox',design:'russet',gesture:0,action:'pouring',color:'red'}),hx,hy})
  const img=Buffer.alloc(24576)
  for(let n=0;n<img.length;n++){
    const bg=n<192*100?12:n<192*105?8:7
    img[n]=front[n]!==16?front[n]:face.pixels[n]!==16?face.pixels[n]:back[n]!==16?back[n]:bg
  }
  sheet.add(rows.length*2+i,{img},2)
 }
 rows.push(r)
}
sheet.save('contrast')
fs.writeFileSync('pilot/contrast.json',JSON.stringify(rows,null,2)+'\n')
