// Inspect nearest candidates at native image resolution with exact pixel replication.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import crypto from 'node:crypto'
import sharp from 'sharp'
import {Resvg} from '@resvg/resvg-js'
sharp.concurrency(1)
const [run,...names]=process.argv.slice(2)
assert([run,...names].every(x=>/^[A-Za-z0-9][A-Za-z0-9_-]*$/.test(x)))
const sha=x=>crypto.createHash('sha256').update(x).digest('hex')
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')
const mint='#8fe4c0',ivory='#f6f5ef',faded='#b6c6d0',peach='#ffbc8e',base='#0e1b22'
const root='E:/Glyphs/Neuron-Research/layers/pet/'+run+'/'
for(const name of names.length?names:['']){
 const d=root+(name?name+'/':'')
 const read=x=>JSON.parse(fs.readFileSync(d+x+'.json'))
 const sheet=read('sheet'),bytes=fs.readFileSync(d+'sheet.rgb')
 assert.equal(sha(bytes),sheet.rgb)
 const results=name?read('summary'):read('calibration')
 const stats=name?results.sets.all.all:results.folds.eval.positive
 const w=1220,h=246+sheet.rows.length*231,size=96*64*3
 const s=['<svg width="'+w+'" height="'+h+'" xmlns="http://www.w3.org/2000/svg"><rect width="100%" height="100%" fill="'+base+'"/>']
 const text=(x,y,t,px=16,c=ivory,b=false)=>s.push('<text x="'+x+'" y="'+y+'" font-size="'+px+'" fill="'+c+'" font-family="Arial" font-weight="'+(b?700:400)+'">'+esc(t)+'</text>')
 const images=[]
 text(20,30,'NEURON.TTF     /     LEARNED PET PORTRAITS     •     PRIVATE SOURCE COMPARISON',15,mint,true)
 text(20,68,name?name+'     /     closest aligned photos':'Can the screen recognize a known copy?',29,ivory,true)
 text(20,98,name?stats.n+' draws     /     '+stats.exact+' exact     /     '+stats.calibrated+' flagged at '+results.threshold.toFixed(2)+'     /     Highest registered similarity '+stats.scores.max.toFixed(3):stats.detected+' of '+stats.n+' evaluation copies caught. Weakest copy per treatment and strongest blend and unrelated case shown.',17,faded)
 ;[name?name.endsWith('-native')?'Font output at 96 × 64':'Offline sample':'Control image','Closest raw RGB','Best structural match','Aligned and recolored'].forEach((x,i)=>text(20+i*298,137,x,18,i===3?mint:ivory,true))
 for(const [i,r]of sheet.rows.entries()){
   const y=150+i*231
   for(let j=0;j<4;j++){
     const k=i*4+j,frame=bytes.subarray(k*size,(k+1)*size)
     const input=await sharp(frame,{raw:{width:96,height:64,channels:3}}).resize(288,192,{kernel:'nearest'}).png().toBuffer()
     images.push({input,top:y,left:20+298*j})
   }
   const lab=m=>'#'+String(m.slot).padStart(3,'0')+'  '+(m.usable?'fit':'excluded')+(m.flip?'  flipped':'')
   text(20,y+215,(name?r.category+' '+r.query+'   /   ':'')+r.name,16,ivory,true)
   text(318,y+215,lab(r.raw)+'   ·   '+r.rawRMSE.toFixed(1)+' RMSE',14,faded)
   text(616,y+215,lab(r.matched),15,faded)
   text(914,y+215,r.score.toFixed(3)+' similarity    /    '+(r.matched.coverage*100).toFixed(0)+'% overlap',15,r.score>=results.threshold?peach:mint,true)
 }
 text(20,h-53,'The rightmost preview registers the source to the query. Dark margins fall outside the overlap. Whole-image checks can miss small copied regions.',15,faded)
 text(20,h-25,'Sources include Wikimedia Commons photos listed as CC0 in PD12M. See adjacent credits for individual source records. Keep this diagnostic local.',14,faded)
 s.push('</svg>')
 const bg=new Resvg(s.join(''),{font:{loadSystemFonts:false,fontFiles:['C:/Windows/Fonts/arial.ttf','C:/Windows/Fonts/arialbd.ttf'],defaultFontFamily:'Arial'}}).render().asPng()
 const path=d+(name.endsWith('-native')?'native-inspection.png':'inspection.png')
 assert(!fs.existsSync(path),path)
 await sharp(bg).composite(images).removeAlpha().png().toFile(path)
 const pixels=await sharp(path).removeAlpha().raw().toBuffer()
 for(const [i,a]of images.entries()){
   for(let y=0;y<64;y++)for(let x=0;x<96;x++){
     const src=i*size+3*(96*y+x)
     const out=3*((a.top+y*3+1)*w+a.left+x*3+1)
     for(let channel=0;channel<3;channel++)assert.equal(pixels[out+channel],bytes[src+channel])
   }
 }
 console.log('proof',name||'calibration',sha(fs.readFileSync(path)))
}
