// Compact reconstruction. Input symbols are already learned codebook IDs.
// Glyph layout after final GSUB: [tileX,tileY,cell0,...,cellN-1] per block.
// No screen coordinates or glyph selection are calculated outside the TTF.
import {Bytes,range,invariant} from '../../glyph/binary.mjs'
import {tileCounter, fanout} from '../engine/address.mjs'
import {Layout} from '../engine/layout.mjs'

export function compact(c,{pigments:prepared,book=c.decoder,bank=256}={}){
 const {f,l,B,w,h,W,H,symbols,alloc,expand,run,palette}=c
 invariant(B*B+2<=64,'Split the block into short strips before positioning')
 invariant(W%B===0 && H%B===0 && book.length===symbols.length*B*B,'Invalid VQ geometry')
 const square=prepared?null:f.allocate([[0,0,1,1]])
 const pigments=prepared??palette.map(rgb=>{
   const color='#'+Buffer.from(rgb).toString('hex'),id=f.allocate([[0,0,1,1]])
   if(!f.palette.has(color))f.palette.set(color,f.palette.size)
   f.images.push([id,[[square,f.palette.get(color)]]])
   return id
 })
 const first=pigments[0],last=pigments.at(-1)
 invariant(last===first+pigments.length-1,'Pigments must be contiguous')
 const xs=alloc(w),ys=alloc(h),local=range(B*B)
 const next=ids=>ids.map(id=>l.single(new Map([[ids[0],id]])))
 // The row counter increments only on the first tile after wrapping x.
 expand(symbols.map(g=>[g,[xs[0],ys[0],g]]),4000)
 run(tileCounter(l,xs,next(xs)))
 run(tileCounter(l,ys,next(ys),xs[0]))
 expand(symbols.map((g,i)=>[g,local.map(k=>{
    const ink=pigments[book[i*local.length+k]]
    invariant(ink!==undefined,'Palette index outside decoder')
    return ink
 })]),Math.floor(64000/(4+2*local.length)))
 const p=new Layout()
 function single(axis,value){
   // Partition large ink alphabets by palette page. Keeping coverage ranges
   // small avoids an unbalanced size-to-range ratio in large GPOS tables.
   const paged=pigments.length>4096?bank:65535
   const bytes=new Bytes().words([1,8,axis,value,2,Math.ceil(pigments.length/paged)])
   for(let i=first;i<=last;i+=paged)bytes.words([i,Math.min(last,i+paged-1),i-first])
   return p.add(1,[bytes.finish()])
 }
 function axis(ids,off,n,sign,coordinate) {
   const displacement=range(n).map(i=>single(sign===1?1:2,sign*i*f.scale))
   const rows=ids.map((_,i)=>local.map(k=>displacement[B*i+coordinate(k)]))
   // ContextPos 2 and ContextSubst 2 use the exact same binary fields.
   const index=fanout(p,ids[0],local.map(k=>k+off),rows)
   p.items[index].type=7
   p.run(index)
 }
 axis(xs,2,W,1,k=>k%B)
 axis(ys,1,H,-1,k=>Math.floor(k/B))
 const gpos=p.build('kern',true)
 return {gpos,info:{xs,ys,pigments,square,em:f.em,end:f.end,positionLookups:p.items.length,
    positionPasses:p.main.length,positionParts:p.items.reduce((n,e)=>n+e.parts.length,0)}}
}
