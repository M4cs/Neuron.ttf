// Private numerical research boards, no inference or UI.
import fs from 'node:fs'
import {crc32,deflateSync} from 'node:zlib'
import assert from 'node:assert/strict'
const child=process.argv[2]
assert(/^[a-z][a-z0-9_-]{1,40}$/.test(child))
const base='E:/Glyphs/Neuron-Research/vista/refine/'+child
const glyphs={
 A:[14,17,17,31,17,17,17],B:[30,17,17,30,17,17,30],C:[15,16,16,16,16,16,15],D:[30,17,17,17,17,17,30],
 E:[31,16,16,30,16,16,31],F:[31,16,16,30,16,16,16],G:[15,16,16,23,17,17,15],H:[17,17,17,31,17,17,17],
 I:[31,4,4,4,4,4,31],J:[7,2,2,2,2,18,12],K:[17,18,20,24,20,18,17],L:[16,16,16,16,16,16,31],
 M:[17,27,21,21,17,17,17],N:[17,25,25,21,19,19,17],O:[14,17,17,17,17,17,14],P:[30,17,17,30,16,16,16],
 Q:[14,17,17,17,21,18,13],R:[30,17,17,30,20,18,17],S:[15,16,16,14,1,1,30],T:[31,4,4,4,4,4,4],
 U:[17,17,17,17,17,17,14],V:[17,17,17,17,17,10,4],W:[17,17,17,21,21,27,17],X:[17,17,10,4,10,17,17],
 Y:[17,17,17,10,4,4,4],Z:[31,1,2,4,8,16,31],
 0:[14,17,19,21,25,17,14],1:[4,12,4,4,4,4,14],2:[14,17,1,6,8,16,31],3:[30,1,1,14,1,1,30],
 4:[2,6,10,18,31,2,2],5:[31,16,16,30,1,1,30],6:[14,16,16,30,17,17,14],7:[31,1,2,4,8,8,8],
 8:[14,17,17,14,17,17,14],9:[14,17,17,15,1,1,14],
 ' ':[0,0,0,0,0,0,0],'.':[0,0,0,0,0,12,12],'/':[1,1,2,4,8,16,16],'-':[0,0,0,31,0,0,0]
}
const u32=v=>{const b=Buffer.alloc(4);b.writeUInt32BE(v);return b}
const chunk=(sig,b)=>{const a=Buffer.concat([Buffer.from(sig),b]);return Buffer.concat([u32(b.length),a,u32(crc32(a))])}

function proof({name,title,subtitle,cols,rows,pix,scale=2,labels=null}){
 assert(/^[a-zA-Z0-9_-]+$/.test(name))
 const raw=Buffer.from(pix,'base64'),width=96,height=64
 const margin=24,left=158,top=106,step=width*scale+10,down=height*scale+(labels?31:10),w=left+step*cols.length+margin-10,h=top+down*rows.length+margin
 assert.equal(raw.length,width*height*3*rows.length*cols.length)
 const buffer=Buffer.alloc((w*3+1)*h)
 const paper=[246,244,234],line=[34,36,39],accent=[172,65,29],sub=[68,77,85]
 function box(x,y,u,v,c){
   for(let j=y;j<y+v;j++)for(let i=x;i<x+u;i++){
     const at=j*(3*w+1)+3*i+1
     buffer[at]=c[0];buffer[at+1]=c[1];buffer[at+2]=c[2]
   }
 }
 function label(x,y,str,c,sz=2){
   for(const ch of str.toUpperCase()){
     (glyphs[ch]??glyphs[" "]).forEach((r,j)=>{for(let i=0;i<5;i++)if(r&(16>>i))box(x+i*sz,y+j*sz,sz,sz,c)})
     x+=6*sz
   }
 }
 box(0,0,w,h,paper)
 label(margin,margin,title,line)
 label(margin,margin+27,subtitle,sub,1)
 label(margin,top-23,'OFFLINE',accent)
 for(const [i,txt] of cols.entries())label(left+step*i,top-23,txt,line,txt.length*12<step?2:1)
 for(const [r,s] of rows.entries()){
   label(margin,top+down*r+height*scale/2-7,s,line,s.length<=10?2:1)
   for(let i=0;i<cols.length;i++){
     const x=left+step*i,y=top+down*r,n=r*cols.length+i
     if(labels)label(x,y+height*scale+7,labels[n],sub,1)
     for(let j=0;j<height;j++)for(let k=0;k<width;k++){
       const o=((n*height+j)*width+k)*3
       box(x+k*scale,y+j*scale,scale,scale,[raw[o],raw[o+1],raw[o+2]])
     }
   }
 }
 const hdr=Buffer.concat([u32(w),u32(h),Buffer.from([8,2,0,0,0])])
 fs.writeFileSync(base+'/'+name+'.png',Buffer.concat([Buffer.from('89504e470d0a1a0a','hex'),chunk('IHDR',hdr),chunk('IDAT',deflateSync(buffer)),chunk('IEND',Buffer.alloc(0))]))
}
const boards=JSON.parse(fs.readFileSync(0,'utf8'))
for(const q of boards)proof(q)
