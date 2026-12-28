import fs from 'node:fs'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {palette} from '../designstudy/split.mjs'
export {palette}
const file=name=>new URL(name,import.meta.url)
export const sha=x=>createHash('sha256').update(x).digest('hex')
const source=fs.readFileSync(file('plan.json'),'utf8').replace(/\r\n/g,'\n')
export const plan=JSON.parse(source)
export const id=Object.fromEntries(plan.parts.map((k,i)=>[k,i]))
export const roles=Buffer.from(plan.parts.map((k,v)=>v<7?0:v===7?3:v<19?1:2))
const groups=[]
for(const [actor,p] of Object.entries(plan.actors))for(const design of [...p.train,...p.test])for(const action of plan.actions) {
  const held=plan.held[actor]===action,foreign=p.test.includes(design)
  const split=foreign?(held?'test_both':'test_design'):held?'test_action':'train'
  groups.push({actor,subject:actor,design,source:'overland/'+actor+'/'+design,action,verb:action,object:plan.objects[action],split})
}
function mix(n){
  n=Math.imul(n^(n>>>16),0x7feb352d);n=Math.imul(n^(n>>>15),0x846ca68b)
  return (n^(n>>>16))>>>0
}
const locations={mountains:'in the mountains', 'cherry grove':'under cherry blossoms', 'sea cliffs':'by the sea cliffs',city:'in the city'}
const lightnames={sunset:'at sunset',moonlight:'in the moonlight',daylight:'in daylight'}
const lightstyles={sunset:'ember',daylight:'coast',moonlight:'indigo'}
export function* examples(){
 let id=0
 for(const g of groups)for(const setting of plan.settings)for(const light of plan.lights)for(let variant=0;variant<plan.variants;variant++){
   const split=g.split==='train'&&variant===plan.calibration?'calibration':g.split
   const color=plan.actors[g.actor].colors[(variant+plan.settings.indexOf(setting)+plan.lights.indexOf(light))%4]
   const view=plan.views[(variant+plan.lights.indexOf(light))%3],seed=mix(plan.seed+id)
   const facing=(seed&1)===0?'left':'right'
   const act=g.action==='fishing'?'fishing with a rod':g.action+' a '+g.object
   const prompt='a '+color+' '+g.actor+' '+act
   const caption=prompt+' '+locations[setting]+' '+lightnames[light]
   yield {...g,id:id++,seed,split,setting,place:setting,light,lighting:light,palette:lightstyles[light],view,facing,color,variant,prompt,caption}
 }
}
const counts={},h=createHash('sha256')
for(const r of examples()){
  h.update(JSON.stringify(r)+'\n')
  counts[r.split]=(counts[r.split]||0)+1
}
assert.deepEqual(counts,plan.expected)
export const freeze={source:sha(source),selection:h.digest('hex'),counts,groups,parts:plan.parts,roles:Array.from(roles),palette}
if(process.argv.includes('--freeze-scene')&&!fs.existsSync(file('freeze.json')))
  fs.writeFileSync(file('freeze.json'),JSON.stringify(freeze,null,2)+'\n')
assert.deepEqual(freeze,JSON.parse(fs.readFileSync(file('freeze.json'))))
if(process.argv.includes('--freeze-scene'))console.log(counts,freeze.selection)
