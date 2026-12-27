import {Bytes} from '../../glyph/binary.mjs'

export function directory(bytes){
 const buf=Buffer.from(bytes),tables={}
 for(let i=0;i<buf.readUInt16BE(4);i++){
    const a=12+16*i,key=buf.toString('ascii',a,a+4),off=buf.readUInt32BE(a+8)
    tables[key]=buf.subarray(off,off+buf.readUInt32BE(a+12))
 }
 tables.head.writeUInt32BE(0,8)
 return tables
}
export function creditTable(name,data){
 const n=name.readUInt16BE(2),base=name.readUInt16BE(4)
 const prev=[]
 for(let i=0;i<n;i++){
    const a=6+i*12,st=base+name.readUInt16BE(a+10)
    prev.push([name.readUInt16BE(a+6),name.subarray(st,st+name.readUInt16BE(a+8))])
 }
 for(const [id,str] of data)prev.push([id,Buffer.from(str,'utf16le').swap16()])
 const b=new Bytes().words([0,prev.length,6+12*prev.length]),raw=new Bytes()
 for(const [id,txt] of prev.sort((a,b)=>a[0]-b[0])){
    b.words([3,1,0x409,id,txt.length,raw.length]);raw.blob(txt)
 }
 return b.blob(raw.finish()).finish()
}
