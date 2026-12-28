import fs from 'node:fs'
import {deflateSync} from 'node:zlib'
import {createHash} from 'node:crypto'
import {actions,designs,colors,parts,order,layers,rig} from './index.mjs'
const root=k=>new URL(k,import.meta.url),rows=[]
const f=fs.openSync(root('layers.bin'),'w')
let start=0
for(const action of actions)for(const design of designs)for(let gesture=0;gesture<8;gesture++)for(const color of colors){
 const q={action,design,gesture,color}
 const b=rig(q),p=layers(q)
 const names=order.filter(k=>p[k].parts.some(v=>v))
 const blob=deflateSync(Buffer.concat(names.flatMap(k=>[p[k].idx,p[k].parts])),{level:2})
 rows.push({...q,anchors:b.anchors,split:b.split,pose:b.pose,object:b.object,vehicle:b.vehicle,start,size:blob.length,names})
 fs.writeSync(f,blob);start+=blob.length
}
fs.closeSync(f)
const sha=createHash('sha256').update(fs.readFileSync(root('layers.bin'))).digest('hex')
fs.writeFileSync(root('layers.json'),JSON.stringify({actions,designs,colors,parts,order,rows,sha})+'\n')
console.log(rows.length,start,sha)
