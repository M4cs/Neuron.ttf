// Novel counterfactuals, unavailable to all training routines.
import fs from 'node:fs'
import {fileURLToPath} from 'node:url'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {examples,plan,id,roles} from '../scenestudy/split.mjs'
import {compile,draw} from './vectors.mjs'
import {panel} from '../caststudy/sheet.mjs'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const cal=Array.from(examples()).filter(r=>r.split==='calibration')
assert.deepEqual(cal.map(r=>r.id),JSON.parse(fs.readFileSync('controls.json')).calibration)
const proof=panel(4,3,4,5),selected=plan.actions.map(k=>cal.find(r=>r.action===k&&r.light==='daylight').id)
const result={order:['remove','single','partial'],calibration:cal.map(r=>r.id),cases:selected,scales:{}}
for(const s of [1,2]){
 const fp=fs.openSync('challenge-'+s+'.u8','w'),hash=createHash('sha256')
 const diagnostic={action:{},shape:[cal.length,3,s*64,s*96]}
 for(const row of cal){
   const commands=compile(row)[0]
   const mark=k=>commands.findIndex(q=>q.name==='mark'&&q.args[0]===k)
   const palm=(q,i)=>q.tag===id.hand&&i>mark('farGrip')
   const absent=commands.filter((q,i)=>!palm(q,i))
   const offset=commands.map((q,i)=>palm(q,i)?{...q,x:q.x+7,y:q.y+6}:q)
   // Reverse only a boot rather than a whole leg. In fishing, redraw a
   // single deck trim, leaving the other timber and supports untouched.
   let partial
   if(row.action==='fishing'){
     const q=commands.filter(q=>q.tag===id.foreground&&q.name==='r'&&q.args[3]===95&&q.args[1]<70)
     assert.equal(q.length,3)
     partial=[...commands,...q.slice(1)]
   }else{
     const shoe=(q,i)=>q.tag===id.foot&&(row.action==='driving'?i>mark('farFoot'):i<=mark('farFoot'))
     partial=[...commands.filter((q,i)=>!shoe(q,i)),...commands.filter(shoe)]
   }
   const [clean,missing,moved,reversed]=[commands,absent,offset,partial].map(v=>draw(v,row,s))
   const before=clean.anchors.nearGrip,after=moved.anchors.nearGrip
   assert(Math.abs(before[0]-after[0])===7&&after[1]-before[1]===6)
   assert(!missing.anchors.nearGrip)
   const key=row.action==='driving'?'nearFoot':row.action==='riding'?'farFoot':'hip'
   const [x,y]=clean.anchors[key]
   const p=(y+(key==='hip'?2:0))*s*s*96+x*s
   const old=roles[clean.parts[p]],now=roles[reversed.parts[p]]
   assert(key==='hip'?(old===1&&now===3):(old===2&&now===1),[s,row.id,key,old,now])
   const q=diagnostic.action[row.action]??={n:0,changes:[0,0,0]};q.n++
   for(const [k,f] of [missing,moved,reversed].entries()){
     let diff=0
     for(let j=0;j<f.img.length;j++)if(f.img[j]!==clean.img[j])diff++
     assert(diff>0)
     q.changes[k]+=diff
     hash.update(f.img);fs.writeSync(fp,f.img)
   }
   if(s===2&&selected.includes(row.id)){
     const k=selected.indexOf(row.id)
     for(const [j,f] of [clean,missing,moved,reversed].entries())proof.add(4*k+j,f,s)
   }
 }
 fs.closeSync(fp)
 result.scales[s]={...diagnostic,sha256:hash.digest('hex')}
 console.log(s,JSON.stringify(diagnostic.action))
}
fs.mkdirSync('pilot',{recursive:true});proof.save('challenge')
fs.writeFileSync('challenge.json',JSON.stringify(result,null,2)+'\n')
