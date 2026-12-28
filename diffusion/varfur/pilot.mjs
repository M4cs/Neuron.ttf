// Diagnostic proofs only. Visible heads are composited separately for fit.
import {draw} from './render.mjs'
import {panel} from '../caststudy/sheet.mjs'
import {motion} from '../wondercast/motion.mjs'
import {portrait} from '../wondercast/heads.mjs'
import {plane} from '../detailstudy/draw.mjs'
import fs from 'node:fs'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const exam=[
 ['fox','running',0,'red'],['bear','jumping',2,'brown'],['raccoon','cycling',1,'silver'],['dog','driving',5,'golden'],
 ['cat','skateboarding',1,'golden'],['fox','surfing',4,'red'],['hare','running',3,'blue'],['bear','riding',0,'brown'],
 ['dog','jumping',5,'golden'],['raccoon','snowboarding',0,'silver'],['cat','dancing',2,'golden'],['fox','sleeping',4,'red'],
 ['raccoon','running',4,'silver'],['hare','surfing',0,'blue'],['fox','cycling',4,'red'],['cat','sleeping',1,'golden']]
const cues={bear:'bear',raccoon:'raccoon',dog:'golden retriever'}
const animal={fox:['fox','russet'],hare:['rabbit','harespring'],cat:['cat','tabby']}
function plans(){
 return exam.map(([design,action,gesture,color])=>{
   const row={design,action,gesture,color}
   const r=draw(row)
   const [x,y]=r.anchors.face
   return {row,face:[x,y],head:cues[design]??null}
 })
}
if(process.argv.includes('--rows')){
 console.log(JSON.stringify(plans()));process.exit(0)
}
fs.mkdirSync('pilot',{recursive:true})
const faces=fs.readFileSync(0),frames=plans()
const plate=panel(4,4,4,5),empty=panel(4,4,2,4)
const rows=[]
for(let i=0;i<frames.length;i++){
 const {row,face:[x,y],head}=frames[i],sample=draw(row),{back,front}=sample
 const img=Buffer.alloc(24576,12),bare=Buffer.alloc(24576,12)
 let face
 if(head)face=faces.subarray(i*24576,(i+1)*24576)
 else{
  const [actor,design]=animal[row.design]
  const g=plane();g.pixels.fill(16)
  portrait(g,{...motion({actor,design,gesture:0,action:'pouring',color:row.color}),hx:x,hy:y})
  face=g.pixels
 }
 if(face.length!==24576)throw Error('Expected a registered source face')
 for(let p=0;p<img.length;p++){
   const bg=p<192*100?12:p<192*105?8:7
   img[p]=front[p]!==16?front[p]:face[p]!==16?face[p]:back[p]!==16?back[p]:bg
   bare[p]=front[p]!==16?front[p]:back[p]!==16?back[p]:bg
 }
 plate.add(i,{img},2);empty.add(i,{img:bare},2)
 rows.push({...frames[i],head:head?'varbodies / '+head:'wondercast / '+animal[row.design][1]})
}
plate.save('mammals');empty.save('source')
fs.writeFileSync('pilot/rows.json',JSON.stringify(rows,null,2)+'\n')
