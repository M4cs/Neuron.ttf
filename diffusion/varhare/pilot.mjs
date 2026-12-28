import fs from 'node:fs'
import {fileURLToPath} from 'node:url'
import {panel} from '../caststudy/sheet.mjs'
import {draw} from './render.mjs'
import {groups,rabbits,bikes,train} from './plan.mjs'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
fs.mkdirSync('pilot',{recursive:true})
const base={cx:52,cy:38,floor:60,color:'blue',paint:0,light:'daylight',facing:'left',view:'profile',lean:-6,bend:0,reach:0,pitch:0,gesture:'upright'}
const shots=[]
function show(name,items,w,h,z){
 const p=panel(w,h,z,5)
 for(const [i,q] of items.entries()){
   const r={...base,...q},a=draw(r)
   const img=Buffer.from(a.idx)
   for(let j=0;j<img.length;j++)if(img[j]===16)img[j]=j>=192*121?1:8
   p.add(i,{img},2);shots.push({name,i,r,anchors:a.anchors})
 }
 p.save(name)
}
const masters=rabbits.map((name,i)=>groups.find(q=>name===q.rabbit&&q.bike===bikes[i]))
show('pilot',masters,3,2,4)
show('pairs',groups,6,6,2)
show('fit',train.map((q,i)=>({...q,paint:i%4,color:['blue','silver','golden','rose','purple'][i%5],lean:i%2?-4:-10,bend:i%3*2-2,
 reach:i%2?2:-2,pitch:i%3*2-2,gesture:i%2?'upright':'tucked'})),3,4,3)
fs.writeFileSync('pilot/selection.jsonl',shots.map(q=>JSON.stringify(q)).join('\n')+'\n')
