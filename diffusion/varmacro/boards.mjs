// Pixel-exact diagnostic sheets. Source photographs enter only the held reconstruction view.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import crypto from 'node:crypto'
import sharp from 'sharp'
import {Resvg} from '@resvg/resvg-js'
sharp.concurrency(1)
const run=process.env.NEURON_MACRO_RUN||''
assert(!run||/^[A-Za-z0-9][A-Za-z0-9_-]*$/.test(run))
const folder='E:/Glyphs/Neuron-Research/macro/'+(run?run+'/':'')
const bytes=f=>fs.readFileSync(folder+f)
const read=f=>JSON.parse(bytes(f+'.json'))
const sha=x=>crypto.createHash('sha256').update(x).digest('hex')
const native=read('native'),test=read('evaluation')
const trainLicence=bytes('TF-FLOWERS-CREDITS.txt').toString('utf8')
const index=bytes('held.jsonl').toString('utf8').trimEnd().split('\n').map(s=>JSON.parse(s))
const heldBytes=bytes('held.rgb'),nativeBytes=bytes('native.rgb')
assert.equal(sha(heldBytes),test.samples.data)
assert.equal(sha(nativeBytes),native.rgb)
assert.equal(sha(bytes('held.jsonl')),test.records)
assert.equal(sha(bytes('Latent.ttf')),native.font)
assert.equal(native.font,test.macro)
const f=x=>x.toFixed(2),ss=x=>x.toFixed(3)
const size=384*256*3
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
  let tile=sharp(b,{raw:{width:384,height:256,channels:3}})
  if(zoom)tile=tile.extract({left:144,top:96,width:96,height:64}).resize(384,256,{kernel:'nearest'})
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
for(const [start,tag,zoom]of [[0,'native',false],[5,'native-scenes',false],[0,'native-detail',true]]){
 const p=new Panel(1216,1684)
 p.text(20,31,'NEURON.TTF     /     LENS    +    MACRO                                  NATIVE TYPE    ·    PLAY 16',15,mint,true)
 p.text(20,71,zoom?'A closer look at the center of each image':'One line of text, two learned decoders',30,ivory,true)
 p.text(20,99,zoom?'96 × 64 central crops shown at 4×. Every displayed pixel is repeated exactly.':'The same text and noise produce identical 96 × 64 tokens. Each font maps them to different color tiles.',17,faded)
 const heads=['Lens    /    192 × 128 doubled','Lens    /    bicubic enlargement','Macro    /    native 384 × 256']
 for(let j=0;j<3;j++)p.text(20+j*396,137,heads[j],18,j===2?mint:ivory,true)
 for(let i=0;i<5;i++){
  const r=native.rows[start+i],y=153+i*292
  for(let j=0;j<3;j++)await p.frame(nativeBytes,(i+start)*3+j,20+j*396,y,zoom)
  p.text(20,y+278,r.prompt+'     /     seed '+r.seed,16,ivory,true)
  p.text(812,y+278,'Changed from doubled Lens     '+(100*r.pixelsChangedFromRepeat/98304).toFixed(1)+'%',15,faded)
 }
 p.line(1613)
 p.text(20,1638,'HarfBuzz shaped both fonts directly from text. The middle column uses an external filter as a control.',15,peach)
 p.text(20,1663,'TF Flowers    ·    CC BY 2.0    ·    See TF-FLOWERS-CREDITS.txt for the photographers and source links.',14,faded)
 await p.save(tag)
}
const refs=test.samples.indices.map(id=>index.find(r=>r.index===id))
const credits=['Neuron Macro / private diagnostic comparisons','TF Flowers, CC BY 2.0  https://creativecommons.org/licenses/by/2.0/',
 'The reference photos below were EXIF-oriented, center-fitted at 384 × 256 with Lanczos, and compared with four quantized-token reconstructions.',
 'Detailed views show 4× nearest-neighbor central crops. Full original credits are in TF-FLOWERS-CREDITS.txt.', '']
for(const r of refs){assert(trainLicence.includes(r.credit));credits.push(r.credit)}
fs.writeFileSync(folder+'SHEET-CREDITS.txt',credits.join('\n')+'\n')
for(const zoom of [false,true]){
 const p=new Panel(2008,1734)
 p.text(20,32,'NEURON.TTF     /     DECODER EVALUATION                                   HELD PHOTOS    ·    527 IMAGES    ·    201 PHOTOGRAPHERS',15,mint,true)
 p.text(20,71,zoom?'Where tile boundaries become visible':'Which decoder stays closest to the photograph?',31,ivory,true)
 p.text(20,99,(zoom?'Center crops at 4×. ':'')+'Each row uses one shared 96 × 64 token grid, encoded from the 192 × 128 crop. Column scores average all 527 photographs.',17,faded)
 const heads=['Reference    /    384 × 256','Lens    /    doubled','Lens    /    bicubic','Bicubic    /    255 colors','Macro    /    learned tiles']
 for(let j=0;j<5;j++){
  const x=20+j*396,s=test.all.mean[test.samples.order[j]]
  p.text(x,138,heads[j],18,j===4?mint:ivory,true)
  p.text(x,163,s?f(s.psnr)+' dB    ·    SSIM  '+ss(s.ssim):'EXIF corrected    ·    Lanczos center crop',15,faded)
 }
 for(let i=0;i<5;i++){
  const y=178+i*294,r=refs[i]
  const by=r.credit.split('CC-BY by ')[1].split(' - https')[0]
  for(let j=0;j<5;j++){
   const x=20+j*396
   await p.frame(heldBytes,i*5+j,x,y,zoom)
   const s=r.metrics[test.samples.order[j]]
   p.text(x,y+278,s?f(s.psnr)+' dB    ·    SSIM  '+ss(s.ssim):r.category+'    /    '+by+'    /    CC BY',15,j===4?mint:ivory,j===0)
  }
 }
 p.line(1650)
 p.text(20,1677,'Macro improves on doubled pixels in 524 of 527 images by RGB PSNR. Full-color bicubic wins against Macro in 526. The samples above use the first source hash in each category.',16,peach)
 p.text(20,1706,'TF Flowers    ·    CC BY 2.0    ·    See SHEET-CREDITS.txt for photographer links and changes. Each reconstruction uses encoded photo tokens for this test only.',15,faded)
 await p.save(zoom?'held-detail':'held')
}
