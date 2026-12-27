// GSUB ContextSubst 2. The first glyph encodes both a fine-grained
// random state and its coarse sampling bin. Select one child lookup
// in a single class search, leaving the fine-grained value intact.
import {Bytes,invariant} from '../../glyph/binary.mjs'
export function classify(l,alphabet,children,delta=1){
 const b=new Bytes(),n=children.length,start=alphabet[0],size=alphabet.length
 invariant(n<=size&&alphabet.at(-1)===start+size-1,'A class range must be contiguous')
 b.u16(2)
 const cov=b.ref16(),cls=b.ref16()
 b.u16(n+1).u16(0)
 const refs=children.map(()=>b.ref16())
 children.forEach((id,i)=>{
    b.set16(refs[i],b.length)
    b.words([1,4,delta+1,1]).zero(delta*2).words([delta,id])
 })
 b.set16(cls,b.length).words([2,n])
 const cut=i=>start+Math.ceil(size*i/n)
 for(let i=0;i<n;i++)b.words([cut(i),cut(i+1)-1,i+1])
 b.set16(cov,b.length).words([2,1,start,start+size-1,0])
 return l.add(5,[b.finish()])
}
