import fs from 'node:fs'
import assert from 'node:assert/strict'
import crypto from 'node:crypto'
import sharp from 'sharp'
import {Resvg} from '@resvg/resvg-js'
sharp.concurrency(1)
const model='solis',mode='native-picks'
const run=process.env.NEURON_PRISM_RUN||''
assert(!run||/^[A-Za-z0-9][A-Za-z0-9_-]*$/.test(run))
const folder='E:/Glyphs/Neuron-Research/layers/'+(run?'runs/'+run+'/':'')+model+'/'+mode+'/'
const bytes=f=>fs.readFileSync(folder+f)
const read=f=>JSON.parse(bytes(f+'.json'))
const sha=x=>crypto.createHash('sha256').update(x).digest('hex')
const native=read('report')
const rgb=bytes('compare.rgb')
assert.equal(sha(rgb),native.rgb)
for(const i of [0,2])assert.equal(sha(bytes('../'+(i?'large':'small')+'/Latent.ttf')),native.fonts[i].font)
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

const ids=[0,1,2,3,4,5]
const cards=JSON.parse(fs.readFileSync('E:/Glyphs/Neuron-Research/camera/lumen/solis/cards.json'))
for(const i of ids){
 assert.equal(native.rows[i].prompt,cards[i].prompt)
 assert.equal(native.rows[i].seed,cards[i].seed)
}
const title=model[0].toUpperCase()+model.slice(1)
for(const zoom of [false,true]){
 const p=new Panel(1216,1978)
 p.text(20,31,'NEURON.TTF     /     '+title.toUpperCase()+'      •      NATIVE TYPE     /     PLAY 16',15,mint,true)
 p.text(20,72,zoom?'The same tokens up close':'One string, three resolutions',30,ivory,true)
 p.text(20,100,zoom?'Central 96 × 64 region of each comparison at 4×. Every display pixel is repeated exactly.':'Each row shares all 6,144 sampled tokens. The font maps each token to one, four or sixteen pixels.',17,faded)
 const heads=['96 × 64    /    shown at 4×','192 × 128    /    shown at 2×','384 × 256    /    actual size']
 if(zoom){heads[0]='96 × 64    /    detail';heads[1]='192 × 128    /    detail';heads[2]='384 × 256    /    detail'}
 for(let j=0;j<3;j++)p.text(20+j*396,137,heads[j],18,j===2?mint:ivory,true)
 for(let i=0;i<ids.length;i++){
  const j=ids[i],r=native.rows[j],y=153+i*292
  assert.equal(r.trajectory.length,17)
  for(let k=0;k<3;k++)await p.frame(rgb,j*3+k,20+k*396,y,zoom)
  p.text(20,y+278,r.prompt+'     /     seed '+r.seed,16,ivory,true)
  p.text(812,y+278,(r.changedFromRepeat*100/98304).toFixed(1)+'% differ from pixel doubling',15,mint)
 }
 p.line(1907)
 p.text(20,1933,'All 17 playback states checked against the CPU sampler. The larger font learns color within each token from paired training photos.',15,faded)
 p.text(20,1957,'Training data include TF Flowers (CC BY 2.0) and PD12M Commons (CC0). Photographers and sources in the adjacent credits files.',14,faded)
 await p.save(zoom?'detail':'comparison')
}
