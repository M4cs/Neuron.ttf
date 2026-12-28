import fs from 'node:fs'
import assert from 'node:assert/strict'
import {plan,examples,file,freeze,sha,text} from './split.mjs'
import {studio,sky,arch} from './ink.mjs'
import {distant,mountains,water} from './valleys.mjs'
import {banks,road} from './banks.mjs'
const dest=process.argv.includes('--preview')?'rough':'out2x'
fs.mkdirSync(file(dest),{recursive:true})
function seal(n,blob){
 const path=file(dest+'/'+n)
 if(dest==='out2x'&&fs.existsSync(path))assert(fs.readFileSync(path).equals(Buffer.from(blob)),'Changed '+n)
 else fs.writeFileSync(path,blob)
}
const rows=[],out={},unique=new Set(),sums={}
const keys=['scenes','overlay','raw','depth','bands']
for(const k of keys)out[k]=[]
for(const r of examples()){
 const s=studio(r)
 sky(s)
 const arc=arch(s)
 distant(s);mountains(s);water(s);banks(s);road(s)
 const scene=Buffer.from(s.pixels),overlay=Buffer.from(arc.raw),bands=Buffer.from(arc.band)
 for(let i=0;i<scene.length;i++){
  if(s.depth[i]>0){overlay[i]=16;bands[i]=0}
  if(r.rainbow&&overlay[i]!==16)scene[i]=overlay[i]
  if(scene[i]>15)throw Error('Palette violation')
 }
 const visible=plan.bands.map((k,i)=>bands.reduce((n,x)=>n+(x===i+1),0))
 assert(Math.min(...visible)>0)
 const support=scene[104*192+96]
 for(let y=102;y<107;y++)for(let x=64;x<129;x++)assert(scene[y*192+x]===support&&s.depth[y*192+x]===7)
 rows.push({...r,horizon:s.horizon/2,features:{surface:'path',safe:[64,102,129,107],contactY:104,floorOnly:true,horizon:s.horizon,sun:s.sun,arch:arc.geometry,visible},sha256:sha(scene)})
 unique.add(sha(scene))
 out.scenes.push(scene);out.raw.push(arc.raw);out.overlay.push(overlay);out.depth.push(s.depth);out.bands.push(bands)
}
assert.equal(unique.size,128)
for(const k of keys){
 const blob=Buffer.concat(out[k]);seal(k+'.u8',blob);sums[k+'.u8']=sha(blob)
}
const meta=rows.map(r=>JSON.stringify(r)).join('\n')+'\n'
sums['rows.jsonl']=sha(meta);seal('rows.jsonl',meta)
const source=Object.fromEntries(['plan.json','split.mjs','freeze.json','ink.mjs','valleys.mjs','banks.mjs','build.mjs'].map(k=>[k,sha(text(k))]))
seal('manifest.json',JSON.stringify({name:plan.name,shape:[128,128,192],palette:plan.palette,split:freeze.split,source,selection:freeze.selection,hashes:sums},null,2)+'\n')
console.log('Built or replayed',unique.size,'rows, minimum visible band',Math.min(...rows.flatMap(r=>r.features.visible)),sums['scenes.u8'])
