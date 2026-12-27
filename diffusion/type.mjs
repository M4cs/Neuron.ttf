// Small OpenType primitives shared by the compiler and the prompt reader.
import {Bytes,invariant,range} from '../glyph/binary.mjs'

// SingleSubst 2 on one contiguous range.
export function table(l,first,values){
 const n=values.length
 invariant(n>0&&n<32752,'Single-substitution table too long')
 const b=new Bytes()
 b.words([2,6+2*n,n,...values,2,1,first,first+n-1,0])
 return l.add(1,[b.finish()])
}
// Ligature substitutions. Split before any 16-bit local offset overflows.
export function lig(l,pairs){
 const rows=new Map()
 for(const [[id,...tail],out] of pairs){
    if(!rows.has(id))rows.set(id,[])
    rows.get(id).push([tail,out])
 }
 const parts=[]
 const keys=[...rows.keys()].sort((a,b)=>a-b)
 for(let i=0;i<keys.length;){
   let bytes=10
   const ids=[]
   do{
      const id=keys[i],list=rows.get(id)
      const cost=6+list.reduce((s,[xs])=>s+6+xs.length*2,0)
      invariant(cost<64500,'Too many ligatures with the same initial glyph')
      if(bytes+cost>65000)break
      bytes+=cost
      ids.push(id);i++
   }while(i<keys.length)
   const b=new Bytes()
   b.words([1,0,ids.length])
   const refs=ids.map(()=>b.ref16())
   ids.forEach((id,i)=>{
      const group=rows.get(id).sort((a,b)=>b[0].length-a[0].length)
      const start=b.length
      b.set16(refs[i],start)
      b.u16(group.length)
      const r=group.map(()=>b.ref16())
      group.forEach(([tail,out],j)=>{
         b.set16(r[j],b.length-start)
         b.words([out,1+tail.length,...tail])
      })
   })
   b.set16(2,b.length).words([1,ids.length,...ids])
   parts.push(b.finish())
 }
 return l.add(4,parts)
}
// ContextSubst 2. Each distinct value of the first glyph selects a
// single substitution to apply to the glyph a few slots to its right.
export function dispatch(l,first,ids,delta=1){
 const b=new Bytes(),n=ids.length
 b.u16(2)
 const cov=b.ref16(),cls=b.ref16()
 b.u16(n+1).u16(0)
 const refs=ids.map(()=>b.ref16())
 ids.forEach((id,i)=>{
   b.set16(refs[i],b.length)
   b.words([1,4,delta+1,1]).zero(delta*2).words([delta,id])
 })
 b.set16(cls,b.length).words([1,first,n]).words(range(n,1))
 b.set16(cov,b.length).words([2,1,first,first+n-1,0])
 return l.add(5,[b.finish()])
}
// FeatureVariations substitutes alternate rlig lookup lists. A shorter
// list stops at an earlier reverse step. Nothing is cached as a picture.
export function axis(l,f,prefix,stages,suffix){
 const n=stages.length
 f.playhead=n
 const raw=l.build()
 const v=new Bytes().words([1,0]).u32(n)
 const refs=range(n).map(()=>[v.ref32(),v.ref32()])
 const start=i=>Math.max(-16384,Math.round((i-.5-n)*16384/n))
 for(let i=0;i<n;i++){
    const [condition,sub]=refs[i]
    v.set32(condition,v.length)
    v.u16(1).u32(6).words([1,0,start(i),start(i+1)-1])
    v.set32(sub,v.length)
    v.words([1,0,1,0]).u32(12)
    const ops=[...prefix,...stages.slice(0,i).flat(),...suffix]
    v.words([0,ops.length,...ops])
 }
 const u16=i=>256*raw[i]+raw[i+1]
 return new Bytes().u32(0x10001).words([u16(4)+4,u16(6)+4,u16(8)+4]).u32(raw.length+4)
    .blob(raw.slice(10)).blob(v.finish()).finish()
}
// A collection of fixed, deterministic permutations supplies the noise.
// These are permutations of integers, independent of model and position.
export function permutation(n,seed){
 const p=range(n)
 let x=seed>>>0
 for(let i=n-1;i>0;i--){
    x=(Math.imul(x,1664525)+1013904223)>>>0
    const j=Math.floor((x/4294967296)*(i+1))
    ;[p[i],p[j]]=[p[j],p[i]]
 }
 return p
}


// ReverseChainSingleSubst, OpenType GSUB 8. Match the unchanged
// neighbours, then replace one token in place without a child lookup.
export function reverse(l,inputs,results,before=[],after=[]){
 const b=new Bytes()
 b.u16(1)
 const todo=[[b.ref16(),l.cov(inputs)]]
 for(const side of [[...before].reverse(),after]){
    b.u16(side.length)
    for(const ids of side)todo.push([b.ref16(),l.cov(ids)])
 }
 b.u16(results.length).words(results)
 const pool=new Map()
 for(const [at,c] of todo){
    if(!pool.has(c)){pool.set(c,b.length);b.blob(c)}
    b.set16(at,pool.get(c))
 }
 return b.finish()
}
