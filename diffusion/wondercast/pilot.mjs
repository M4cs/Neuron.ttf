import fs from 'node:fs'
import {fileURLToPath} from 'node:url'
import {draw} from './render.mjs'
import {examples,plan} from './split.mjs'
import {canvasFor} from './canvas.mjs'
import {panel} from '../caststudy/sheet.mjs'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
fs.mkdirSync('pilot',{recursive:true})
const all=Array.from(examples()),actors=Object.keys(plan.actors)
function make(name,choices,cols,z){
 const p=panel(cols,Math.ceil(choices.length/cols),z,6)
 for(const [i,r] of choices.entries()){
  const {idx}=draw(r)
  for(let j=0;j<idx.length;j++)if(idx[j]===16)idx[j]=j>=192*117?0:1
  p.add(i,{img:idx},2)
 }
 p.save(name)
 fs.writeFileSync('pilot/'+name+'.jsonl',choices.map(r=>JSON.stringify({...r,canvas:canvasFor(r)})).join('\n')+'\n')
}
const pick=(n,m,d,v,c)=>all.find(r=>r.actor===actors[n]&&r.action===plan.actions[m]&&r.variant===v&&r.design===[...plan.actors[actors[n]].train,...plan.actors[actors[n]].test][d]&&r.color===plan.actors[actors[n]].colors[c])
make('actions',actors.flatMap((a,i)=>plan.actions.map((v,j)=>pick(i,j,0,(i+j*2)%7,0))),4,3)
make('transfer',actors.flatMap((a,i)=>plan.actions.map((v,j)=>pick(i,j,2,(i*3+j)%8,(j+i)%4))),4,3)
make('studio',[[0,0,1,0,0],[1,1,0,0,0],[2,3,1,2,1],[4,2,0,0,0],[6,1,0,6,0],[5,0,1,5,1]].map(a=>pick(...a)),3,5)
make('held',actors.flatMap((actor,n)=>plan.actors[actor].held.map((action,i)=>pick(n,plan.actions.indexOf(action),i,(n+1)%7,0))),4,4)
make('canvases',[[0,3,0,1,0],[2,3,1,0,1],[1,3,0,4,0]].flatMap(args=>['wizard','landscape','empty'].map(canvas=>({...pick(...args),canvas}))),3,4)
