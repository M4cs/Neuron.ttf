// Small geometric audits only. This script never trains, infers, or opens a TTF.
// Draw a fresh registration sheet from the authored arrays and the training subset.
import fs from 'node:fs'
import {PNG} from 'pngjs'
import {fileURLToPath} from 'node:url'
import assert from 'node:assert/strict'
import {sprites} from './pixels.mjs'
import './vehicles.mjs'
import {mounts} from './mounts.mjs'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
fs.mkdirSync('out',{recursive:true})
const records=JSON.parse(fs.readFileSync('../../atelier/observations.json','utf8')).filter(q=>q.split==='train'&&q.pose==='seated')
assert(records.length===12&&records.every(q=>!['toad','bear','pig','panda'].includes(q.actor)))
function actor(row){
 assert(row.split==='train')
 const b=Buffer.from(row.rgba,'base64')
 return (x,y)=>{
   if(x<0||x>=84||y<0||y>=84)return null
   const p=(x+84*y)*4
   return b[p+3]<126?null:[b[p],b[p+1],b[p+2]]
 }
}
function object(ref){
 const [,p,encoded]=ref.shape,b=Buffer.from(encoded,'base64')
 return (x,y)=>x>=0&&x<84&&y>=0&&y<84?p[b[y*84+x]-1]:null
}
function figure(pp,w,h,source,box){
 const [x,y,s]=box
 return (i,j)=>source(Math.floor(42+((i+.5)*1000/w-x)*1.5*84/(.873*s)),Math.floor(42+((j+.5)*1000/h-y)*84/(.873*s)))
}
function board(cols,width,height,unit){
 const im=new PNG({width:cols*width*unit,height:height*unit*sprites.length})
 function sample(which,method){
   let col=which%cols,row=Math.floor(which/cols)
   for(let v=0;v<height;v++)for(let u=0;u<width;u++){
     const c=method(u,v)||(((u>>3)+(v>>3))%2?[193,173,157]:[205,186,166])
     for(let j=0;j<unit;j++)for(let i=0;i<unit;i++){
      const at=((row*height*unit+v*unit+j)*im.width+(col*width+u)*unit+i)*4
      im.data[at]=c[0];im.data[at+1]=c[1];im.data[at+2]=c[2];im.data[at+3]=255
     }
   }
 }
 function write(name){fs.writeFileSync('out/'+name+'.png',PNG.sync.write(im))}
 return {sample,write}
}
const single=board(1,84,54,8)
const full=board(4,144,96,3)
const small=board(4,72,48,4)
for(let i=0;i<sprites.length;i++){
 const ride=sprites[i],m=mounts.find(v=>v.name===ride.name)
 const art=object(ride)
 single.sample(i,(x,y)=>art(x,y+15))
 for(const [j,row] of records.slice(0,4).entries()){
   for(const [w,h,output] of [[144,96,full],[72,48,small]]){
     const layers=[figure(0,w,h,actor(row),m.a),figure(0,w,h,art,m.b)]
     output.sample(4*i+j,(x,y)=>layers[m.order[0]](x,y)||layers[m.order[1]](x,y))
   }
 }
 console.log(m.name,'actor',m.a,'vehicle',m.b,'order',m.order,'hands',m.far,m.near,'hip',m.hip)
}
console.log('Training-only preview order',records.slice(0,4).map(t=>t.actor))
single.write('vehicles');full.write('mounts-144');small.write('mounts-72')
