// Numeric QA sheets. The only source imagery read comes from verified TRAIN indices.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import crypto from 'node:crypto'
import sharp from 'sharp'
import {Resvg} from '@resvg/resvg-js'
sharp.concurrency(1)
const slug=s=>{assert(/^[a-zA-Z0-9][a-zA-Z0-9._-]*$/.test(s));return s}
const root='E:/Glyphs/Neuron-Research/'
const out=root+'origin/'+slug(process.argv[2]??'studio')+'/'
const raw=f=>fs.readFileSync(f),json=f=>JSON.parse(raw(f)),read=f=>json(out+f+'.json')
const lines=f=>raw(out+f+'.jsonl').toString('utf8').trimEnd().split('\n').map(s=>JSON.parse(s))
const hash=b=>crypto.createHash('sha256').update(b).digest('hex')
const spec=read('sheets'),cfg=read('inputs'),T=lines('train-sources'),B=lines('teacher-sources'),all=json(root+'flowers/rows.json')
const teacher=root+'camera/'+slug(cfg.teacher)+'/',copies=cfg.sourceQuery.copies
assert(cfg.fontSha===hash(raw(root+'camera/'+slug(cfg.model)+'/Latent.ttf')))
assert(cfg.license===hash(raw(out+'LICENSE.txt')))
const descriptors=new Map()
function frame(file,index,size){
 if(!descriptors.has(file)){
  const fd=fs.openSync(file,'r'),header=Buffer.alloc(12);fs.readSync(fd,header,0,12,0)
  assert(header[0]===147&&header.subarray(1,6).toString()==='NUMPY')
  let start=header[6]===1?10+header.readUInt16LE(8):12+header.readUInt32LE(8)
  descriptors.set(file,{fd,start})
 }
 assert(Number.isInteger(index)&&index>=0)
 const {fd,start}=descriptors.get(file),ans=Buffer.alloc(size)
 assert(fs.readSync(fd,ans,0,size,start+index*size)===size)
 return ans
}
const sample=(file,i)=>frame(out+file+'.npy',i,128*192*3)
function source(idx){
 const s=T[idx]
 assert(s.split==='train'&&all[s.index].split==='train'&&all[s.index].resized===s.resized)
 const b=frame(root+'flowers/pixels.npy',s.index,128*192*3)
 assert(hash(b)===s.resized)
 return b
}
function response(j){
 const e=B[j]
 const b=frame(teacher+'latent'+String(e.group).padStart(3,'0')+'.npy',e.classId*copies+e.draw,64*96*3)
 assert(hash(b)===e.sha)
 return b
}
function mean(r){
 const a=new Float64Array(64*96*3),out=Buffer.alloc(a.length)
 for(let j=0;j<copies;j++){
  const b=response((r.group*cfg.sourceQuery.classes.length+r.classId)*copies+j)
  for(let k=0;k<a.length;k++)a[k]+=b[k]
 }
 for(let k=0;k<a.length;k++)out[k]=Math.round(a[k]/copies)
 return out
}
function author(j){
 const r=T[j]
 const credit=r.credit.split('CC-BY')[1]?.split(' - http')[0].replace(/^[- ]*by /,'').trim()||r.owner
 return credit.length>28?credit.slice(0,26)+'…':credit
}
const color='#f3f6ef',mint='#84e6c3',soft='#c1d0cd',amber='#f8c586',line='#34454e'
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')
class Sheet{
 constructor(w,h){this.w=w;this.h=h;this.v=['<svg width="'+w+'" height="'+h+'" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"><rect width="100%" height="100%" fill="#101920"/>']}
 text(x,y,s,size=15,ink=color,bold=false){this.v.push('<text x="'+x+'" y="'+y+'" fill="'+ink+'" font-family="Arial" font-size="'+size+'" font-weight="'+(bold?700:400)+'">'+esc(s)+'</text>')}
 line(y){this.v.push('<line x1="24" x2="'+(this.w-24)+'" y1="'+y+'" y2="'+y+'" stroke="'+line+'"/>')}
 async image(b,x,y,w=222,mirror=false){
  const base=b.length===64*96*3?96:192
  let im=sharp(b,{raw:{width:base,height:base*2/3,channels:3}})
  if(mirror)im=im.flop()
  const uri=(await im.png().toBuffer()).toString('base64')
  this.v.push('<image x="'+x+'" y="'+y+'" width="'+w+'" height="'+(w*2/3)+'" xlink:href="data:image/png;base64,'+uri+'"/>')
 }
 save(name){
  this.v.push('</svg>')
  const svg=this.v.join(''),res=new Resvg(svg,{font:{loadSystemFonts:false,fontFiles:['C:/Windows/Fonts/arial.ttf','C:/Windows/Fonts/arialbd.ttf'],defaultFontFamily:'Arial'}}).render()
  fs.writeFileSync(out+name+'.png',res.asPng())
  console.log(name,this.w,this.h)
 }
}
const titles={'regular':'One fixed seed for each flower','nearest-photo':'Closest training photograph for each flower','nearest-teacher':'Closest teacher response for each flower','structure':'Strongest training-photo layout match for each flower'}
const labels=['Native font','Mean of '+copies+' responses','Nearest response','Nearest photograph','Closest layout']
const f=x=>x.toFixed(2)
for(const [name,records] of Object.entries(spec.sets)){
 const s=new Sheet(1230,1242)
 s.text(24,34,'NEURON.TTF    /    '+cfg.model.toUpperCase()+'    /    ORIGIN AUDIT',15,mint,true)
 s.text(24,73,titles[name],29,color,true)
 s.text(24,101,'Distances are RGB RMSE at 96 × 64. Layout uses 24 × 16 luminance correlation with horizontal reflection allowed.',16,soft)
 for(let i=0;i<5;i++)s.text(24+237*i,137,labels[i],17,i===0?mint:color,true)
 for(let j=0;j<records.length;j++){
  const r=records[j],y=164+202*j
  s.line(y-9)
  let b=sample(r.set==='factorial'?'grid':'natural',r.slot)
  assert(hash(b)===r.verified.rgbSHA)
  const rec=r.teacher,p=r.photo
  const ims=[b,mean(r),response(rec.slot),source(p.slot),source(p.nccSlot)]
  for(let i=0;i<5;i++)await s.image(ims[i],24+237*i,y,222,i===4&&p.mirror)
  s.text(24,y+168,r.label,16,color,true);s.text(24,y+186,r.verified.settings,14,mint)
  s.text(261,y+168,'Mode '+r.group+' mean',15,color,true);s.text(261,y+186,'RMSE  '+f(r.meanRMSE),14,soft)
  s.text(498,y+168,'Mode '+rec.group+'    ·    draw '+rec.draw,15,color,true);s.text(498,y+186,'RMSE  '+f(rec.rmse),14,soft)
  s.text(735,y+168,author(p.slot),14,color,true);s.text(735,y+186,'CC BY    ·    RMSE  '+f(p.rmse),14,amber)
  s.text(972,y+168,author(p.nccSlot),14,color,true);s.text(972,y+186,'CC BY    ·    r  '+p.ncc.toFixed(3)+(p.mirror?'    ·    mirrored':''),14,amber)
 }
 s.line(1170)
 s.text(24,1194,'Every displayed font output matches HarfBuzz shaping. Retrieval covers all '+T.length+' training photographs and '+B.length+' teacher responses.',15,soft)
 s.text(24,1218,'TF Flowers   /   CC BY 2.0   /   See SHEET-CREDITS.txt for photographer links. Source photos were fitted to 192 × 128.',14,soft)
 s.save(name)
}
const pilot=read('pilot'),m=read('factorial'),width=1275
const panel=new Sheet(width,1044)
const order=['base','mode','region','local','order','roll']
panel.text(24,32,'NEURON.TTF    /    '+cfg.model.toUpperCase()+'    /    CONTROLLED CHANGES',15,mint,true)
panel.text(24,70,'One change at a time',31,color,true)
panel.text(24,100,'Fixed reference per flower. Each column changes only the named characters. Each result matches the font.',16,soft)
const names=['Reference','Global mode','Six regions','Local tape','Reveal order','Patch draws']
for(let i=0;i<6;i++)panel.text(24+205*i,141,names[i],17,i?color:mint,true)
for(let j=0;j<pilot.classes.length;j++){
 const y=155+157*j
 for(let i=0;i<6;i++){
  const ix=pilot.records.findIndex(r=>r.cl===j&&r.tag===order[i])
  assert(ix>=0&&pilot.records[ix].nativeSteps.length)
  await panel.image(sample('pilot',ix),24+205*i,y,192)
 }
 panel.text(24,y+146,pilot.records.find(r=>r.cl===j).prompt,14,soft)
}
panel.line(947)
for(let i=0;i<6;i++)panel.text(24+205*i,972,i?'RMSE   '+f(pilot.summaries[order[i]].rmse1.mean):'Mean over five rows',14,i?soft:mint)
panel.text(24,998,'Across '+m.dimensions.slice(0,4).reduce((n,k)=>n*k,1)+' samples in the balanced grid, estimated variance shares at full resolution are '+['mode','regionsWithinMode','localWithinBoth'].map(k=>m.factors['1'].nested[k]).map(x=>x.toFixed(2)+'%').join(', ')+'.',15,color)
panel.text(24,1022,'Variance order follows mode → regions → local tape. Source training uses TF Flowers, CC BY 2.0. See LICENSE.txt.',14,soft)
panel.save('variation')
if(fs.existsSync(out+'paired.json')){
 const a=read('paired'),p=new Sheet(1290,1070),base=root+'origin/'+slug(a.baselineFolder)+'/'
 const models=a.editions
 assert(json(base+'inputs.json').license===cfg.license)
 const pretty=v=>v[0].toUpperCase()+v.slice(1)
 p.text(24,34,'NEURON.TTF    /    SEED COMPARISON    /    HARFBUZZ',15,mint,true)
 p.text(24,76,'Same text, two fonts',32,color,true)
 p.text(24,106,'Each pair uses the identical prompt and random tape. All 30 images match their native font.',16,soft)
 for(let k=0;k<a.seeds.length;k++){
  const x=24+419*k
  p.text(x,145,'SEED '+a.seeds[k],16,mint,true)
  p.text(x+90,145,pretty(models[0]),16,color,true)
  p.text(x+204,145,pretty(models[1]),16,color,true)
  for(let j=0;j<pilot.classes.length;j++){
   const prompt=pilot.records.find(v=>v.cl===j).prompt
   const cells=a.witness.filter(v=>v.prompt===prompt&&v.seed===a.seeds[k])
   assert(cells.length===2&&cells[0].textSHA===cells[1].textSHA)
   const y=162+157*j
   for(let i=0;i<2;i++){
    const q=cells.find(v=>v.model===models[i])
    const b=frame((i===0?base:out)+'natural.npy',q.slot,128*192*3)
    assert(hash(b)===q.rgb)
    await p.image(b,x+i*204,y,192)
    p.text(x+i*204,y+146,prompt+'   ·   mode '+q.group,14,i===0?soft:mint)
   }
  }
 }
 p.line(953)
 const values=models.map(model=>a.natural[model].meanCaptionMedians['16'])
 p.text(24,980,'Across seeds 0–31, the average of the five median nearest-seed distances was '+f(values[0].nearest)+' for '+pretty(models[0])+' and '+f(values[1].nearest)+' for '+pretty(models[1])+'.',16,color)
 p.text(24,1007,'Distance uses RGB error after averaging 16 × 16 blocks. Each seed is compared with the other 31 seeds under the same caption.',15,soft)
 p.text(24,1036,'The teacher and training settings changed between editions. TF Flowers, CC BY 2.0. See LICENSE.txt for full attribution.',14,soft)
 p.save('paired')
}
for(const {fd}of descriptors.values())fs.closeSync(fd)
