// Pixel-registered inspection sheet. Both crops have 32 × 32 cells on screen.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import crypto from 'node:crypto'
import sharp from 'sharp'
import {Resvg} from '@resvg/resvg-js'
sharp.concurrency(1)
const run=process.env.NEURON_HARBOR_CHECK||''
assert(!run||/^[A-Za-z0-9][A-Za-z0-9_-]*$/.test(run))
const folder='E:/Glyphs/Neuron-Research/layers/patches/harbor/'+(run?'runs/'+run+'/':'')
const sha=x=>crypto.createHash('sha256').update(x).digest('hex')
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')
const mint='#8fe4c0',ivory='#f6f5ef',faded='#b6c6d0',peach='#ffbc8e',base='#0e1b22'
const manifests=JSON.parse(fs.readFileSync(folder+(process.argv.includes('--faces')?'faces':'boards')+'.json'))
for(const [name,m]of Object.entries(manifests)){
 const bytes=fs.readFileSync(folder+name+'.rgb')
 assert.equal(sha(bytes),m.rgb)
 const w=1060,h=242+m.rows.length*233
 const s=['<svg width="'+w+'" height="'+h+'" xmlns="http://www.w3.org/2000/svg"><rect width="100%" height="100%" fill="'+base+'"/>']
 const text=(x,y,t,px=16,c=ivory,b=false)=>s.push('<text x="'+x+'" y="'+y+'" font-size="'+px+'" fill="'+c+'" font-family="Arial" font-weight="'+(b?700:400)+'">'+esc(t)+'</text>')
 const images=[]
 text(20,31,'NEURON.TTF     /     HARBOR      ·      PRIVATE PATCH DIAGNOSTIC',15,mint,true)
 text(20,68,name==='faces'?'Central regions with edges in multiple directions':name==='nearby'?'Which regions look most alike?':'How well does retrieval find inserted patches?',29,ivory,true)
 text(20,97,name==='faces'?'The three strongest central candidates followed by two group-excluded controls. The first row crossed the review threshold.':name==='nearby'?'Strongest matches per species and method. Dog seed 12 met the review cutoff twice and stayed below both flag cutoffs.':'The median-scoring retrieval for each treatment. The matched source may differ from the known insert.',16,faded)
 ;[20,324,532,740].forEach((x,i)=>text(x,134,[name!=='controls'?'Query at 96 × 64':'Composite control','Query crop','Matched crop','Candidate source'][i],17,i===2?peach:i===1?mint:ivory,true))
 const full=64*192*3,short=32*64*3
 for(const [i,r]of m.rows.entries()){
    const y=152+i*233,b=(full+short)*i,k=r.match
    const lab=r.seed===null?r.name:r.category+' '+r.seed+'   /   '+r.name
    text(20,y+216,lab,15,ivory,true)
    text(324,y+216,k.score.toFixed(3)+' similarity',15,mint,true)
    text(532,y+216,k.rmse.toFixed(1)+' RGB RMSE',15,faded)
    text(740,y+216,r.source+'   /   '+(k.flip?'mirror':'original')+'   /   '+(k.scale??1).toFixed(2)+'× span',15,peach)
    for(const j of [0,1]){
      const raw=bytes.subarray(b,b+full)
      const edge=j?peach:mint
      const offX=Math.max(.5,3*(j?k.sx:k.x)),offY=Math.max(.5,3*(j?k.sy:k.y)),side=96*(j?(k.scale||1):1)
      const rect=Buffer.from('<svg width="288" height="192" xmlns="http://www.w3.org/2000/svg"><rect x="'+offX+'" y="'+offY+'" width="'+Math.min(side,287-offX)+'" height="'+Math.min(side,191-offY)+'" fill="none" stroke="#0b171d" stroke-width="4"/><rect x="'+offX+'" y="'+offY+'" width="'+Math.min(side,287-offX)+'" height="'+Math.min(side,191-offY)+'" fill="none" stroke="'+edge+'" stroke-width="2"/></svg>')
      const input=await sharp(raw,{raw:{width:192,height:64,channels:3}}).extract({left:96*j,top:0,width:96,height:64}).resize(288,192,{kernel:'nearest'}).composite([{input:rect}]).png().toBuffer()
      images.push({input,left:j?740:20,top:y})
      const parts=bytes.subarray(b+full,b+full+short)
      const crop=await sharp(parts,{raw:{width:64,height:32,channels:3}}).extract({left:j*32,top:0,width:32,height:32}).resize(192,192,{kernel:'nearest'}).png().toBuffer()
      images.push({input:crop,left:324+j*208,top:y})
    }
 }
 text(20,h-52,'Each central crop is shown at 6×. Candidate colors are unchanged. Scale matches resample the source using bilinear filtering.',14,faded)
 text(20,h-25,'Private comparison. PD12M Commons CC0 and TF Flowers CC BY 2.0. Source records and acknowledgements are adjacent.',14,faded)
 s.push('</svg>')
 const bg=new Resvg(s.join(''),{font:{loadSystemFonts:false,fontFiles:['C:/Windows/Fonts/arial.ttf','C:/Windows/Fonts/arialbd.ttf'],defaultFontFamily:'Arial'}}).render().asPng()
 const path=folder+name+'.png'
 assert(!fs.existsSync(path))
 await sharp(bg).composite(images).removeAlpha().png().toFile(path)
 const out=await sharp(path).removeAlpha().raw().toBuffer()
 for(let i=0;i<m.rows.length;i++)for(let dy=0;dy<32;dy++)for(let dx=0;dx<64;dx++){
   const src=(full+short)*i+full+(dy*64+dx)*3,dst=((152+i*233+dy*6+2)*w+324+208*(dx>>5)+(dx%32)*6+2)*3
   for(let c=0;c<3;c++)assert.equal(out[dst+c],bytes[src+c])
 }
 console.log('verified',name,sha(fs.readFileSync(path)))
}
