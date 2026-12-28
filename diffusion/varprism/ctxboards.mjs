// Read real HarfBuzz states from ctxnative.py. Inspect matched refits and pixel differences.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import crypto from 'node:crypto'
import sharp from 'sharp'
import {Resvg} from '@resvg/resvg-js'
sharp.concurrency(1)

const [model,width]=process.argv.slice(2)
assert(/^[A-Za-z0-9][A-Za-z0-9_-]*$/.test(model))
assert(['192','384'].includes(width))
const run=process.env.NEURON_PRISM_RUN||''
assert(!run||/^[A-Za-z0-9][A-Za-z0-9_-]*$/.test(run))
const folder='E:/Glyphs/Neuron-Research/layers/'+(run?'runs/'+run+'/':'')+'context/'+model+'/'+width+'/'
const bytes=f=>fs.readFileSync(folder+f)
const read=f=>JSON.parse(bytes(f+'.json'))
const sha=x=>crypto.createHash('sha256').update(x).digest('hex')
const native=read('report')

const rgb=bytes('comparison.rgb')
assert.equal(sha(rgb),native.rgb)
assert.equal(sha(bytes('Latent.ttf')),native.font)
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
  assert(!fs.existsSync(path),path)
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


const p=new Panel(1216,1978)
p.text(20,31,'NEURON.TTF   /   '+model.toUpperCase()+'   •   '+width+' × '+Number(width)*2/3+'     /     PLAY 16',15,mint,true)
p.text(20,72,'Does one neighboring color help?',30,ivory,true)
p.text(20,100,'Both columns use the same sampled tokens. A native font tests a single color class immediately to the left or right.',17,faded)
const heads=['Matched one-token refit','Native conditional tiles','Absolute RGB change × 6']
for(let j=0;j<3;j++)p.text(20+j*396,137,heads[j],18,j===1?mint:ivory,true)
for(let i=0;i<6;i++){
  const r=native.records[i],y=153+i*292
  assert.equal(r.trajectory.length,17)
  for(let k=0;k<3;k++)await p.frame(rgb,i*3+k,20+k*396,y)
  p.text(20,y+278,r.prompt+'     /     seed '+r.seed,16,ivory,true)
  p.text(812,y+278,(r.changed*100/r.total).toFixed(2)+'% of pixels changed',15,mint)
}
p.line(1907)
p.text(20,1933,'All 17 states verified in HarfBuzz. The comparison uses a baseline fitted on identical TRAIN pairs. Difference colors clip at 255.',15,faded)
p.text(20,1957,'Training data include TF Flowers (CC BY 2.0) and PD12M Commons (CC0). Photographers and sources in the adjacent credits files.',14,faded)
await p.save('comparison')
