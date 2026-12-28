import {createRequire} from 'node:module'
import fs from 'node:fs'
import sharp from 'sharp'
import {digest,teacherSha,json,write} from './sources.mjs'
import assert from 'node:assert/strict'
const require=createRequire(new URL('./cache/package.json',import.meta.url))
const ort=require('onnxruntime-web')
ort.env.wasm.numThreads=1
const bytes=fs.readFileSync('cache/pose.onnx')
assert.equal(digest(bytes),teacherSha)
const session=await ort.InferenceSession.create(bytes,{executionProviders:['wasm']})
const sigmoid=x=>1/(1+Math.exp(-x))
const results=[]
const nx=256
for(const source of json('out/rights.json').photos){
 const image=fs.readFileSync('cache/'+source.id+'.jpg')
 assert.equal(digest(image),source.imageSha256)
 const {width,height}=await sharp(image).metadata()
 const [zx,Zx,zy,Zy]=source.personBox
 const x=(zx+Zx)*width/2,y=(zy+Zy)*height/2
 const size=Math.round(Math.max((Zx-zx)*width,(Zy-zy)*height)*1.32)
 const left=Math.round(x-size/2),top=Math.round(y-size/2)
 const input=await sharp(image).extend({left:size,right:size,top:size,bottom:size,background:'#000000'}).png().toBuffer()
 const crop=await sharp(input).extract({left:left+size,top:top+size,width:size,height:size}).resize(nx,nx).removeAlpha().raw().toBuffer()
 const data=Float32Array.from(crop,q=>q/255)
 const result=await session.run({input_1:new ort.Tensor('float32',data,[1,nx,nx,3])})
 const landmarks=result.Identity.data,conf=result.Identity_1.data[0],mask=result.Identity_2.data
 const parts=Array.from({length:33},(_,k)=>{
   const [a,b,z,v,o]=landmarks.slice(5*k,5*k+5)
   return [left+a*size/nx,top+b*size/nx,z*size/nx,sigmoid(v),sigmoid(o)].map(q=>+q.toFixed(3))
 })
 const coverage=new Uint8Array(192*128)
 const f=Math.floor(Math.min(width/3,height/2))
 const bounds={left:Math.floor((width-3*f)/2),top:Math.floor((height-2*f)/2),width:3*f,height:2*f}
 for(let j=0;j<128;j++)for(let i=0;i<192;i++){
   const u=Math.floor((bounds.left+(i+.5)*bounds.width/192-left)*nx/size),v=Math.floor((bounds.top+(j+.5)*bounds.height/128-top)*nx/size)
   if(u>=0&&u<nx&&v>=0&&v<nx)coverage[j*192+i]=Math.round(255*sigmoid(mask[nx*v+u]))
 }
 const file='out/annotations/'+source.slug+'-person.u8'
 fs.writeFileSync(file,coverage)
 const record={slug:source.slug,confidence:conf,width,height,bounds,boxCrop:[left,top,size],landmarks:parts,mask:file,maskDigest:digest(coverage)}
 results.push(record)
 console.log(source.slug,+conf.toFixed(4),parts.slice(11,17).map(p=>p.slice(0,2).map(Math.round).join(',')),parts.slice(23,29).map(p=>p.slice(0,2).map(Math.round).join(',')))
}
write('out/annotations/teacher.json',{sha256:teacherSha,execution:'CPU / ONNX Runtime 1.22.0 WebAssembly, one thread, Open Images person box +32% square, RGB 0–1, no manual pose input',columns:['source x','source y','relative z in crop pixels','visibility','presence'],records:results})
await session.release()
