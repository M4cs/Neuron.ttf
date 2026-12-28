// Pixel-exact diagnostic sheets. Source photographs enter only the held reconstruction view.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import crypto from 'node:crypto'
import sharp from 'sharp'
import {Resvg} from '@resvg/resvg-js'
sharp.concurrency(1)
const run=process.env.NEURON_INK_RUN||''
assert(!run||/^[A-Za-z0-9][A-Za-z0-9_-]*$/.test(run))
const folder='E:/Glyphs/Neuron-Research/profile/ink/'+(run?run+'/':'')
const bytes=f=>fs.readFileSync(folder+f)
const read=f=>JSON.parse(bytes(f+'.json'))
const sha=x=>crypto.createHash('sha256').update(x).digest('hex')
const samples=read('samples'),test=read('results'),all=test.sources.all
const index=bytes('measurements.jsonl').toString('utf8').trimEnd().split('\n').map(s=>JSON.parse(s))
const rgb=bytes('samples.rgb')
assert.equal(sha(rgb),samples.rgb)
assert.equal(sha(bytes('measurements.jsonl')),test.data)
assert.equal(samples.measurements,test.data)
const records=samples.slots.map(k=>index[k])
const classes=Object.fromEntries(records.map((r,i)=>[r.category,i]))
assert(Object.keys(classes).length===19)
const f=x=>x.toFixed(2),ss=x=>x.toFixed(3)
const size=192*128*3
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')
const mint='#8fe4c0',ivory='#f6f5ef',faded='#b6c6d0',peach='#ffbc8e',base='#0e1b22'
class Panel{
 constructor(width,height){
  this.width=width;this.height=height
  this.svg=['<svg width="'+width+'" height="'+height+'" xmlns="http://www.w3.org/2000/svg"><rect width="100%" height="100%" fill="'+base+'"/>']
  this.img=[]
 }
 text(x,y,t,px=16,fill=ivory,b=false){
  this.svg.push('<text x="'+x+'" y="'+y+'" font-size="'+px+'" fill="'+fill+'" font-family="Arial" font-weight="'+(b?700:400)+'">'+esc(t)+'</text>')
 }
 line(y){this.svg.push('<path d="M 20 '+y+' H '+(this.width-20)+'" stroke="#364753"/>')}
 async frame(buf,id,x,y,zoom=false){
  let b=buf.subarray(size*id,size*(id+1))
  assert.equal(b.length,size)
  let tile=sharp(b,{raw:{width:192,height:128,channels:3}})
  if(zoom)tile=tile.extract({left:48,top:32,width:96,height:64})
  tile=tile.resize(384,256,{kernel:'nearest'})
  this.img.push({input:await tile.png().toBuffer(),left:x,top:y})
 }
 async save(name){
  this.svg.push('</svg>')
  const bg=new Resvg(this.svg.join(''),{font:{loadSystemFonts:false,fontFiles:['C:/Windows/Fonts/arial.ttf','C:/Windows/Fonts/arialbd.ttf'],defaultFontFamily:'Arial'}}).render().asPng()
  const path=folder+name+'.png'
  await sharp(bg).composite(this.img).removeAlpha().png().toFile(path)
  const raw=await sharp(path).removeAlpha().raw().toBuffer()
  for(const image of this.img){
   const p=await sharp(image.input).removeAlpha().raw().toBuffer()
   for(let j=0;j<256;j++){
    const start=((image.top+j)*this.width+image.left)*3
    assert.equal(raw.compare(p,384*j*3,384*(j+1)*3,start,start+384*3),0)
   }
  }
  console.log('verified',name,this.width,this.height,sha(bytes(name+'.png')))
 }
}

const credits=['Neuron.ttf  /  Private dictionary evaluation','Only the selected samples on the local research boards are listed below.',
'TF Flowers  ·  CC BY 2.0  ·  https://creativecommons.org/licenses/by/2.0/',
'PD12M Commons  ·  marked CC0 in Spawning/PD12M, revision 867988b01138799b89d3ffdd5b4f7e1455951f32',
'See TF-FLOWERS-CREDITS.txt, COMMONS-CREDITS.txt and LICENSE-Metadata.txt in this folder.',
'Every reference was EXIF oriented, cropped to 192 × 128, then projected onto frozen dictionaries. Some boards show enlarged center crops.',
'The lowest source crop SHA-256 per category determines all examples.']
for(const r of records){
 credits.push('',r.category+'  /  '+r.hash,r.credit)
 const k=classes[r.category]*samples.modes.length*size
 assert.equal(sha(rgb.subarray(k,k+size)),r.hash)
}
fs.writeFileSync(folder+'SHEET-CREDITS.txt',credits.join('\n')+'\n')
const main=['sunflowers','cat','airplane','sunset','forest']
const sets=[
 ['comparison',main,false,true],['detail',main,true,true],
 ['flowers',['daisy','dandelion','roses','sunflowers','tulips']],
 ['wildlife',['panda','cat','dog','bird','butterfly']],
 ['transport',['train','car','airplane','ship']],
 ['landscape',['waterfall','mountain','forest','beach','sunset']]]
const cap=t=>t[0].toUpperCase()+t.slice(1)
const author=r=>r.collection===0?r.credit.split('CC-BY by ')[1].split(' - http')[0]+'   ·   CC BY':'Commons   ·   PD12M   ·   CC0'
for(const [tag,names,zoom=false,compact=false]of sets){
 const keys=compact?['reference','Photo2','Lumen']:['reference','Photo2','contractSearch','Lumen']
 const heads={reference:'Photograph',Photo2:'Photo2     /     255 colors',contractSearch:'Lumen remapped     /     255 colors',Lumen:'Lumen     /     4,095 colors'}
 const p=new Panel(28+396*keys.length,281+296*names.length)
 p.text(20,31,'NEURON.TTF      /      HELD PHOTOS                                      RECONSTRUCTION     ·     192 × 128',15,mint,true)
 p.text(20,71,zoom?'Color and texture up close':compact?'More colors, the same 12,288 tiles per dictionary':cap(tag)+'    /    What changes when Lumen uses the old palette?',29,ivory,true)
 p.text(20,100,zoom?'Central 96 × 64 crops at 4×. Each score describes the complete image.':'Each image uses 6,144 nearest 2 × 2 tiles. Header scores average 1,212 photographs excluded from training.',17,faded)
 for(let j=0;j<keys.length;j++){
  const key=keys[j],x=20+396*j,m=all.means[key]
  p.text(x,139,heads[key],18,key==='Lumen'?mint:ivory,true)
  p.text(x,163,m?f(m.psnr)+' dB    ·    SSIM  '+ss(m.ssim):'TF Flowers and PD12M Commons',15,faded)
 }
 for(let i=0;i<names.length;i++){
  const y=180+296*i,k=classes[names[i]],r=records[k]
  for(let j=0;j<keys.length;j++){
   const key=keys[j],x=20+396*j
   const id=k*samples.modes.length+samples.modes.indexOf(key)
   await p.frame(rgb,id,x,y,zoom)
   const m=r.measured[key]?.metrics
   p.text(x,y+279,m?f(m.psnr)+' dB    ·    SSIM  '+ss(m.ssim):cap(r.category)+'    /    '+author(r),15,j===keys.length-1?mint:ivory,j===0)
  }
 }
 const y=p.height-92;p.line(y)
 p.text(20,y+25,compact?'Photo2 learned from training flowers. Lumen also used Commons photos and a different tile-fitting method.':'The remapped control snaps each Lumen color to its closest Photo2 color, then searches every tile again.',15,peach)
 p.text(20,y+50,'The encoder receives pixels from a photograph. This test measures the dictionary’s accuracy. Prompt generation is a separate task.',15,faded)
 p.text(20,y+75,'The first crop hash in each category determined the examples. See SHEET-CREDITS.txt for authors, links and changes.',14,faded)
 await p.save(tag)
}
