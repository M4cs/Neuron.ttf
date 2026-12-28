// Exact integer-scale review sheets from saved native label arrays.
import fs from 'node:fs'
import {crc32,deflateSync} from 'node:zlib'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const manifest=JSON.parse(fs.readFileSync('out2x/manifest.json'))
const rows=fs.readFileSync('out2x/rows.jsonl','utf8').trim().split('\n').map(line=>JSON.parse(line))
const all=fs.openSync('out2x/scenes.u8','r')
const int=x=>{const b=Buffer.alloc(4);b.writeUInt32BE(x);return b}
function chunk(type,data){
 const buf=Buffer.concat([Buffer.from(type),data])
 return Buffer.concat([int(data.length),buf,int(crc32(buf))])
}
const selections={}
fs.mkdirSync('pilot',{recursive:true})
function sheet(name,n,items,z=2){
 const w=z*192,h=z*128,gap=4,W=n*(w+gap)+gap,H=Math.ceil(items.length/n)*(h+gap)+gap
 const bytes=Buffer.alloc((W+1)*H),data=Buffer.alloc(24576)
 selections[name]=items.map((r,i)=>{
  assert(r)
  assert.equal(fs.readSync(all,data,0,data.length,data.length*r.id),data.length)
  assert.equal(createHash('sha256').update(data).digest('hex'),r.sha256)
  const x=gap+(i%n)*(w+gap),y=gap+Math.floor(i/n)*(h+gap)
  for(let a=0;a<h;a++)for(let b=0;b<w;b++)bytes[(y+a)*(W+1)+1+x+b]=data[Math.floor(a/z)*192+Math.floor(b/z)]
  return {id:r.id,split:r.split,caption:r.caption,source:r.source,sha256:r.sha256}
 })
 const png=Buffer.concat([Buffer.from('89504e470d0a1a0a','hex'),chunk('IHDR',Buffer.concat([int(W),int(H),Buffer.from([8,3,0,0,0])])),
    chunk('PLTE',Buffer.from(manifest.palette.flat())),chunk('IDAT',deflateSync(bytes,{level:9})),chunk('IEND',Buffer.alloc(0))])
 fs.writeFileSync('pilot/'+name+'.png',png)
}
const focus=['pelican','tiger','dog','owl','cow','elephant','deer','horse','eagle','toucan','parrot','duck','rhinoceros','giraffe','puffin','ewe']
const held=rows.filter(r=>r.split==='test_transfer')
const train=rows.filter(r=>r.split==='train')
const choose=(a,noun,action=null)=>a.find(r=>r.noun===noun&&r.layout===0&&r.gesture===0&&(!action||r.action===action))
const compare=focus.map(n=>choose(held,n))
sheet('transfer',4,compare)
sheet('train',4,focus.map((n,i)=>{
 let k=1
 while(compare[(i+k)%focus.length].action===compare[i].action)k++
 return choose(train,n,compare[(i+k)%focus.length].action)
}))
sheet('pelican',3,held.filter(r=>r.noun==='pelican'&&r.setting==='rainbow valley'))
sheet('all-held',4,[...new Set(held.map(r=>r.noun))].flatMap(n=>held.filter(r=>r.noun===n&&r.layout===0&&r.gesture===0)),1)
sheet('edge',5,rows.filter(r=>r.bandPixels?.includes(0)),1)
fs.closeSync(all)
fs.writeFileSync('pilot/index.json',JSON.stringify(selections,null,2)+'\n')
