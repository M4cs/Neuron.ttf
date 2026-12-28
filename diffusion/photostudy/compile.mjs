import fs from 'node:fs'
import assert from 'node:assert/strict'
import sharp from 'sharp'
import {PNG} from 'pngjs'
import {W,H,N,palette,save,rgb,metadata,quantize} from './quantize.mjs'
import {render} from './pose.mjs'
import {views} from './geometry.mjs'
import {digest,write,json} from './sources.mjs'

const teacher=json('out/annotations/teacher.json')
const sources=json('out/rights.json').photos
const names=['simple','edge','semantic','transfer']
const rows={},sets={},masks={}
for(const name of names){rows[name]=[];sets[name]=[];masks[name]=[]}
function add(name,obj,pixels,mask){
 rows[name].push({...obj,index:rows[name].length});sets[name].push(pixels);masks[name].push(mask)
}
function sourceLabels(s,measurement,view,bounds){
 const t=fs.readFileSync(measurement.mask)
 assert.equal(measurement.maskDigest,digest(t))
 assert.deepEqual(measurement.bounds,bounds)
 const stencil=render(view,bounds,Buffer.alloc(N)).owners
 const labels=Buffer.from(stencil.map(v=>v===2?2:0))
 const observed=s.wheels.map(w=>{
   const image=fs.readFileSync('out/annotations/'+w.filename);assert.equal(digest(image),w.sha256)
   const {data,width,height}=PNG.sync.read(image)
   let count=0,inter=0,union=0
   const [left,right,top,bottom]=w.box
   const mid=[(left+right)*measurement.width/2,(top+bottom)*measurement.height/2]
   const d=([x,y])=>Math.hypot(x-mid[0],y-mid[1])
   const [x,y,rx,ry]=view.wheels.slice().sort((a,b)=>d(a)-d(b))[0]
   const accepted=d([x,y])<.6*Math.min(rx,ry)
   for(let j=0;j<H;j++)for(let i=0;i<W;i++){
      const u=bounds.left+(i+.5)*bounds.width/W,v=bounds.top+(j+.5)*bounds.height/H
      const k=Math.floor(u/measurement.width*width)+width*Math.floor(v/measurement.height*height)
      const drawn=((u-x)/rx)**2+((v-y)/ry)**2<=1
      const actual=data[k*4]>127
      if(actual){if(accepted)labels[W*j+i]=2;count++}
      if(drawn&&actual)inter++
      if(drawn||actual)union++
   }
   return {id:w.filename,cells:count,ellipseIoU:inter/union,offsetSourcePx:d([x,y]),accepted,
           reason:accepted?'center agrees with selected wheel':'center outside threshold, background bicycle'}
 })
 for(let i=0;i<N;i++)if(t[i]>=128)labels[i]=1
 return {labels,observed}
}
function scene(edge,mask,stencil){
 // Remove the approximate subject before drawing a new foreground.
 // A four-connected fill extends the closest surviving environment color.
 const keep=Buffer.alloc(N),queue=new Int32Array(N),back=Buffer.from(edge)
 let start=0,stop=0
 for(let i=0;i<N;i++){
  const x=i%W,y=i/W|0
  let ok=true
  for(let v=Math.max(0,y-1);v<=Math.min(H-1,y+1)&&ok;v++)for(let u=Math.max(0,x-1);u<=Math.min(W-1,x+1);u++){
    if(mask[v*W+u]===1||stencil[v*W+u]){ok=false;break}
  }
  if(ok){queue[stop++]=i;keep[i]=1}
 }
 while(start<stop){
   const i=queue[start++],x=i%W
   for(let j of [x>0?i-1:-1,x<W-1?i+1:-1,i-W,i+W])if(j>=0&&j<N&&!keep[j]){
     keep[j]=1;back[j]=back[i];queue[stop++]=j
   }
 }
 assert(stop===N)
 const result=Buffer.from(back)
 for(let j=0;j<H;j+=2)for(let i=0;i<W;i+=3){
  const histogram=new Uint8Array(16)
  for(let y=Math.max(0,j-1);y<Math.min(H,j+3);y++)for(let x=Math.max(0,i-1);x<Math.min(W,i+4);x++)histogram[back[y*W+x]]++
  const best=histogram.indexOf(Math.max(...histogram))
  for(let y=j;y<j+2;y++)for(let x=i;x<i+3;x++)result[y*W+x]=best
 }
 return result
}
const geometry=[]
for(const [index,s] of sources.entries()){
 const person=teacher.records[index],rig=views[s.slug]
 assert.equal(s.slug,person.slug)
 const {simple,edge,bounds}=await quantize(s)
 const {labels,observed}=sourceLabels(s,person,rig,bounds)
 const drawn=render(rig,bounds,Buffer.alloc(N))
 const backdrop=scene(edge,labels,drawn.owners)
 const info=(mode,actor)=>metadata(s,index,bounds,mode,actor)
 add('simple',info('simple'),simple,labels)
 add('edge',info('edge'),edge,labels)
 for(let actor of ['rider','fox','frog','robot']){
   const mode=actor==='rider'?'semantic':'transfer'
   const {pixels,owners}=render(rig,bounds,backdrop,actor)
   add(mode,info(mode,actor),pixels,owners)
 }
 geometry.push({id:s.slug,source:s.openID,bounds,width:person.width,height:person.height,rig,wheelComparisons:observed})
}
write('out/annotations/geometry.json',{frame:'Public rendition coordinates in pixels. Origin at upper left. Manually estimated pose, projection and lighting, no 3D ground truth.',arms:['shoulder','elbow','wrist','grip'],legs:['hip','knee','ankle','pedal'],views:geometry})
const variants=names.map(name=>save(name,rows[name],sets[name],masks[name]))
write('out/palette.json',palette)
write('out/manifest.json',{dateUTC:'2026-12-28',description:'Four observed photos plus three remapped actors per photo. Evaluation only.',format:'Row-major unsigned 8-bit palette indexes. Each directory has rows.jsonl, scenes.u8 and aligned masks.u8.',palette,
  mask:{0:'other',1:'selected rider',2:'bicycle and gear'},maskProvenance:{simple:'Pose teacher mask plus approximate bike stencil and three matched Google wheel masks',edge:'same source annotations as simple',semantic:'authored draw order',transfer:'authored draw order'},
  licenses:'rights.json',geometry:'annotations/geometry.json',teacher:'annotations/teacher.json',variants})
for(const name of names)console.log(name,rows[name].length,digest(Buffer.concat(sets[name])))
const previews=[]
for(let j=0;j<4;j++)for(let i=0;i<4;i++){
 const row=i===0?sets.semantic[j]:sets.transfer[j*3+i-1]
 const input=await sharp(rgb(row),{raw:{width:W,height:H,channels:3}}).resize(384,256,{kernel:'nearest'}).png().toBuffer()
 previews.push({input,left:i*388,top:j*260})
}
await sharp({create:{width:1548,height:1036,channels:3,background:'#fff'}}).composite(previews).png().toFile('out/rigs.png')
