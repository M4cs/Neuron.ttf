import fs from 'node:fs'
import sharp from 'sharp'
import {json,digest} from './sources.mjs'
import {sourceImage,W,H,N,rgb} from './quantize.mjs'
import {brand} from '../web/brand.mjs'

const rights=json('out/rights.json'),samples=rights.photos
const m=json('out/metrics.json').summary
const dx=json('out/diagnostic/test.json').summary
const titles={'race':'Standing sprint','cruiser':'Seated cruiser','polo':'Bicycle polo','tri':'Time trial'}
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('"','&quot;')
const tag=(url,label)=>'<a rel="noreferrer" href="'+esc(url)+'">'+esc(label)+'</a>'
const image=(name,desc,data,photo=false)=>'<figure><figcaption>'+esc(name)+'</figcaption><img alt="'+esc(desc)+'" class="'+(photo?'photo':'pixel')+'" width="384" height="256" src="data:image/'+(photo?'jpeg':'png')+';base64,'+data.toString('base64')+'"></figure>'
const frame=async(name,i,label,source)=>{
 const rows=fs.readFileSync('out/'+name+'/scenes.u8')
 const map=rows.subarray(i*N,i*N+N)
 const out=await sharp(rgb(map),{raw:{width:W,height:H,channels:3}}).png().toBuffer()
 return image(label,label+' • '+source.title,out)
}
const sections=Array.from({length:3},()=>[])
for(const [i,s] of samples.entries()){
 const file=await sourceImage(s)
 const img=await sharp(file.crop,{raw:{width:W*4,height:H*4,channels:3}}).jpeg({quality:93}).toBuffer()
 const photo=image('Source',s.title+' by '+s.author,img,true)
 const caption='<div class="cap"><b>'+titles[s.slug]+'</b><span>'+tag(s.page,s.title)+' by '+esc(s.author)+' · '+tag(s.license,'CC BY 2.0')+'</span></div>'
 const entry=pics=>'<article><div class="grid">'+pics.join('')+'</div>'+caption+'</article>'
 const rendered=await frame('semantic',i,'Hand rig',s)
 const fox=await frame('transfer',i*3,'Fox',s)
 const k=m.pose.bySource[s.slug]
 sections[0].push(entry([photo,await frame('simple',i,'Box filter',s),await frame('edge',i,'Superpixels',s),rendered]))
 sections[1].push(entry([photo,fox,await frame('transfer',i*3+1,'Frog',s),await frame('transfer',i*3+2,'Robot',s)]))
 sections[2].push(entry([photo,await frame('diagnostic/teacher',i,'Pose teacher · '+k.hits+'/'+k.count,s),
   await frame('diagnostic/anchored',i,'Measured supports',s),fox.replace('<figcaption>Fox</figcaption>','<figcaption>Hand rig</figcaption>')]))
}
const face=(name,src)=>'@font-face{font-family:'+name+';src:url(data:font/woff2;base64,'+fs.readFileSync('../web/'+src+'.woff2').toString('base64')+');font-weight:100 900}'
const css=fs.readFileSync('proof.css','utf8')
const start='<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">'+
 '<meta http-equiv="Content-Security-Policy" content="default-src &apos;none&apos;; img-src data:; style-src &apos;unsafe-inline&apos;; font-src data:">'+
 '<title>Riders · Neuron.ttf field study</title><style>'+face('Grotesk','grotesk')+face('Plex','mono')+css+'</style>'+
 '<body><main><header>'+brand+' Glyph Arcade <span>Neuron.ttf / Offline study 01</span></header>'+
 '<div class="title"><h1>Four riders<em>.</em></h1><div class="controls" role="radiogroup" aria-label="View">'+
 ['Conversion','Cast transfer','Pose test'].map((label,i)=>'<label><input type=radio name=tab id="t'+i+'"'+(i===0?' checked':'')+'>'+label+'</label>').join('')+'</div></div>'
const groups=[
 ['Four photographs, one 16-color palette. The first two methods simplify the photograph. The last redraws the rider from a hand-measured skeleton.',
  'Single-pixel islands fall from 4.12% with a box filter to 3.13% with superpixels and 0.93% with a hand rig. Color error rises from 22.45 to 22.65 and 28.22 in CIELAB. The box filter is the reference for color error.'],
 ['One artist-defined body plan per species, four measured poses. The bicycle, perspective and hand contacts come from the same photograph in each row.',
  'Eleven visible supports across four riders survive in all three transfers. We checked for touching rider and gear labels within four pixels of each authored grip and pedal. Bodies share these coordinates by construction.'],
 ['The teacher estimates the fox’s body from the rider. Measured supports add hand and foot targets plus a saddle when seated. The right column uses the full hand rig.',
  'The teacher placed '+dx.teacher.hits+' of '+dx.teacher.n+' visible joints within 10% of the person’s size. Known supports raised that to '+dx.anchored.hits+'. The bicycle and silhouette widths are authored in both trials. We measured the poses after reviewing the teacher, so the result needs a blind test.']
]
const content=groups.map(([title,detail],i)=>'<section class="v'+i+'"><p class="intro">'+title+'</p>'+sections[i].join('')+'<p class="detail">'+detail+'</p></section>').join('')
const footer='<footer><h2>What’s real here</h2><div class="cols">'+
 '<p>These are local compiler comparisons at 192 × 128, made before font training. Each source is cropped and the following columns show altered pixels or an illustrated interpretation. The silhouettes and layer order are authored. The photos and captions do not imply endorsement.</p>'+
 '<p>Photo credits and licenses appear below each row. Google LLC provided '+tag(rights.annotations.documentation,'Open Images')+' boxes, relations and wheel masks under '+tag(rights.annotations.license,'CC BY 4.0')+'. We filtered and resized the masks. Three of eight wheels had a match. One candidate belonged to a background bicycle.</p>'+
 '<p>The CPU pose estimator comes from '+tag(rights.model.documentation,'OpenCV Zoo / MediaPipe')+' under '+tag(rights.model.license,'Apache 2.0')+'. Our fixed-palette superpixels draw on '+tag(rights.method,'Gerstner et al.')+'. Four people in similar side views cannot establish performance on unseen poses or other camera angles.</p>'+
 '</div></footer></main></body></html>'
const html=start+content+footer
if(/<script\b|<img[^>]*src="https:/i.test(html))throw Error('Unexpected external media')
fs.writeFileSync('out/Photo-Study.html',html)
fs.copyFileSync('../web/licenses.txt','out/licenses.txt')
console.log(html.length,digest(html))
