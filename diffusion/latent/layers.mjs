// Compile a VQ projection into COLR v0. Every row is a learned *local* patch.
// Geometry is shared by its uncolored occupancy mask. It contains no scene.
import {Bytes,range,invariant} from '../../glyph/binary.mjs'
import {tileCounter,fanout} from '../engine/address.mjs'
import {Layout,positionTables} from '../engine/layout.mjs'

export function layers(c,{book=c.decoder}={}) {
 const {f,l,B,w,h,W,H,symbols,alloc,expand,run,palette}=c
 const first=symbols[0],last=symbols.at(-1)
 invariant(last===first+symbols.length-1,'Noncontiguous decoder symbols')
 invariant(W%B===0&&H%B===0&&book.length===symbols.length*B*B,'Invalid codebook')
 if(!f.images.length&&!f.glyphs[f.mask].rects.length)f.palette.clear()
 const ids=palette.map(rgb=>{
   const color='#'+Buffer.from(rgb).toString('hex')
   if(!f.palette.has(color))f.palette.set(color,f.palette.size)
   return f.palette.get(color)
 })
 const masks=new Map()
 const local=range(B*B)
 const xs=alloc(w),ys=alloc(h)
 let count=0
 for(const [i,id] of symbols.entries()){
   const row=new Map()
   for(const k of local){
     const ink=ids[book[i*local.length+k]]
     invariant(ink!==undefined,'Unknown pigment')
     if(!row.has(ink))row.set(ink,[])
     row.get(ink).push(k)
   }
   const entries=[]
   for(const [ink,cells] of row){
     const key=cells.join(',')
     if(!masks.has(key)){
       const rects=[]
       for(const k of cells){
         const x=k%B,y=Math.floor(k/B),prev=rects.at(-1)
         if(prev&&prev[0]+prev[2]===x&&prev[1]===y)prev[2]++
         else rects.push([x,y,1,1])
       }
       masks.set(key,f.allocate(rects))
     }
     entries.push([masks.get(key),ink])
   }
   f.glyphs[id].rects=[[0,0,B,B]]
   f.images.push([id,entries])
   count+=entries.length
 }
 invariant(count<=65535,'Too many codebook color layers')
 const next=ids=>ids.map(id=>l.single(new Map([[ids[0],id]])))
 // Large alphabets must not be covered independently by every position
 // lookup. Two PairPos class tables instead place the middle glyph in
 // [column, patch, row]. The contextual counter owns all coordinates.
 if(c.data.context||c.pair){
   expand(symbols.map(g=>[g,[xs[0],g,ys[0]]]),4000)
   run(tileCounter(l,xs,next(xs)))
   const step=next(ys)
   const parts=ys.flatMap((g,i)=>[
     l.rule([g,xs[0],symbols,ys[0]],[[3,step[(i+1)%h]]]),
     l.rule([g,xs,symbols,ys[0]],[[3,step[i]]])
   ])
   run(l.chain([ys],[[0,l.add(6,parts)]]))
   const mx=new Map(xs.map((g,i)=>[g,i*B*f.scale]))
   const my=new Map(ys.map((g,i)=>[g,-i*B*f.scale]))
   return {gpos:positionTables(symbols,mx,my),info:{xs,ys,symbols,em:f.em,end:f.end,positionLookups:2,
       positionPasses:2,paired:true,layers:count,masks:masks.size,paletteEntries:f.palette.size}}
 }
 expand(symbols.map(g=>[g,[xs[0],ys[0],g]]),4000)
 run(tileCounter(l,xs,next(xs)))
 run(tileCounter(l,ys,next(ys),xs[0]))
 const p=new Layout()
 function axis(ids,sign,off){
   const rows=ids.map((_,i)=>[p.add(1,[new Bytes().words([1,8,sign===1?1:2,sign*i*B*f.scale,2,1,first,last,0]).finish()])])
   const index=fanout(p,ids[0],[off],rows)
   p.items[index].type=7
   p.run(index)
 }
 axis(xs,1,2)
 axis(ys,-1,1)
 const gpos=p.build('kern',true)
 return {gpos,info:{xs,ys,symbols,em:f.em,end:f.end,positionLookups:p.items.length,positionPasses:p.main.length,
   layers:count,masks:masks.size,paletteEntries:f.palette.size}}
}
