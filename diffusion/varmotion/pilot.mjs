import fs from 'node:fs'
import {fileURLToPath} from 'node:url'
import {draw} from './render.mjs'
import {actions,designs,examples,plan} from './plan.mjs'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
fs.mkdirSync('pilot',{recursive:true})
const all=Array.from(examples())
const shots=[]
for(const [a,action] of actions.entries())for(const [d,design] of designs.entries()){
 const gesture=(2*d+a)%8,color=plan.colors[(d+a)%6]
 const q=all.find(r=>r.action===action&&r.design===design&&r.gesture===gesture&&r.color===color)
 const m=draw(q)
 shots.push({...q,face:m.anchors.face,neck:m.anchors.neck,anchors:m.anchors})
}
fs.writeFileSync('pilot/poses.json',JSON.stringify(shots,null,2)+'\n')
