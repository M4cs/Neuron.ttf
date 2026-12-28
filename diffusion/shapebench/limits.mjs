// HarfBuzz execution probes. All TTFs are built under probes/.
import fs from 'node:fs'
import {Typeface} from '../../glyph/ttf.mjs'
import {range,Bytes,invariant} from '../../glyph/binary.mjs'
import {Layout} from '../engine/layout.mjs'
const dir='probes'
fs.mkdirSync(dir,{recursive:true})
const manifest=[]
function build(mode,n,configure) {
 const f=new Typeface('Byte Probe '+mode+' '+n,4,4)
 f.glyphs[f.mask].rects=[]
 const a=f.allocate(),b=f.allocate([[0,0,1,1]]),q=f.allocate([[0,0,1,1]])
 f.chars.set(97,a)
 f.chars.set(98,b)
 f.chars.set(124,f.end)
 f.palette.set('#e7260e',1)
 f.images.push([b,[[q,1]]])
 const l=new Layout()
 configure(f,l,a,b)
 const gsub=l.build()
 const bytes=f.write(gsub)
 const name=mode+n+'.ttf'
 fs.writeFileSync(dir+'/'+name,bytes)
 manifest.push({mode,n,name,a,b,bytes:bytes.length,gsub:gsub.length,lookups:l.items.length,passes:l.main.length})
}
for(const n of [2,16,24,32,40,48,56,60,61,62,63,64,65,66,68,72,80,96,128,192,256,257,258,260,264,272,280,288,296,300,320,336,352,368,384,400,448,512,1024,4096,8192,16384,24576,32700]){
 build('fan',n,(f,l,a,b)=>l.run(l.multiple(new Map([[a,Array(n).fill(b)]]))))
}
for(const n of [1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,20,24,28,32,48,62,63,64,65,66,67,68,70,72,80,96,128,256,512,1024]){
 build('depth',n,(f,l,a,b)=>{
  let prev=l.single(new Map([[a,b]]))
  for(let j=0;j<n;j++)prev=l.chain([a],[[0,prev]])
  l.run(prev)
 })
}
for(const n of [1,2,4,8,16,32,64,128,256,512,1024,2048,3072,4096,5000,5300,5500,6000,6400,6500,6552,6553,6554,6555]){
 try{
 build('pass',n,(f,l,a,b)=>{
  const s=l.single(new Map([[a,b]])),t=l.single(new Map([[b,a]]))
  // Bypass only the writer's own default 5300-lookup safeguard.
  for(let j=2;j<n;j++)l.items.push(l.items[j&1])
  if(n===1)l.items.pop()
  // Force final b for both parities. Count every lookup independently.
  if(n%2===0)l.items[n-1]=l.items[0]
  l.main=range(n)
 })
 }catch(e){console.log('Header limit',n,e.message)}
}
fs.writeFileSync(dir+'/manifest.json',JSON.stringify(manifest,null,2)+'\n')
console.log('Wrote',manifest.length,'TTF probes')
