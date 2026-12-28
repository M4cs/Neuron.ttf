// Reuse typed slots across foreground pages. Poses and landscapes donate
// indices exclusively inside GSUB. The color symbols are blank working
// registers during selection and are consumed before posterior inference.
import {stencils} from './stencil.mjs'
import {range,invariant} from '../../glyph/binary.mjs'
import {scatter,typedSingles} from '../engine/columns.mjs'
import {tileCounter} from '../engine/address.mjs'
import {lig,reverse,table} from '../type.mjs'

export function paged(c,meta,u16,{header,a0,b0,pending}){
 const {l,f,run,drop,alloc,expand,symbols}=c
 const {A,W,R,w,h,mix,boundaryRows:pool}=meta
 const N=w*h,span=meta.pages
 const pages=Math.ceil(A/span)
 const fields=u16('actors.u16'),worlds=u16('worlds.u16')
 const route=u16('route.u16'),joint=u16('fusion.u16')
 invariant(A*N===fields.length&&W*N===worlds.length&&route.length===R&&joint.length===mix*pool,'Wrong field length')
 invariant(pool>0&&pool<=span&&W<=span&&pages>0&&(meta.dense||A+W<=symbols.length),'Need more control capacity')
 const [worldCopy,wall,head]=alloc(3)
 const copies=alloc(pages),addr=alloc(N),back=alloc(N)
 const fore=range(pages).map(()=>alloc(N))
 const scratch=c.pagedScratch??symbols.slice(0,A+W),actors=scratch.slice(0,A),skies=scratch.slice(A)
 invariant(scratch.at(-1)===scratch[0]+A+W-1,'Noncontiguous selector registers')
 // Once header has donated its two selectors, no header survives.
 // Dense experiments reuse its IDs for later, disjoint alphabets.
 const priors=meta.dense?header.slice(0,R):alloc(R)
 const local=meta.dense?header.slice(R,R+mix+1):alloc(mix+1)
 const free=meta.dense?header.slice(R+mix+1):null
 invariant(priors.length===R&&local.length===mix+1,'Insufficient workspace')
 // An already resolved transparent patch cannot be interpreted as a
 // fusion request by a second head/hand lookup in the same typed slot.
 const edgeKeys=meta.dense?alloc(mix):local.slice(1)
 const x=alloc(w),y=alloc(h),steps=ids=>ids.map(g=>l.single(new Map([[ids[0],g]])))
 expand(pending.map(g=>[g,[x[0],y[0],g]]))
 run(tileCounter(l,x,steps(x)))
 run(tileCounter(l,y,steps(y),x[0]))
 run(lig(l,addr.map((g,i)=>[[x[i%w],y[Math.floor(i/w)]],g])))
 const mark=c.stamps?stencils(c,meta,{addr,back,priors,local,span,free}):null
 const role=meta.composition.stencil?.handling
 const stride=role?9:mark?8:5
 expand(addr.map((g,i)=>[g,[...(mark?mark.start:[]),copies[0],worldCopy,back[i],fore[0][i],...(mark?[g]:[]),...(role?[back[i]]:[])]]),1700)
 if(pages>1){
   const groups=[]
   for(let k=1;k<pages;k++){
      const source=a0.slice(k*span,(k+1)*span)
      const change=l.single(new Map([[copies[0],copies[k]]]))
      const a=table(l,fore[0][0],fore[k])
      // Mark the first tile from the header, then each tile from its
      // left neighbor. This walk also carries across scanline borders.
      for(const before of [[source,b0,...(mark?mark.start:[])],[copies[k],worldCopy,back,fore[k],...(mark?[addr]:[]),...(role?[back]:[]),pending,...(mark?mark.start:[])]]){
         groups.push(l.rule([copies[0],worldCopy,back,fore[0]],[[0,change],[3,a]],before))
      }
   }
   run(l.add(6,groups))
 }
 const rows=range(Math.max(Math.min(A,span),W,pool)).map(i=>{
    const row=[]
    if(mark)mark.tag(i,row)
    if(i<pool)row.push([edgeKeys[0],Array.from(joint.subarray(i*mix,(i+1)*mix),k=>priors[k])])
    if(i<W)row.push([worldCopy,[skies[i]]],[back[0],Array.from(worlds.subarray(i*N,(i+1)*N),k=>priors[k])])
    for(let j=i,k=0;j<A;j+=span,k++){
       row.push([copies[k],[actors[j]]])
       const a=fields.subarray(j*N,(j+1)*N)
       const add=(u,v)=>row.push([fore[k][u],Array.from(a.subarray(u,v),id=>id<R?priors[id]:local[id-R])])
       let first=0
       for(let t=0;t<N;){
          if(a[t]!==R){t++;continue}
          let end=t+1
          while(end<N&&a[end]===R)end++
          if(end-t>3||end===N||!t){
             if(t>first)add(first,t)
             first=end
          }
          t=end
       }
       if(first<N)add(first,N)
    }
    return row
 })
 const slots=typedSingles(l,rows),acol=actors.map((_,i)=>slots[i%span]),wcol=slots.slice(0,W)
 for(const [family,rows] of [[a0,acol],[b0,wcol]])
    run(l.chain([family],[[0,scatter(l,family[0],rows,mark?4:2)]]))
 if(mark)mark.propagate(4)
 drop(header)
 if(mark)mark.propagate(stride)
 for(const [family,rows] of [[actors,acol],[skies,wcol]])
    run(l.chain([family],[[0,scatter(l,family[0],rows,stride)]]))
 // Fetch both distributions while the address still identifies the row.
 run(scatter(l,actors[0],acol,3))
 if(mark)run(scatter(l,actors[0],acol,4))
 run(table(l,fore[0][0],range(pages*N).map(()=>local[0])))
 if(role){
    // Address the extra foreground with a second copy of the location.
    // The new actor columns are disjoint from the world columns.
    invariant(role.first%span>=W&&Math.floor(role.first/span)===Math.floor((A-1)/span),'Hand and world addresses collide')
    run(scatter(l,actors[role.first],acol.slice(role.first),5))
    run(l.add(8,[reverse(l,back,back.map(()=>local[0]),[],[pending])]))
 }
 if(mark)mark.finish({actors,skies,pending})
 const start=back.filter((_,i)=>i%w===0)
 run(l.add(8,[reverse(l,actors,actors.map(()=>head),[],[skies,start])]))
 run(scatter(l,skies[0],wcol,1))
 drop(scratch)
 if(c.tints&&!role)paintForeground(c,meta,{head,priors,local,pending})
 // A prior followed by an opaque or mixed foreground is a background.
 // A foreground prior is followed by a pending draw. Disjoint types let
 // both roles share the same R glyphs without changing the posterior.
 const bins=scratch.slice(0,pool)
 const swap=Array.from(route,k=>bins[k])
 run(l.add(8,[reverse(l,priors,swap,[],[[...priors,...local.slice(1)]])]))
 drop([local[0]])
 if(meta.dense)run(table(l,local[1],edgeKeys))
 run(scatter(l,bins[0],slots.slice(0,pool),1))
 drop(bins)
 expand([[head,[priors[0],wall]]])
 return {priors,wall}
}

function paintForeground(c,meta,{head,priors,local,pending}){
 const {l,f,tints,run,expand,drop}=c
 const slot=f.allocate(),ink=[...priors,...local]
 // Shape order at this point: optional tint then [row? ground ink draw]*.
 // Spread one conditioning digit without changing rows or posterior timing.
 expand(pending.map(g=>[g,[g,slot]]))
 const carry=[],paint=[]
 for(const [i,g] of tints.entries()){
    const send=l.single(new Map([[slot,g]]))
    const bytes=Buffer.from(meta.composition.dyes[i],'base64')
    const ids=new Uint16Array(bytes.buffer,bytes.byteOffset,bytes.length/2)
    invariant(ids.length===ink.length,'Unknown pigment transfer')
    const dst=Array.from(ids,x=>ink[x])
    for(const prefix of [[[g], [head]],[[g]]]){
       carry.push(l.rule([[slot]],[[0,send]],[...prefix,priors,ink,pending]))
       paint.push(reverse(l,ink,dst,[...prefix,priors]))
    }
 }
 run(l.add(6,carry))
 run(l.add(8,paint))
 drop([slot,...tints])
}
