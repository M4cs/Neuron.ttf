// PLAY is a continuous design coordinate that selects a discrete count
// of input commands. At its default maximum the count is unlimited.
// Only glyph substitutions change. The outlines stay fixed.
import {Bytes,invariant,range} from './binary.mjs'
export function variationTables(n,glyphs){
 const fvar=new Bytes().words([1,0,16,2,1,20,0,8]).tag('PLAY')
    .u32(0).u32(n*65536).u32(n*65536).words([0,256])
 const off=20+(glyphs+1)*2
 const gvar=new Bytes().words([1,0,1,0]).u32(off).words([glyphs,0]).u32(off).zero(2*(glyphs+1))
 const stat=new Bytes().words([1,2,8,1]).u32(20).u16(0).u32(0).u16(2).tag('PLAY').words([256,0])
 return {fvar:fvar.finish(),gvar:gvar.finish(),STAT:stat.finish()}
}
export function makeClock(font,l,head,n){
 invariant(Number.isInteger(n)&&n>=1&&n<=8192,'PLAY needs 1 to 8192 positions')
 font.playhead=n
 const counters=range(n).map(()=>font.allocate())
 const start=l.single(new Map([[head,counters[0]]]))
 const bits=[]
 for(let bit=1;bit<n;bit*=2){
    // Each active lookup sets one bit of the initial count. A whole
    // run gets only the subset selected for the current variation.
    const offsets=new Map()
    for(let k=0;k<bit&&k+bit<n;k++)offsets.set(counters[k],counters[k+bit])
    bits.push(l.single(offsets))
 }
 const live=[head,...counters.slice(1)]
 const decrement=n===1?null:l.single(new Map(counters.slice(1).map((g,i)=>[g,counters[i]])))
 const reset=()=>l.single(new Map(counters.map(g=>[g,head])))
 l.clock={n,start,bits}
 return {live,decrement,reset}
}
export function variationRecords(layout){
 const {n,start,bits}=layout.clock
 const v=new Bytes().words([1,0]).u32(n)
 const refs=range(n).map(()=>[v.ref32(),v.ref32()])
 const lower=i=>Math.max(-16384,Math.round((i-.5-n)*16384/n))
 const main=layout.main.slice(1)
 for(let i=0;i<n;i++){
    const [condition,sub]=refs[i]
    v.set32(condition,v.length)
    v.u16(1).u32(6).words([1,0,lower(i),lower(i+1)-1])
    v.set32(sub,v.length)
    v.words([1,0,1,0]).u32(12)
    const rows=[layout.main[0],start,...bits.filter((k,b)=>(i>>b)&1),...main]
    v.words([0,rows.length]).words(rows)
 }
 return v.finish()
}
