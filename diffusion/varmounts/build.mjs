import fs from 'node:fs'
import {createHash} from 'node:crypto'
import {fileURLToPath} from 'node:url'
import {art} from './ink.mjs'
import {horse} from './horse.mjs'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
import {heavy} from './heavy.mjs'
import {wild} from './wild.mjs'
import {scale} from './scales.mjs'
import {sea} from './sea.mjs'
const families=[[['whale','dolphin'],sea],[['sauropod','t-rex','dragon'],scale],[['tiger','dog','lion'],wild],[['camel','elephant','rhinoceros'],heavy],[['horse','unicorn','pegasus'],horse]]
const plan=JSON.parse(fs.readFileSync('plan.json','utf8'))
const rows=[],images=[]
const sha=b=>createHash('sha256').update(b).digest('hex')
const subset=process.argv.includes('--pilot')
for(const [name,[legacyId,...names]] of Object.entries(plan.animals)){
 const fn=families.find(v=>v[0].includes(name))?.[1]
 if(!fn){if(subset)continue;throw Error('Missing species '+name)}
 for(const [layout,design] of names.entries()){
   const g=art();fn(g,layout,name);g.outline()
   const {pix,marks}=g,anchors={...marks,...plan.anchors}
   const xs=[],ys=[]
   for(let i=0;i<pix.length;i++)if(pix[i]<16){xs.push(i%192);ys.push(Math.floor(i/192))}
   const box=[Math.min(...xs),Math.min(...ys),Math.max(...xs)+1,Math.max(...ys)+1]
   const violations=Object.entries(plan.anchors).filter(([k,[x,y]])=>pix[y*192+x]===16).map(a=>a[0])
   if(box[0]<24||box[1]<32||box[2]>168||box[3]>128||violations.length){
      if(!subset)throw Error(name+' '+design+' '+box+' '+violations.join())
      console.log(name,layout,box,violations)
   }
   const row={id:rows.length,name,legacyId,design,layout,split:plan.train.includes(layout)?'train':'test',source:'varmounts/'+name+'/'+layout,
     facing:'left',box,area:xs.length,...g.detail,...plan.anchors,eye:marks.eye,face:marks.face,anchors,sha256:sha(pix)}
   rows.push(row);images.push(pix)
 }
}
const check=process.argv.includes('--check')
const base=subset?'pilot':'out'
if(!check)fs.mkdirSync(base,{recursive:true})
function emit(k,b){
  if(check){
    if(!fs.readFileSync(k).equals(Buffer.from(b)))throw Error('Reproduction mismatch '+k)
  }else fs.writeFileSync(k,b)
}
const data=Buffer.concat(images),meta=rows.map(r=>JSON.stringify(r)+'\n').join('')
emit(base+'/scenes.u8',data)
emit(base+'/rows.jsonl',meta)
emit(base+'/manifest.json',JSON.stringify({name:'Varmounts',shape:[rows.length,128,192],palette:plan.palette,transparent:16,hashes:{'rows.jsonl':sha(meta),'scenes.u8':sha(data),'plan.json':sha(fs.readFileSync('plan.json'))}},null,2)+'\n')
console.log(base,rows.length,sha(data))
