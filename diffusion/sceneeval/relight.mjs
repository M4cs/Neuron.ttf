// Two novel illumination mismatches per approved calibration pose. The world
// and all outlines stay fixed, including headlights and fishing-line silhouettes.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {fileURLToPath} from 'node:url'
import {plane} from '../designstudy/ink.mjs'
import {plane as high} from '../detailstudy/draw.mjs'
import {examples,plan,roles} from '../scenestudy/split.mjs'
import {motion} from '../scenestudy/motion.mjs'
import {world} from '../scenestudy/world.mjs'
import {actor} from '../scenestudy/figure.mjs'
import {panel} from '../caststudy/sheet.mjs'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const cal=Array.from(examples()).filter(r=>r.split==='calibration')
assert.deepEqual(cal.map(r=>r.id),JSON.parse(fs.readFileSync('controls.json')).calibration)
const keys=plan.lights
const proof=panel(3,3,5,5)
const watch=plan.actions.map((k,i)=>cal.find(r=>r.action===k&&r.light===keys[i]&&r.setting==='mountains').id)
const summary={cases:watch,calibration:cal.map(r=>r.id),order:keys,scales:{}}
for(const s of [1,2]){
 const n=s*s*6144,ref=Buffer.alloc(n)
 const orig=fs.openSync('../scenestudy/'+(s===1?'out':'out2x')+'/scenes.u8','r')
 const fp=fs.openSync('relight-'+s+'.u8','w'),check=createHash('sha256')
 const shape=[cal.length,3,s*64,s*96]
 let effects=[0,0,0,0],area=[0,0,0,0]
 for(const row of cal) {
   assert.equal(fs.readSync(orig,ref,0,n,row.id*n),n)
   const b=motion(row)
   let original
   for(const light of keys){
     const {rim,glint}=motion({...row,light}),g=s===1?plane():high()
     world(g,b);actor(g,{...b,rim,glint})
     if(row.facing==='right')g.reflect()
     const img=s===1?g.img:g.pixels
     original??=g.seg
     assert(original.equals(g.seg))
     if(row.light===light)assert(ref.equals(img))
     else {
       assert(!ref.equals(img))
       for(let j=0;j<n;j++){
         const group=roles[g.seg[j]];area[group]++
         if(ref[j]!==img[j])effects[group]++
       }
     }
     check.update(img);fs.writeSync(fp,img)
     if(s===2&&watch.includes(row.id))proof.add(3*watch.indexOf(row.id)+keys.indexOf(light),{img},s)
   }
 }
 assert(effects[0]===0&&effects[3]===0&&effects[1]>0&&effects[2]>0)
 fs.closeSync(orig);fs.closeSync(fp)
 summary.scales[s]={shape,sha256:check.digest('hex'),effects,area}
 console.log(s,effects,area)
}
fs.mkdirSync('pilot',{recursive:true});proof.save('lighting')
fs.writeFileSync('relight.json',JSON.stringify(summary,null,2)+'\n')
