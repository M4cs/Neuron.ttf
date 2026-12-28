import fs from 'node:fs'
import {fileURLToPath} from 'node:url'
import {join} from 'node:path'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {deflateSync} from 'node:zlib'
import './freeze.mjs'
import {examples,worlds} from './scene.mjs'
import {palette,parts,depth} from './ink.mjs'
import {draw} from './art.mjs'

const root=fileURLToPath(new URL('.',import.meta.url))
const plan=JSON.parse(fs.readFileSync(join(root,'plan.json')))
const files=['scene.mjs','ink.mjs','air.mjs','art.mjs','space.mjs','tokyo.mjs','village.mjs','reef.mjs','citadel.mjs','lake.mjs','harbor.mjs','build.mjs','freeze.mjs','plan.json']
const hash=data=>createHash('sha256').update(data).digest('hex')
const source=Object.fromEntries(files.map(k=>[k,hash(fs.readFileSync(join(root,k),'utf8').replaceAll('\r\n','\n'))]))
function generate(scale){
 const dir=join(root,scale===2?'out2x':'out')
 fs.mkdirSync(dir,{recursive:true})
 const report=join(dir,'manifest.json')
 if(fs.existsSync(report)){
   const m=JSON.parse(fs.readFileSync(report))
   assert.deepEqual(m.source,source)
   for(const [k,h] of Object.entries(m.hashes))assert.equal(hash(fs.readFileSync(join(dir,k))),h)
   console.log('Already sealed',dir)
   return
 }
 const files=['scenes.u8','rows.jsonl','layers.z']
 const out=files.map(f=>fs.openSync(join(dir,f),'w'))
 let count=0,offset=0,paired=0,last
 const distinct=new Set(),bySplit={},range=worlds.map(()=>[1e6,0])
 try{
  for(const row of examples()){
    assert.equal(row.id,count++)
    const def=plan.groups[row.world].layouts[row.layout]
    assert.equal(def.source,row.source)
    assert.equal(def.split,row.split)
    bySplit[row.split]=(bySplit[row.split]??0)+1
    const g=draw(row,scale)
    const n=g.W*g.H
    const raw=Buffer.alloc(n*2)
    let delta=0,overlayPixels=0
    for(let k=0;k<n;k++){
      if(g.img[k]>=16||g.masks[k]>=depth.length||g.parts[k]>=parts.length)throw Error('Invalid source raster')
      const opt=g.overlay[k]
      if(opt)overlayPixels++
      if(row.prop){
        if(last.img[k]!==g.img[k])delta++
        if(!opt&&(last.img[k]!==g.img[k]||last.parts[k]!==g.parts[k]||last.masks[k]!==g.masks[k]))throw Error('Control drift at '+row.id+' pos '+k)
      }
      raw.writeUInt16LE(g.parts[k]+(g.masks[k]<<6)+(opt<<9),k*2)
    }
    if(!row.prop){last=g;assert.equal(overlayPixels,0)}
    else{
      assert(delta>0,'Prop missing in frame '+row.id)
      range[row.world][0]=Math.min(range[row.world][0],delta);range[row.world][1]=Math.max(range[row.world][1],delta)
      paired++
    }
    const h=hash(g.img)
    assert(!distinct.has(h),'Duplicate frame '+row.id)
    distinct.add(h)
    const packed=deflateSync(raw,{level:3})
    const anchors=Object.fromEntries(Object.entries(g.anchors).map(([k,v])=>[k,v.map(x=>x/2)]))
    const meta={...row,anchors,cx:anchors.center[0],floor:anchors.center[1],horizon:g.features.horizon===null?null:g.features.horizon/2,
       features:g.features,sha256:h,layerOffset:offset,layerBytes:packed.length,overlayPixels,changed:delta}
    fs.writeSync(out[0],g.img);fs.writeSync(out[1],JSON.stringify(meta)+'\n');fs.writeSync(out[2],packed)
    offset+=packed.length
    if(count%576===0)console.log('Rendered',scale,count,row.setting,'prop pixels changed',range[row.world])
  }
 }finally{for(const h of out)fs.closeSync(h)}
 assert.equal(count,4032)
 assert.deepEqual(bySplit,{train:2688,calibration:672,test_design:672})
 const hashes=Object.fromEntries(files.map(k=>[k,hash(fs.readFileSync(join(dir,k)))]))
 fs.writeFileSync(report,JSON.stringify({selection:plan.selection,shape:[count,64*scale,96*scale],dtype:'uint8',palette,parts,depth,
    annotation:'One zlib stream per frame in layers.z. LE uint16. Bits 0..5 part, 6..8 depth, 9 optional visible overlay. Anchors are 96x64 units. Features use 192x128 stage coordinates.',
    unique:distinct.size,paired,split:bySplit,range,hashes,source},null,2)+'\n')
 console.log('Verified',scale,'x',hashes['scenes.u8'])
}
for(const s of [2,1])generate(s)

