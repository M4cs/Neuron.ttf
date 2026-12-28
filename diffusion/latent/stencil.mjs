// Two typed identity carriers travel with each conditional site. Their values
// point into the shared latent distribution bank, never into rendered glyphs.
import {range,invariant} from '../../glyph/binary.mjs'
import {scatter,typedSingles} from '../engine/columns.mjs'
import {reverse,table} from '../type.mjs'
const obj=384,portrait=360
function decode(s){
 const u=Buffer.from(s,'base64')
 return new Uint16Array(u.buffer,u.byteOffset,u.length/2)
}
export function stencils(c,meta,{addr,back,priors,local,span}){
 const {run,drop,l,alloc}=c
 const b=meta.composition.stencil
 const [qs,ps]=c.stamps, size=b.count
 const q=alloc(size),p=alloc(size)
 const points=alloc(obj*2+portrait*3), sleeping=b.night?alloc(portrait*3):null, start=alloc(2)
 const mask=new Map(), page=new Map()
 const ink=[...priors,...local], source=decode(b.object),face=decode(b.portraits),alt=decode(b.alternates)
 invariant(size===p.length&&size===q.length&&source.length===obj*size&&face.length===portrait*size&&alt.length===portrait*2*b.custom.length,'Bad identity matrix')
 for(const [k,v] of Object.entries(b.masks)){
   const id=Number(k),col=id%span,view=decode(v)
   invariant(!mask.has(col)&&view.length===addr.length,'Colliding pose addresses')
   mask.set(col,view);page.set(col,Math.floor(id/span))
 }
 const rows=range(size*2).map(j=>{
    const i=j%size,second=j<size
    const ranges=[[start[second?0:1],[second?q[i]:p[i]]]]
    const add=(offset,codes)=>ranges.push([points[offset],Array.from(codes,k=>ink[k])])
    add(second?0:obj,source.subarray(i*obj,i*obj+obj))
    if(!second){
       const a=b.custom.indexOf(i)
       add(obj*2,face.subarray(i*portrait,(i+1)*portrait))
       for(let j=0;j<2;++j)add(obj*2+(1+j)*portrait,a<0?face.subarray(i*portrait,(i+1)*portrait):alt.subarray((2*a+j)*portrait,(2*a+j+1)*portrait))
    }
    if(!second&&b.night?.[i])ranges.push([sleeping[0],Array.from(decode(b.night[i]),k=>ink[k])])
    return ranges
 })
 const slots=typedSingles(l,rows)
 const pairs=[[q,slots.slice(0,size)],[p,slots.slice(size)]]
 const propagate=delta=>{
    for(const [i,[k,columns]] of pairs.entries()){
       const ids=delta===4?c.stamps[i]:k
       run(l.chain([ids],[[0,scatter(l,ids[0],columns,delta)]]))
    }
    if(delta===4)drop([...qs,...ps])
 }
 const registers=[[...q,start[0]],[...p,start[1]]]
 function tag(i,row){
   // Every pose and relation is stored once. Unused page columns share
   // this lookup too, but receive no identity donor and are dropped.
   if(!mask.has(i))return
   const cells=mask.get(i)
   for(let k=0;k<cells.length;){
      if(!cells[k]){k++;continue}
      let end=k+1
      while(end<cells.length&&cells[end])end++
      row.push([addr[k],Array.from(cells.subarray(k,end),j=>j<=points.length?points[j-1]:sleeping[j-1-points.length])])
      k=end
   }
 }
 function finish(){
   // [secondary,primary,actor,sky,background,base,overlay,pending].
   // Read both optional contributions while each cell still has its type.
   // An inactive address must leave the actor lookup alphabet before
   // querying identity columns. A later page can share the child index.
   const aliased=[...mask.keys()].some(i=>i<size*2)
   const empty=aliased?c.f.allocate():null
   if(aliased)run(table(l,addr[0],addr.map(()=>empty)))
   run(scatter(l,q[0],pairs[0][1],6))
   run(scatter(l,p[0],pairs[1][1],5))
   if(sleeping){
      // Identities with no fitted closed-eye portrait keep their
      // ordinary profile. This affects only active sleep positions.
      run(table(l,sleeping[0],points.slice(2*obj)))
      run(scatter(l,p[0],pairs[1][1],5))
   }
   drop([...start,...p,...q,...(aliased?[empty]:addr),...points])
   const trash=c.f.allocate()
   // Only opacity or a mixed edge can displace a body. Transparent
   // contributions leave the underlying learned distribution untouched.
   run(l.add(8,[reverse(l,[local[0]],[trash],[ink])]))
   run(l.add(8,[reverse(l,ink,ink.map(()=>trash),[back],[[...priors,...local.slice(1)]])]))
   drop([trash])
 }
 return {start,registers,tag,propagate,finish}
}
