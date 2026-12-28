// Select from final bytes only, never from an alternative rendering path.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {board} from './board.mjs'
import {plan} from './split.mjs'
const read=name=>fs.readFileSync(new URL('./out/'+name,import.meta.url))
const frames=read('scenes.u8'),masks=read('masks.u8'),manifest=JSON.parse(read('manifest.json'))
const rows=read('rows.jsonl').toString().trim().split('\n').map(x=>JSON.parse(x))
const train=rows.filter(x=>x.split==='train')
const digest=b=>createHash('sha256').update(b).digest('hex')
const scene=(b,r)=>b.subarray(r.id*6144,(r.id+1)*6144)
assert.equal(digest(frames),manifest.hashes['scenes.u8'])
assert.equal(digest(masks),manifest.hashes['masks.u8'])
const query=(criteria,variant)=>{
 let choices=train.filter(r=>Object.keys(criteria).every(k=>criteria[k]===r[k]))
 assert(choices.length,JSON.stringify(criteria))
 return choices[variant%choices.length]
}
const save=(name,entries,cols,scale=3)=>{
 const grid=board(cols,entries.length/cols,scale)
 const file=new URL('./out/'+name,import.meta.url)
 const silhou=new Set(),union=new Set()
 for(const [n,r] of entries.entries()){
  const img=scene(frames,r),mask=scene(masks,r)
  assert.equal(r.split,'train')
  grid.add(n,img)
  // Normalize horizontal orientation and remove translation before counting shapes.
  const [u,v]=r.anchors.hip,dir=r.facing==='left'?1:-1
  for(const mode of [1,2]){
    const stamp=Buffer.alloc(192*128)
    for(let i=0;i<mask.length;i++)if(mask[i]===1||mode===2&&mask[i]===2){
      stamp[(64+(i/96|0)-v)*192+96+dir*(i%96-u)]=mask[i]
    }
    ;(mode===1?silhou:union).add(digest(stamp))
  }
 }
 assert.equal(new Set(entries.map(r=>r.id)).size,entries.length)
 const meta={columns:cols,rows:entries.length/cols,source:manifest.hashes['scenes.u8'],split:'train',
   distinctActorMasks:silhou.size,distinctActorPropMasks:union.size,
   entries:entries.map(({id,seed,prompt,caption,props,family,light,setting})=>({id,seed,prompt,caption,props,family,light,setting}))}
 grid.save(new URL(file.href+'.png'))
 fs.writeFileSync(new URL(file.href+'.json'),JSON.stringify(meta,null,2)+'\n')
 console.log(name,entries.length+' distinct seeds, '+silhou.size+' distinct normalized actor masks')
}
const ten=Array.from({length:10},(_,i)=>i)
save('robot-ten',ten.map(i=>query({prompt:'a lonely robot fishing beneath a cherry blossom tree at sunset',design:plan.actors.robot.train[i%4]},i)),5)
save('fox-ten',ten.map(i=>query({prompt:'a purple winged fox',design:plan.actors.fox.train[i%4],setting:plan.settings[(i+2)%4],light:plan.lights[(i+(i/4|0))%4]},i)),5)
const mix=[]
for(let a=0;a<4;a++)for(let i=0;i<4;i++){
 const actor=['robot','fox','toad'][(i+a)%3],action=plan.actions[a]
 const design=plan.actors[actor].train[i],light=plan.lights[(i+a*2)%4]
 let setting=plan.settings[(i+a)%4]
 if(plan.heldOut.some(([u,v,w])=>u===actor&&v===action&&w===setting))setting='cherry pond'
 mix.push(query({actor,design,action,setting,light},2+i))
}
save('training',mix,4)
const layers=board(4,4,3),legend=[[39,34,66],[247,159,96],[109,222,203],[150,103,182]]
mix.forEach((r,i)=>layers.add(i,scene(masks,r),legend))
layers.save(new URL('./out/segmentation.png',import.meta.url))
