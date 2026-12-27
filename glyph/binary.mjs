// Big-endian writer with forward references and bounded, checked OpenType offsets.
export function invariant(test, message) {
 if(!test) throw new Error(message)
}
export class Bytes {
 constructor(capacity=256){this.data=new Uint8Array(capacity);this.length=0}
 need(n){if(this.length+n<=this.data.length)return
    const a=new Uint8Array(Math.max(this.data.length*2,this.length+n+256));a.set(this.data);this.data=a
 }
 u8(v){this.need(1);this.data[this.length++]=v;return this}
 u16(v){this.need(2);this.data[this.length++]=v>>>8;this.data[this.length++]=v;return this}
 u32(v){return this.u16(v>>>16).u16(v)}
 tag(s){for(let i=0;i<s.length;i++)this.u8(s.charCodeAt(i));return this}
 words(a){for(const n of a)this.u16(n);return this}
 blob(a){this.need(a.length);this.data.set(a,this.length);this.length+=a.length;return this}
 zero(n){this.need(n);this.data.fill(0,this.length,this.length+n);this.length+=n;return this}
 align(n=4){while(this.length%n)this.u8(0);return this}
 ref16(){const p=this.length;this.u16(0);return p}
 ref32(){const p=this.length;this.u32(0);return p}
 set16(p,value,message='A table offset exceeds 65535. Split the table or reduce its size.'){
    invariant(Number.isInteger(value) && value>=0 && value<=65535,message)
    this.data[p]=value>>>8;this.data[p+1]=value;return this
 }
 set32(p,v){this.set16(p,v>>>16);this.set16(p+2,v&65535);return this}
 finish(){return this.data.slice(0,this.length)}
}
export function range(n,start=0){return Array.from({length:n},(_,i)=>i+start)}
export function checksum(bytes){
 let value=0
 for(let i=0;i<bytes.length;i+=4)value=(value+((bytes[i]<<24)|(bytes[i+1]<<16)|(bytes[i+2]<<8)|bytes[i+3]))>>>0
 return value
}
export function sfnt(tables){
 const tags=Object.keys(tables).sort()
 const b=new Bytes(),p=Math.floor(Math.log2(tags.length)),m=(1<<p)*16
 b.u32(0x10000).u16(tags.length).u16(m).u16(p).u16(tags.length*16-m)
 let off=12+16*tags.length,head
 for(const tag of tags){
    const table=tables[tag]
    if(tag==='head')head=off
    b.tag(tag).u32(checksum(table)).u32(off).u32(table.length)
    off+=Math.ceil(table.length/4)*4
 }
 for(const tag of tags)b.blob(tables[tag]).align()
 b.set32(head+8,(0xb1b0afba-checksum(b.data.subarray(0,b.length)))>>>0)
 return b.finish()
}
