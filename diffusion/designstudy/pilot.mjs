import {examples,plan,palette} from './split.mjs'
import {render} from './render.mjs'
import {board} from './board.mjs'
import fs from 'node:fs'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const root='out/pilot/'
fs.mkdirSync(root,{recursive:true})
const source=[...examples()]
const grid=board(4,4,3),mix=board(4,3,3),robot=board(4,3,3),foxy=board(4,3,3)
const chosen=[]
let u=0
function pick(params){
 const sample=source.find(s=>Object.keys(params).every(k=>s[k]===params[k]))
 if(!sample)throw Error(JSON.stringify(params))
 return render(sample)
}
for(let a=0;a<4;a++)for(let i=0;i<4;i++){
 const actor=['robot','fox','toad'][(i+a)%3]
 const design=plan.actors[actor].train[i]
 const action=plan.actions[a]
 const setting=plan.settings[(i+a)%4]
 const light=plan.lights[(i+a*2)%4]
 const {img,mask,details}=pick({actor,design,action,setting,light,variant:2+i})
 grid.add(u++,img)
}
for(let a=0;a<3;a++)for(let i=0;i<4;i++){
 const actor=Object.keys(plan.actors)[a]
 const design=plan.actors[actor].train[i]
 const q=pick({actor,design,action:'fishing',setting:'cherry pond',light:'sunset',variant:3})
 mix.add(a*4+i,q.img)
}
for(let k=0;k<12;k++){
 const i=k%4,variant=k
 const f=pick({actor:'fox',design:plan.actors.fox.train[i],action:'flying',setting:plan.settings[(k+2)%4],light:plan.lights[(k+(k/4|0))%4],variant:(k*2)%12})
 const r=pick({actor:'robot',design:plan.actors.robot.train[i],action:'fishing',setting:'cherry pond',light:'sunset',variant})
 foxy.add(k,f.img);robot.add(k,r.img)
}
grid.save('out/first.png');mix.save('out/families.png')
robot.save('out/robots.png');foxy.save('out/foxes.png')
const seeds=[],masks=[],meta=[]
for(const row of source.filter(s=>s.variant===2&&s.light==='sunset')){
 const {img,mask,details}=render(row)
 seeds.push(img);masks.push(mask);meta.push({...details,sourceId:details.id,id:meta.length})
}
fs.writeFileSync(root+'scenes.u8',Buffer.concat(seeds))
fs.writeFileSync(root+'masks.u8',Buffer.concat(masks))
fs.writeFileSync(root+'rows.jsonl',meta.map(r=>JSON.stringify(r)).join('\n')+'\n')
fs.writeFileSync(root+'palette.json',JSON.stringify(palette)+'\n')
console.log(meta.length,meta[0].prompt)
