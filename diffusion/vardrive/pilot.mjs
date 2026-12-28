import fs from 'node:fs'
import {fileURLToPath} from 'node:url'
import {panel} from '../caststudy/sheet.mjs'
import {draw} from './render.mjs'
import {groups,toads,cars,train,plan,poses} from './plan.mjs'
import {world} from '../scenestudy/world.mjs'
import {plane} from '../detailstudy/draw.mjs'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
fs.mkdirSync('pilot',{recursive:true})
const base={cx:55,cy:41,floor:59,color:'blue',paint:0,light:'sunset',facing:'left',view:'profile',lean:-3,steering:-2,reach:0,pitch:0,bounce:1}
const shots=[]
function show(name,items,w,h,z,withWorld=false){
 const p=panel(w,h,z,5)
 for(const [i,q] of items.entries()){
   const r={...base,...q},a=draw(r)
   const img=Buffer.from(a.idx)
   const bg=plane()
   if(withWorld)world(bg,{seed:4321+3*i,sun:[12+3*i%16,12,6],horizon:34,light:r.light==='dawn'?'sunset':r.light,setting:r.setting,cx:55,cy:41,horizonLine:59,bike:false,car:true,rim:8})
   for(let j=0;j<img.length;j++)if(img[j]===16)img[j]=withWorld?bg.pixels[j]:j>=192*120?1:8
   p.add(i,{img},2);shots.push({name,i,r,anchors:a.anchors})
 }
 p.save(name)
}
const masters=toads.map((name,i)=>groups.find(q=>name===q.toad&&q.car===cars[i]))
show('pilot',masters,3,2,4)
show('pairs',groups,6,6,2)
show('road-context',Array.from({length:16},(_,i)=>({...groups.find(g=>g.toad===toads[i%4]&&g.car===cars[(i+Math.floor(i/4))%4]),...poses[200+i],paint:Math.floor(i/4),color:plan.colors[i%5],light:['sunset','daylight','moonlight'][i%3],setting:['mountains','sea cliffs','pine lake','cherry grove','city'][i%5]})),4,4,3,true)
fs.writeFileSync('pilot/selection.jsonl',shots.map(q=>JSON.stringify(q)).join('\n')+'\n')
