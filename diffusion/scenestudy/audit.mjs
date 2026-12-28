// Pose diversity, held interaction geometry and one-factor relighting.
import fs from 'node:fs'
import {fileURLToPath} from 'node:url'
import assert from 'node:assert/strict'
import {draw} from './render.mjs'
import {plan,freeze,roles,examples,palette,id} from './split.mjs'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const source=fs.readFileSync('out/rows.jsonl','utf8').trim().split('\n').map(JSON.parse)
const descriptors=Array.from(examples())
const train=source.filter(r=>r.split==='train')
const triple=r=>r.actor+'/'+r.action+'/'+r.object
const known=new Set(train.map(triple)),design=new Set(train.map(r=>r.source))
const counts={}
for(const r of source){
 assert.equal(r.split==='test_action'||r.split==='test_both',!known.has(triple(r)))
 assert.equal(r.split==='test_design'||r.split==='test_both',!design.has(r.source))
 const label=triple(r);const record=counts[label]??={train:0,calibration:0,test_action:0,test_design:0,test_both:0}
 record[r.split]++
}
const result={selection:freeze.selection,counts,geometry:{},illumination:{}}
const norm=(r,k)=>{
 const [x,y]=r.anchors[k],[u,v]=r.anchors.hip
 return [(x-u)*(r.facing==='left'?1:-1),y-v]
}
const dist=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1])
const mean=a=>a.reduce((q,r)=>q+r,0)/a.length
function measure(rows){
 const groups=new Map()
 for(const r of rows){
  const k=[r.design,r.setting,r.light].join('/')
  if(!groups.has(k))groups.set(k,[])
  groups.get(k).push(r)
 }
 const states=[],hands=[],motion=[],arms=[]
 for(const g of groups.values()){
  assert.equal(g.length,9)
  const pose=r=>['farGrip','nearGrip','nearFoot','farFoot','farElbow','nearElbow','eye','neck'].map(k=>norm(r,k))
  const config=g.map(pose)
  states.push(new Set(config.map(k=>JSON.stringify(k))).size)
  hands.push(new Set(config.map(k=>JSON.stringify(k.slice(0,2)))).size)
  for(let i=0;i<g.length;i++)for(let j=0;j<i;j++){
    const dif=config[i].map((p,k)=>dist(p,config[j][k]))
    motion.push(mean(dif));arms.push(mean(dif.slice(0,2)))
  }
 }
 const summarize=x=>({n:x.length,min:Math.min(...x),max:Math.max(...x),mean:mean(x)})
 return {groups:groups.size,states:summarize(states),wristStates:summarize(hands),bodyMovement:summarize(motion),
   wristMovement:summarize(arms),angles:new Set(rows.map(r=>r.view)).size,orientations:new Set(rows.map(r=>r.facing)).size}
}
for(const action of plan.actions){
 const rows=source.filter(r=>r.action===action)
 result.geometry[action]=measure(rows)
 const hold=rows.filter(r=>r.split==='test_action')
 result.geometry[action].held=measure(hold)
}
const ids=descriptors.filter(r=>r.light==='sunset'&&r.variant%4===0).map(r=>r.id)
result.intervention={seeds:ids.length,selection:'sunset and variant modulo 4 equals 0'}
for(const s of [1,2]){
 const output={}
 for(const rowid of ids) {
   const row=descriptors[rowid], base=draw(row,s)
   for(const next of ['daylight','moonlight']){
    const alt=draw({...row,light:next},s)
    assert.deepEqual(base.details.anchors,alt.details.anchors)
    assert.equal(base.details.sun[0],alt.details.sun[0]);assert.equal(base.details.sun[2],alt.details.sun[2])
    const changes=output[next]??={frames:0,identicalSites:0,actorChangedScenes:0,groups:{}}
    changes.frames++
    const rec=changes.groups,pools=['world','actor','gear','foreground']
    let changed=0
    for(let i=0;i<base.img.length;i++){
      if(base.parts[i]!==alt.parts[i])continue
      changes.identicalSites++
      const g=pools[base.mask[i]]
      const q=rec[g]??={n:0,changed:0,absoluteDelta:0}
      q.n++
      const a=base.img[i],b=alt.img[i]
      if(a===b)continue
      q.changed++;if(g==='actor')changed++
      for(let channel=0;channel<3;channel++)q.absoluteDelta+=Math.abs(palette[a][channel]-palette[b][channel])
    }
    changes.actorChangedScenes+=+(changed>0)
   }
 }
 for(const q of Object.values(output))for(const v of Object.values(q.groups)){
   v.rate=v.changed/v.n;v.mae=v.absoluteDelta/(3*v.n)
 }
 result.illumination[s]=output
}
const small=JSON.parse(fs.readFileSync('out/manifest.json')),large=JSON.parse(fs.readFileSync('out2x/manifest.json'))
for(const meta of [small,large]){
 assert.deepEqual(meta.defects,{})
 assert.deepEqual(meta.endpointOcclusions,{})
 assert.deepEqual(meta.roles,[...roles])
 for(const k of Object.keys(meta.metrics)){
   if(k.includes('occluded')||k.includes('visible'))assert.equal(meta.metrics[k].min,meta.scale**2)
 }
}
result.contact={1:small.metrics,2:large.metrics}
const data=JSON.stringify(result,null,2)+'\n'
if(process.argv.includes('--check'))assert.equal(fs.readFileSync('audit.json','utf8').replace(/\r\n/g,'\n'),data)
else fs.writeFileSync('audit.json',data)
for(const [k,v] of Object.entries(result.geometry))console.log(k,'distinct',v.states.mean,'wrists',v.wristStates.mean,'motion',v.wristMovement.mean)
for(const s of [1,2])for(const [key,r] of Object.entries(result.illumination[s]))console.log(s,key,'changed',r.actorChangedScenes,r.frames,r.groups.actor.rate,r.groups.gear.rate)
