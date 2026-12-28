// Pixel-exact diagnostic sheets. Source photographs enter only the held reconstruction view.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import crypto from 'node:crypto'
import sharp from 'sharp'
import {Resvg} from '@resvg/resvg-js'
sharp.concurrency(1)
const run=process.argv[2]
assert(/^[a-zA-Z0-9][a-zA-Z0-9._-]*$/.test(run))
const folder='E:/Glyphs/Neuron-Research/origin/vista/'+run+'/'
const bytes=f=>fs.readFileSync(folder+f)
const read=f=>JSON.parse(bytes(f+'.json'))
const sha=x=>crypto.createHash('sha256').update(x).digest('hex')
const spec=read('audit'),cases=read('cases'),rgb=bytes('cases.rgb'),variation=read('variation')
const train=bytes('train.jsonl').toString('utf8').trimEnd().split('\n').map(t=>JSON.parse(t))
assert.equal(sha(rgb),cases.images)
assert.equal(cases.font,spec.files['Latent.ttf'])
assert.equal(sha(bytes('shown.jsonl')),cases.displayed)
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
 async frame(obj,x,y){
  const b=rgb.subarray(size*obj.image,size*(obj.image+1))
  assert.equal(sha(b),obj.pixels)
  assert.equal(b.length,size)
  let tile=sharp(b,{raw:{width:192,height:128,channels:3}})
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


const credits=['Neuron.ttf   /   Private training-match audit  /  '+spec.model,'Model SHA-256 '+cases.font,
'Source crops are 192 × 128. Every training photograph in a sheet is enlarged with nearest-neighbor sampling, with horizontal reflections labeled.',
'TF Flowers CC BY 2.0   https://creativecommons.org/licenses/by/2.0/',
'Commons marked CC0 by PD12M  https://creativecommons.org/publicdomain/zero/1.0/',
'Full attribution and metadata terms accompany the sheets.']
for(const k of cases.credits){
 const r=train[k]
 assert.equal(r.split,'train')
 credits.push('','TRAIN #'+k+'   '+r.category+'   '+r.hash,r.credit)
}
fs.writeFileSync(folder+'SHEET-CREDITS.txt',credits.join('\n')+'\n')
const cap=s=>s[0].toUpperCase()+s.slice(1)
const version=spec.model.toUpperCase()
const stamp=o=>o.kind==='natural'?'seed '+o.seed:'prefix '+o.prefix
const who=o=>{
 const r=train[o.slot]
 if(r.collection===1)return 'Commons   ·   PD12M CC0'
 const by=r.credit.split('CC-BY')[1].split(' - http')[0].replace(/^[- ]*by /,'').trim()
 return (by.length>32?by.slice(0,30)+'…':by)+'   ·   CC BY'
}
for(const [name,rows]of Object.entries(cases.sheets)){
 const nearest=name.startsWith('closest')
 const vary=name==='variation'
 const cols=nearest?3:rows[0].length
 const width=28+396*cols
 const p=new Panel(width,261+rows.length*313)
 p.text(20,30,'NEURON.TTF      /      '+version+'                                      NATIVE FONT    ·    192 × 128',15,mint,true)
 let title='One caption, four ordinary seeds'
 let note='Only the random input changes across each row. Every example was shaped with the actual TrueType font.'
 let heads=Array.from({length:cols},(_,j)=>'Seed '+j)
 if(nearest){
  title=name==='closest-rgb'?'Closest whole-frame color matches':'Strongest layout matches'
  note='Extremes across the measured inputs. Each row compares the output to two training photos. Reflections are marked.'
  heads=['Text and noise','Closest RGB candidate','Highest luma correlation']
 }else if(vary){
  title='Which part of the string changes the picture?'
  note='Each column changes one part of the base string. Layout is the correlation of 24 × 16 luminance maps. A value of 1 means the maps match after normalization.'
  heads=['Base input','Global mode only','Six regional digits only','Fine noise only']
 }else title=cap(name)+'     /     '+title
 p.text(20,70,title,29,ivory,true)
 p.text(20,99,note,16,faded)
 for(let j=0;j<cols;j++)p.text(20+396*j,138,heads[j],18,j===0?mint:ivory,true)
 for(let i=0;i<rows.length;i++){
  const y=154+i*313
  const items=nearest?[rows[i].output,rows[i].rgb,rows[i].luma]:rows[i]
  for(let j=0;j<cols;j++){
   const x=20+396*j,o=items[j]
   await p.frame(o,x,y)
   if(nearest&&j){
    const metric=j===1?'RMSE  '+f(o.rmse)+(rows[i].certified?'':'   ·   candidate'):'r  '+ss(o.ncc)
    p.text(x,y+277,cap(o.category)+'   /   '+metric+(o.flip?'   ·   flipped':''),15,ivory,true)
    p.text(x,y+296,'#'+o.slot+'   '+who(o),14,faded)
   }else{
    p.text(x,y+277,o.prompt+'     /     '+stamp(o),15,j===0?mint:ivory,true)
    let sub='Mode '+o.mode+'    ·    prefix '+o.prefix
    if(vary)sub=j?'Layout  '+ss(o.change.lumaNCC)+'    ·    '+o.change.pixelPct.toFixed(1)+'% pixels changed':'Mode '+o.mode+'    ·    reference'
    if(nearest)sub='Mode '+o.mode+'    ·    HarfBuzz    ·    PLAY 16'
    p.text(x,y+296,sub,14,faded)
   }
  }
 }
 const y=p.height-100;p.line(y)
 let summary='The first digit selects a mode. Regional controls and local sampling adjust the result.'
 if(vary){
  const s=variation.shares.structure
  summary='Share of standardized layout variance     /     mode '+f(s.mode)+'%     ·     regions within mode '+f(s.regions)+'%     ·     fine sampling '+f(s.fine)+'%'
 }
 if(nearest)summary='A shared horizon or background color can drive a match. This check cannot rule out memorization of individual parts.'
 p.text(20,y+28,summary,16,peach)
 p.text(20,y+53,nearest?'RGB uses full-size crops, with bounded candidate search. Layout uses 24 × 16 luma. No held photographs entered the search.':'The complete text and seed controls are reproducible from frames.jsonl. Every displayed output matched the numerical reference.',15,faded)
 p.text(20,y+77,'TF Flowers    ·    CC BY 2.0       /       PD12M Commons    ·    CC0       /       See SHEET-CREDITS.txt and the accompanying notices.',14,faded)
 await p.save(name)
}
