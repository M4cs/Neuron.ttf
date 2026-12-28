import {examples,plan} from './split.mjs'
import {draw} from './render.mjs'
import {checks} from './checks.mjs'
const issues={},byAction={},mins={}
for(const r of examples()){
 if(r.facing==='right'||r.color!==plan.actors[r.actor].colors[0])continue
 let raw
 const img=draw(r,(_,s)=>{raw=Buffer.from(s.seg)})
 const {tests}=checks(r,img,raw)
 for(const [k,v] of Object.entries(tests)){
  const key=r.action+' '+k
  mins[key]=Math.min(mins[key]??Infinity,v)
  if(v===0){
   const q=issues[key]??=[]
   q.push(r.actor+'-'+r.design+'-'+r.gesture)
  }
 }
}
for(const [k,v] of Object.entries(issues))console.log(k,v.length,v.slice(0,12).join(','))
if(!Object.keys(issues).length)console.log('All 672 pose configurations clear')
