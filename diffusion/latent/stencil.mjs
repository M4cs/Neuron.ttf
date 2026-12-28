// Two typed identity carriers travel with each conditional site. Their values
// point into the shared latent distribution bank, never into rendered glyphs.
import {range,invariant} from '../../glyph/binary.mjs'
import {scatter,typedSingles} from '../engine/columns.mjs'
import {reverse,table} from '../type.mjs'
function decode(s){
 const u=Buffer.from(s,'base64')
 return new Uint16Array(u.buffer,u.byteOffset,u.length/2)
}
export function stencils(c,meta,{addr,back,priors,local,span,free}){
 const {run,drop,l,alloc}=c
 const b=meta.composition.stencil
 const cells=(b.scale||1)**2, obj=384*cells,portrait=360*cells
 const [qs,ps]=c.stamps, size=b.count
 const q=alloc(size),p=alloc(size)
 const points=alloc(obj*2+portrait*3), sleeping=b.night?(free?free.slice(0,portrait*3):alloc(portrait*3)):null, start=alloc(2)
 invariant(!b.night||sleeping.length===portrait*3,'Insufficient profile registers')
 const mask=new Map(), page=new Map()
 const ink=[...priors,...local], source=decode(b.object),face=decode(b.portraits),alt=decode(b.alternates)
 invariant(size===p.length&&size===q.length&&source.length===obj*size&&face.length===portrait*size&&alt.length===portrait*2*b.custom.length,'Bad identity matrix')
 for(const [k,v] of Object.entries(b.masks)){
   const id=Number(k),col=id%span,view=decode(v)
   invariant(!mask.has(col)&&view.length===addr.length,'Colliding pose addresses')
   mask.set(col,view);page.set(col,Math.floor(id/span))
 }
 const handling=b.handling
 const width=576
 const tool=handling?free.slice(3*portrait,3*portrait+3*width):null
 const mini=handling?.mini?free.slice(3*portrait+3*width,3*portrait+3*width+144):null
 const thumbnails=mini?decode(handling.mini):null
 if(mini)invariant(mini.length===144&&thumbnails.length===size*144,'Miniature feature bank')
 const tools=handling?decode(handling.tools):null
 const variants=handling?decode(handling.variants):null
 const riding=handling?.riding
 const position=new Map()
 if(handling){
    invariant(tool.length===3*width&&tools.length===size*width&&variants.length===2*width*handling.custom.length,'Incorrect object alphabet')
    for(const [k,s] of Object.entries(handling.masks)){
       const i=Number(k)%span,a=decode(s)
       invariant(mask.has(i)&&!position.has(i)&&a.length===addr.length,'Object attachment address')
       position.set(i,a)
    }
 }
 const rows=range(size*2).map(j=>{
    const i=j%size,second=j<size
    const ranges=[[start[second?0:1],[second?q[i]:p[i]]]]
    const add=(offset,codes)=>ranges.push([points[offset],Array.from(codes,k=>ink[k])])
    add(second?0:obj,source.subarray(i*obj,i*obj+obj))
    if(handling&&second){
       if(mini)ranges.push([mini[0],Array.from(thumbnails.subarray(i*144,i*144+144),k=>ink[k])])
       const v=handling.custom.indexOf(i)
       ranges.push([tool[0],Array.from(tools.subarray(i*width,(i+1)*width),k=>ink[k])])
       if(v>=0)ranges.push([tool[width],Array.from(variants.subarray(v*width*2,(v+1)*width*2),k=>ink[k])])
    }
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
   if(position.has(i)){
      const v=position.get(i)
      for(let k=0;k<v.length;){
         if(!v[k]){k++; continue}
         let end=k+1
         while(end<v.length&&v[end])end++
         row.push([back[k],Array.from(v.subarray(k,end),id=>id<=tool.length?tool[id-1]:points[id-1-tool.length])])
         k=end
      }
   }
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
 function finish({actors,skies,pending}){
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
   const trash=c.f.allocate()
   if(handling){
      // Independent object and head fields may overlap. A transparent
      // item cell exposes the face, and a transparent face exposes the body.
      if(riding){
         // These positions reuse the identity coordinate alphabet after
         // both heads have finished reading it. The mount is under the face.
         const region=points.slice(0,3456),data=decode(riding.fields)
         const poses=[0,1,2].map(j=>Object.keys(riding.layouts).filter(k=>riding.layouts[k]===j).map(k=>actors[k]))
         invariant(data.length===riding.ids.length*3*region.length,'Invalid riding field')
         run(l.add(8,[reverse(l,region,region.map(()=>local[0]),[[...priors,...local.slice(1)]],[pending])]))
         const rules=[]
         for(const [k,id] of riding.ids.entries()){
            for(const j of [0,1,2]){
               const first=(k*3+j)*region.length
               const column=table(l,region[0],Array.from(data.subarray(first,first+region.length),a=>ink[a]))
               const read=scatter(l,q[id],[column],7)
               rules.push(l.rule([[q[id]],p,poses[j]],[[0,read]]))
            }
         }
         run(l.add(6,rules))
         // Unfitted mounts use the ordinary secondary object bank,
         // sharing shape and color with spatial relations.
         run(table(l,region[0],region.map((g,i)=>{
            const u=i%72-12,v=Math.floor(i/72)-14
            return u<0||v<0||u>=48||v>=32?local[0]:points[v*48+u]
         })))
      }
      if(mini){
         const placeholder=c.f.allocate(),send=[],apply=[]
         c.expand(pending.map(k=>[k,[k,placeholder]]))
         const shape=[...ink,...(aliased?[empty]:addr)]
         const coords={2:[[0,8],[12,8]],3:[[6,0],[0,12],[12,12]],4:[[0,0],[12,0],[0,12],[12,12]]}
         for(const [j,qty] of c.amounts.entries()){
            const num=meta.composition.loose.binding.amounts[j]
            const activate=l.single(new Map([[placeholder,qty]]))
            send.push(l.rule([[placeholder]],[[0,activate]],[[qty],[...q,start[0]],[...p,start[1]],actors,skies,back,ink,shape,[...tool,local[0],...(riding?[...ink,...points.slice(0,obj)]:[])],pending]))
            const grid=new Array(576).fill(local[0])
            for(const [x,y] of coords[num])for(let k=0;k<144;k++)grid[(y+Math.floor(k/12))*24+x+k%12]=mini[k]
            apply.push(reverse(l,tool,tool.map((_,k)=>grid[k%576]),[],[pending,[qty]]))
         }
         run(l.add(6,send));run(l.add(8,apply));drop([placeholder,...c.amounts])
      }
      run(scatter(l,q[0],pairs[0][1],7))
      run(table(l,tool[width],Array.from({length:2*width},(_,i)=>tool[i%width])))
      run(scatter(l,q[0],pairs[0][1],7))
      drop([...start,...p,...q])
      run(l.single(new Map([...(aliased?[empty]:addr),...points,...tool,...(mini??[])].map(k=>[k,local[0]]))))
      colorRole(c,meta,c.tints,actors,skies,back,ink,pending,[0,1])
      colorRole(c,meta,c.toolTints,actors,skies,back,ink,pending,[2])
      run(l.add(8,[reverse(l,[local[0]],[trash],[ink,ink])]))
      run(l.add(8,[reverse(l,ink,ink.map(()=>trash),[ink],[[...priors,...local.slice(1)],pending])]))
      drop([trash])
   }else drop([...start,...p,...q,...(aliased?[empty]:addr),...points])
   // Only opacity or a mixed edge can displace a body. Transparent
   // contributions leave the underlying learned distribution untouched.
   run(l.add(8,[reverse(l,[local[0]],[trash],[ink])]))
   run(l.add(8,[reverse(l,ink,ink.map(()=>trash),[back],[[...priors,...local.slice(1)]])]))
   drop([trash])
 }
 return {start,registers,tag,propagate,finish}
}
// The separate hue registers are consumed before ground fusion. The inputs
// are [actor, sky, coordinates, body, face, object, pending] at every site.
function colorRole(c,meta,markers,actors,skies,back,ink,pending,fields){
 const {l,f,run,drop,expand}=c
 const placeholder=f.allocate(),send=[],apply=[]
 expand(pending.map(k=>[k,[k,placeholder]]))
 for(const [i,hue] of markers.entries()){
    const prefix=[[hue],actors,skies,back]
    const child=l.single(new Map([[placeholder,hue]]))
    send.push(l.rule([[placeholder]],[[0,child]],[...prefix,ink,ink,ink,pending]))
    const d=Array.from(decode(meta.composition.dyes[i]),a=>ink[a])
    for(const k of fields)apply.push(reverse(l,ink,d,[...prefix,...Array(k).fill(ink)]))
 }
 run(l.add(6,send));run(l.add(8,apply));drop([placeholder,...markers])
}
