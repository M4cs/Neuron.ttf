import fs from 'node:fs'
import {createHash} from 'node:crypto'
import {fileURLToPath} from 'node:url'
import {execFileSync} from 'node:child_process'
import assert from 'node:assert/strict'
import {unzipSync} from 'fflate'
import {PNG} from 'pngjs'

process.chdir(fileURLToPath(new URL('.',import.meta.url)))
export const digest=data=>createHash('sha256').update(data).digest('hex')
export const json=file=>JSON.parse(fs.readFileSync(file))
export const write=(file,data)=>fs.writeFileSync(file,JSON.stringify(data,null,2)+'\n')
const B='https://storage.googleapis.com/openimages/'
const M='opencv/opencv_zoo/main/models/pose_estimation_mediapipe/'
const g='https://raw.githubusercontent.com/'+M
const files={
 'ids.csv':B+'2018_04/validation/validation-images-with-rotation.csv',
 'relations.csv':B+'v6/oidv6-validation-annotations-vrd.csv',
 'masks.csv':B+'v5/validation-annotations-object-segmentation.csv',
 'classes.csv':B+'v7/oidv7-class-descriptions-boxable.csv',
 ...Object.fromEntries([1,5,9].map(i=>['mask-'+i+'.zip',B+'v5/validation-masks/validation-masks-'+i+'.zip'])),
 'pose.onnx':'https://media.githubusercontent.com/media/'+M+'pose_estimation_mediapipe_2023mar.onnx',
 'Teacher-LICENSE.txt':g+'LICENSE'
}
const photos=[
 ['race','9fc6b9554a142b1a','708804504','ludo29','Ludovic Péron','Matej Jurco',['d60a63c7','ebbc3b6a']],
 ['cruiser','16b672c8e743d0c7','14289042367','twbuckner','-ted','Tour de Fat, Durham, North Carolina, 2014',['89839c52']],
 ['polo','5a6f76adceec9d57','3633972761','jonnyhunter','Jonny Hunter','Wheelie',['c81af98b']],
 ['tri','a068ea435a318d8d','9762590406','fleur-design','The Pug Father','IRONMAN Louisville cyclist',[]]
]
const by2='https://creativecommons.org/licenses/by/2.0/'
const by4='https://creativecommons.org/licenses/by/4.0/'
const hashes=json('pins.json')
export const teacherSha='9d89c599319a18fb7d2e28451a883476164543182bafca5f09eb2cf767ed2f3f'
assert.equal(hashes['pose.onnx'],teacherSha)
function get(name,url){
 const file='cache/'+name
 if(!fs.existsSync(file)&&process.argv.includes('--fetch')){
   fs.mkdirSync('cache',{recursive:true})
   execFileSync(process.platform==='win32'?'curl.exe':'curl',['--fail','--silent','--show-error','--location','--max-time','90','--proto','=https','--output',file,url])
 }
 const bytes=fs.readFileSync(file)
 if(hashes[name])assert.equal(digest(bytes),hashes[name],'Pinned bytes changed for '+name)
 return bytes
}
const lines=name=>get(name,files[name]).toString('utf8').trim().split(/\r?\n/)
export function prepare(){
 fs.mkdirSync('out',{recursive:true})
 fs.mkdirSync('out/annotations',{recursive:true})
 const ids=lines('ids.csv'),rels=lines('relations.csv'),segs=lines('masks.csv'),labels=new Set(lines('classes.csv'))
 for(const tag of ['/m/04yx4,Man','/m/0199g,Bicycle','/m/01bqk0,Bicycle wheel'])assert(labels.has(tag))
 const sources=photos.map(([slug,openID,id,user,author,title,masks])=>{
   const authorPage='https://www.flickr.com/photos/'+user+'/'+id
   const row=ids.find(line=>line.startsWith(openID+',validation,'))
   assert(row.includes(authorPage+','+by2+',')&&row.includes(author)&&row.includes(title),slug)
   const publicHTML=get('author-'+id+'.html',authorPage+'/').toString('utf8').replace(/<script\b[^>]*>[\s\S]*?<\/script>/gi,'')
   assert(publicHTML.includes('By: '+author)||publicHTML.replace(/<[^>]+>/g,' ').replace(/\s+/g,' ').includes('By: '+author))
   assert(publicHTML.includes(title))
   const license=publicHTML.match(/<a [^>]*class="license-text"[^>]*>/i)?.[0]
   assert(license?.includes('rel="license ')&&license.includes('href="'+by2+'deed.en"'),slug)
   const url=publicHTML.match(/<meta property="og:image" content="(https:\/\/live\.staticflickr\.com\/\d+\/\d+_[a-z0-9]+_b\.jpg)"/)?.[1]
   assert(url&&url.includes('/'+id+'_')&&row.includes(url.split('/').at(-1).replace('_b.jpg','_z.jpg')),slug)
   const image=get(id+'.jpg',url)
   const instance=rels.filter(line=>line.startsWith(openID+',/m/04yx4,/m/0199g,')&&line.endsWith(',on')).map(x=>x.split(',').slice(3,11).map(Number))
     .sort((a,b)=>(b[5]-b[4])-(a[5]-a[4]))[0]
   assert(instance)
   const wheels=masks.map(box=>{
     const mask=openID+'_m01bqk0_'+box+'.png'
     const row=segs.find(x=>x.startsWith(mask+',')).split(',')
     assert(row[2]==='/m/01bqk0')
     const zip='mask-'+openID[0]+'.zip'
     const bytes=Buffer.from(unzipSync(get(zip,files[zip]),{filter:p=>p.name===mask})[mask])
     const {width,height}=PNG.sync.read(bytes)
     fs.writeFileSync('out/annotations/'+mask,bytes)
     return {filename:mask,source:files[zip],sha256:digest(bytes),width,height,box:row.slice(4,8).map(Number)}
   })
   const source={slug,id,openID,title,author,profile:'https://www.flickr.com/people/'+user+'/',page:authorPage+'/',license:by2,
     checkedUTC:'2026-12-28',record:'Open Images row and photographer license link agree',publicLicense:license.match(/href="([^"]*)"/)[1],
     derivativeURL:url,imageSha256:digest(image),label:'Man on Bicycle',labelIDs:['/m/04yx4','on','/m/0199g'],
     boxOrder:'normalized left, right, top, bottom',personBox:instance.slice(0,4),bikeBox:instance.slice(4),wheels}
   return source
 })
 get('pose.onnx',files['pose.onnx']);get('Teacher-LICENSE.txt',files['Teacher-LICENSE.txt'])
 fs.copyFileSync('cache/Teacher-LICENSE.txt','out/annotations/Teacher-LICENSE.txt')
 const provenance={purpose:'Four-photo offline feasibility and evaluation only',photos:sources,
   changes:'One scene crop per source, color quantization, superpixel abstraction, stylized geometry and pose transfer. No endorsement is implied.',
   annotations:{author:'Google LLC',license:by4,source:B+'web/factsfigures_v7.html',documentation:B+'web/download_v7.html',changes:'Filtered relation pairs, box coordinates, wheel masks and attribution.'},
   model:{authors:'OpenCV Zoo / MediaPipe',url:files['pose.onnx'],license:g+'LICENSE',documentation:g+'README.md',sha256:teacherSha},
   method:'https://gfx.cs.princeton.edu/pubs/Gerstner_2012_PIA/',files}
 write('out/rights.json',provenance)
 console.log('Four CC BY 2.0 photos, four Google CC BY 4.0 wheel masks and pinned Apache-2.0 pose model verified.')
 return sources
}
if(fileURLToPath(import.meta.url)===process.argv[1])prepare()
