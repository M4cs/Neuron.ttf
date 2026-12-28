// Offline supervised data only. Re-run training skies before the foreground
// is drawn. Check every originally visible color, both choices of camera.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {fileURLToPath} from 'node:url'
import {examples,digest,plan} from '../caststudy/split.mjs'
import {motion} from '../caststudy/motion.mjs'
import {platform} from '../caststudy/instruments.mjs'
import {setting} from '../designstudy/shores.mjs'
import {plane} from '../detailstudy/draw.mjs'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const out='detail/sky',src='../caststudy/out2x/'
fs.mkdirSync(out,{recursive:true})
const block=192*128
const input=['scenes.u8','masks.u8'].map(name=>fs.openSync(src+name,'r'))
const [img,mask]=input.map(()=>Buffer.alloc(block))
const read=(id,f,x)=>assert.equal(fs.readSync(f,x,0,block,id*block),block)
for (const split of ['train','calibration']) {
 const file=out+'/'+split
 const ids=[],layers=createHash('sha256'),meta=createHash('sha256')
 const data=fs.openSync(file+'.u8','w'),labels=fs.openSync(file+'.jsonl','w')
 let visible=0
 for (const row of examples()) {
   if (row.split!==split)continue
   const b=motion(row),surface=plane()
   const geo=setting(surface,b,(b.car||b.keys)?{...b,pose:'airborne'}:b)
   if(b.car||b.keys)platform(surface,b)
   const {id,setting:place,light,action}=row
   read(id,input[0],img);read(id,input[1],mask)
   const right=b.facing==='right'
   const raw=Buffer.from(surface.pixels)
   assert.equal(raw.length,block)
   for(let i=0;i<block;i++)if(mask[i]===0||mask[i]===3){
      const k=right?i+191-2*(i%192):i
      if(raw[k]!==img[i])throw Error('Disagree on '+id+' at '+i)
      visible++
   }
   const [x,y,r]=geo.sun
   const tags=JSON.stringify({id,setting:place,light,action,sunX:right?95-x:x,sunY:y,radius:r,horizon:geo.horizon,floor:b.floor,cx:b.cx,cy:b.cy})+'\n'
   ids.push(id)
   layers.update(raw);meta.update(tags)
   fs.writeSync(data,raw);fs.writeSync(labels,tags)
 }
 fs.closeSync(data);fs.closeSync(labels)
 assert.equal(ids.length,plan.expected[split])
 const manifest={split,rows:ids.length,plan:digest,matched:visible,pixels:layers.digest('hex'),labels:meta.digest('hex')}
 fs.writeFileSync(file+'.json',JSON.stringify(manifest,null,2)+'\n')
 console.log(manifest)
}
for(const f of input)fs.closeSync(f)
