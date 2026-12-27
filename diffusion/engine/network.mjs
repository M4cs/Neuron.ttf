import {classify} from './ranges.mjs'
import {cameraMap} from './camera.mjs'
import {contacts,attach} from './contact.mjs'
import {lower,scalar,projectGroups} from './parts.mjs'
import {sourceMap} from './relations.mjs'
// Compiles the trained neural field, a 16-state stochastic denoiser and
// a one-pixel output device. All three execute as standard layout lookups.
import fs from 'node:fs'
import {Bytes,range,invariant} from '../../glyph/binary.mjs'
import {positionTables} from '../../glyph/layout.mjs'
import {reverse,permutation,table,dispatch,lig} from '../type.mjs'
import {paint} from './colors.mjs'

export function projection(c){
 const {f,l,alloc,spec:m,txt,dir}=c
 const {objects,scenes,front,back,pos,mode,framing}=txt
 const B=m.block,K=B*B,G=m.blocks,D=m.features
 const region=pos.map((_,i)=>Math.floor(i/(B*m.w))*(m.w/B)+Math.floor((i%m.w)/B))
 const xy=pos.map((_,i)=>(Math.floor(i/m.w)%B)*B+i%B)
 const bits=fs.readFileSync(dir+'learned.bin')
 const valid=(objects.length+scenes.length)*G
 invariant(D%8===0&&bits.length===valid*D/8,'Binary embeddings have the wrong size')
 // Empty margins and other identical learned vectors can share a glyph.
 // The object and the scene streams remain disjoint for the activation.
 const ids=[],rows=[]
 const stream=(base,n)=>{
    const known=new Map()
    return range(n).map(k=>{
       const key=(m.conditions===320 && base!==0 && k<G?"paper":"")+bits.toString('base64',(base+k)*D/8,(base+k+1)*D/8)
       if(!known.has(key)){
          // The IDs are reused across roles only in delimited records.
          const g=4+ids.length
          if(g===f.glyphs.length)f.allocate()
          ids.push(g);rows.push(base+k);known.set(key,g)
       }
       return known.get(key)
    })
 }
 const oCodes=stream(0,objects.length*G),bCodes=stream(oCodes.length,scenes.length*G)
 const weights=fs.readFileSync(dir+'matrix.i8'),bias=fs.readFileSync(dir+'bias.i16')
 console.log('Physical condition vectors',ids.length,'of',valid)
 invariant(weights.length===K*D&&bias.length===K*2,'Projection size mismatch')
 // The alphabet is the Cartesian product of a filter tap and an
 // integer residue class. Only the final residue matters. Training
 // checks that all materialized vectors fit the reported interval.
 const bins=m.modulus||124,origin=m.origin??-17,sceneWidth=m.conditions/32
 const count=Number(process.argv.find(x=>x.startsWith('--split='))?.slice(8)??3)
 const project=process.argv.includes('--scalar')?scalar:lower
 const part=project(rows,weights,bias,bits,bins,origin,K,D,count)
 const anchor=contacts(c,{m,part,oCodes,region,xy,bins,origin,K})
 const acc=alloc(m.steps>=16?12800:18000),sig=alloc(32),bg=alloc(sceneWidth),cond=alloc(m.conditions),erase=f.allocate()
 const accStart=xy.map(k=>acc[k])
 const zones=alloc(G),firstSignal=alloc(32),secondSignal=alloc(32),thirdSignal=alloc(32)
 const use=alloc(3),hole=f.allocate()
 const all=range(f.glyphs.length)
 const other=n=>Array(n).fill(all)
 // [R, ink1, *, object1, ink2, *, object2, ink3, *, object3, light, *, scene, layout, shot, pixel].
 // The layout token in the preceding record addresses the transforms
 // for this record. Synthesize one donor for site zero, then remove it.
 const local=acc.slice(0,pos.length)
 const row=alloc(m.h),col=alloc(m.w),ys=alloc(m.h),xs=alloc(m.w)
 const [x0,y0,preset,view,initialLens]=alloc(5)
 const sx=alloc(m.w),sy=alloc(m.h)
 const transforms=new Map(),frames=[]
 for(const r of c.vocab.layouts){
    const placed=[]
    for(const box of [r.a,r.b,r.c]){
       const key=JSON.stringify(box)
       if(!transforms.has(key))transforms.set(key,{id:f.allocate(),box})
       placed.push(transforms.get(key).id)
    }
    frames.push(placed)
 }
 const dirs=[...transforms.values()]
 l.run(l.multiple(new Map([[txt.head,[txt.head,preset,initialLens,pos.at(-1)]]])))
 l.run(l.add(8,mode.map(g=>reverse(l,[preset],[g],[],[initialLens,...other(10),g]))))
 l.run(l.add(8,framing.map(g=>reverse(l,[initialLens],[g],[],[...other(11),g]))))
 l.run(l.multiple(new Map([...objects.map(g=>[g,[view,x0,y0,g]]),...scenes.map(g=>[g,[x0,y0,g]])])))
 const assigns=new Map(dirs.map(({id})=>[id,table(l,view,[id])]))
 for(const [k,delta] of [5,10,15].entries())
    l.run(dispatch(l,mode[0],frames.map(ids=>assigns.get(ids[k])),delta))
 l.run(lig(l,mode.map(g=>[[txt.head,g],txt.head])))
 const list=[]
 for(let start=0;start<pos.length;start+=2800){
    const rows=new Map()
    for(let j=start;j<Math.min(pos.length,start+2800);j++){
       const p=(j+1)%pos.length
       rows.set(pos[j],[local[p],sx[p%m.w],sy[Math.floor(p/m.w)],pos[j]])
    }
    l.multiple(rows);list.push(...l.items.pop().parts)
 }
 l.run(l.add(2,list))
 // Transform only foreground coordinates. The scene donors travel
 // in separate slots, so zooming into a pose cannot distort the set.
 l.run(dispatch(l,framing[0],c.vocab.cameras.map(lens=>table(l,local[0],
    cameraMap(m.w,m.h,lens).map(p=>local[p])))))
 l.run(l.multiple(new Map(framing.map(g=>[g,[]]))))
 const coords=[]
 for(let start=0;start<pos.length;start+=3800){
    const pairs=new Map()
    for(let j=start;j<Math.min(pos.length,start+3800);j++)
        pairs.set(local[j],[col[j%m.w],row[Math.floor(j/m.w)]])
    l.multiple(pairs);coords.push(...l.items.pop().parts)
 }
 l.run(l.add(2,coords))
 for(const [donor,scene,marker,copies] of [[col,sx,x0,xs],[row,sy,y0,ys]]){
    const move=copies.map(g=>table(l,marker,[g]))
    for(const delta of [8,13,18])l.run(dispatch(l,donor[0],move,delta))
    l.run(dispatch(l,scene[0],move,20))
 }
 l.run(l.multiple(new Map([...row,...col,...sx,...sy].map(g=>[g,[]]))))
 l.run(lig(l,[[[txt.head,pos.at(-1)],txt.head]]))
 l.run(lig(l,local.map((g,i)=>[[xs[i%m.w],ys[Math.floor(i/m.w)]],g])))
 l.run(dispatch(l,dirs[0].id,dirs.map(({box})=>table(l,local[0],
    sourceMap(m.w,m.h,box).map(p=>local[p])))))
 l.run(l.multiple(new Map(dirs.map(({id})=>[id,[]]))))
 for(const [branch,gap] of [11,8,5].entries())attach(c,anchor,branch,local,gap,other,acc.slice(pos.length,2*pos.length))

 // Each [sector, filter tap, label] is ready for projection.
 const parts=[]
 for(let start=0;start<local.length;start+=3800){
    const entries=new Map()
    for(let j=start;j<Math.min(local.length,start+3800);j++)entries.set(local[j],[zones[region[j]],accStart[j]])
    l.multiple(entries)
    parts.push(...l.items.pop().parts)
 }
 l.run(l.add(2,parts))
 // Don't re-use newly produced embedding IDs in this lookup; they can
 // share numeric values with other tokens from earlier in the pipeline.
 const resolve=()=>l.run(dispatch(l,zones[0],range(G).map(g=>
    l.single(new Map([...objects.map((id,i)=>[id,oCodes[i*G+g]]),
                      ...scenes.map((id,i)=>[id,bCodes[i*G+g]])]))),2))
 const drop=arr=>l.run(l.multiple(new Map(arr.map(g=>[g,[]]))))
 const splits=projectGroups(c,{part,m,ids,rows,weights,bias,bits,bins,origin,K,D,acc,zones,erase,firstSignal,secondSignal,thirdSignal,bg,sceneWidth,resolve})
 // [R, ink1, sig1, ink2, sig2, ink3, sig3, light, bg, layout, pixel].
 // Gate latent signals by depth before sampling. No occupancy stencil
 // or finished raster is read from disk. Activated sites start at 2.
 const signals=[firstSignal,secondSignal,thirdSignal],orders=new Map()
 for(const [j,r] of c.vocab.layouts.entries()){
    const key=r.order.join()
    if(!orders.has(key))orders.set(key,{order:r.order,ids:[]})
    orders.get(key).ids.push(mode[j])
 }
 const choose=[]
 for(const {order,ids:cur} of orders.values()){
    for(const [j,k] of order.entries()){
       const test=j+1<order.length?[signals[k].slice(2),...other(2*(2-k)),back,bg]:[]
       choose.push(reverse(l,cur,cur.map(()=>use[k]),test))
    }
 }
 l.run(l.add(8,choose))
 l.run(l.add(8,signals.flatMap((g,i)=>[
    reverse(l,g,sig,[],[...other(2*(2-i)),back,bg,use[i]]),
    reverse(l,g,g.map(()=>erase))
 ])))
 l.run(l.add(8,[reverse(l,front,front.map(()=>erase),[],[erase])]))
 drop([erase,...use])

 l.run(dispatch(l,sig[0],sig.map((_,i)=>table(l,bg[0],cond.slice(i*sceneWidth,(i+1)*sceneWidth))),2))
 drop(sig)

 return {cond,splits,anchor,physical:ids.length,scratch:acc}
}


export function initialize(c){
 const {f,l,txt,alloc,spec:m,dir}=c
 const {noise,pos,front,back}=txt,cond=c.proj.cond
 const raw=fs.readFileSync(dir+'reverse.u8')
 const C=m.symbols,nn=m.stencils,per=C-1
 invariant(C===16&&nn===C*16&&raw.length===m.steps*m.conditions*nn*per,'Inconsistent posterior table')
 // Group eight adjacent conditioning values in a single GSUB table.
 // This changes only indexing, keeping all posterior rows byte-exact.
 const pack=8
 invariant(m.conditions%pack===0,'Posterior group mismatch')
 const states=alloc(C),ctx=alloc(nn*pack)
 const alphabet=range(f.glyphs.length)
 const token=ctx.slice(0,C)
 // Noise letters determine the initial color at every position.
 l.run(l.multiple(new Map(pos.map(k=>[k,[ctx[0],k]]))))
 const group=noise.length/C
 l.run(l.add(8,range(C-1,1).map(j=>reverse(l,[ctx[0]],[ctx[j]],
    [noise.slice(group*j,group*(j+1)),front,back,cond]))))
 const prefix=l.main.slice(),stages=[]
 const order=[-1,1,-m.w,m.w]
 // During sampling the six glyphs per site are [noise, foreground,
 // background, condition, state, position]. Classify the five metadata
 // fields as base glyphs. A vertical lookup can skip them and reach the
 // state in the next row after w comparisons instead of 6*w.
 const targets=[noise,front,back,cond,pos].sort((a,b)=>a[0]-b[0])
 const def=new Bytes().u32(0x10000).words([12,0,0,0,2,targets.length])
 for(const a of targets)def.words([a[0],a.at(-1),1])
 c.gdef=def.finish()
 const stencils=mask=>order.map((offset,k)=>{
    const skip=k>1
    const step=offset*(skip?1:6)
    const before=Array(Math.max(-step,0)).fill(alphabet)
    const after=Array(Math.max(step,k<2?1:0)).fill(alphabet)
    if(k<2)after[0]=k===0?pos.filter((_,i)=>i%m.w!==0):pos.filter((_,i)=>i%m.w!==m.w-1)
    const scale=C*(1<<k)
    // Reverse substitution may have visited the neighbor already.
    // Its high bits may change, but the original four bits stay intact.
    const matches=ctx.slice(0,2*scale).filter((g,j)=>(j&mask)!==0)
    if(step<0)before[0]=matches
    else after[step-1]=matches
    const id=l.add(8,[reverse(l,ctx.slice(0,scale),ctx.slice(scale,scale*2),before,after)])
    if(skip)l.items[id].flags=0x0002 // IgnoreBaseGlyphs
    return id
 })
 const fields=new Map([...new Set(m.masks)].map(k=>[k,stencils(k)]))
 // CDF identity is local to a time step. Reuse the projection layer's
 // now-dead accumulator alphabet. This factors repeated distributions
 // without changing the outcome of any draw.
 const codes=c.proj.scratch
 const lift=l.add(8,range(pack-1,1).map(d=>reverse(l,ctx.slice(0,nn),ctx.slice(d*nn,d*nn+nn),[cond.filter((_,i)=>i%pack===d)])))
 const counts=[]
 for(let t=0;t<m.steps;t++){
    const distributions=[],index=new Map()
    const merged=range(m.conditions/pack).map(id=>{
       const off=(t*m.conditions+id*pack)*nn*per
       const lookup=new Uint16Array(nn*pack)
       for(let i=0;i<nn*pack;i++){
          const a=off+i*per,key=raw.toString('latin1',a,a+per)
          if(!index.has(key)){
             index.set(key,distributions.length)
             distributions.push(raw.subarray(a,a+per))
          }
          lookup[i]=codes[index.get(key)]
       }
       return table(l,ctx[0],lookup)
    })
    const score=dispatch(l,cond[0],cond.map((_,i)=>merged[Math.floor(i/pack)]))
    counts.push(index.size)
    invariant(index.size<=codes.length,'CDF dictionary too large '+index.size)
    const choose=classify(l,noise,range(m.bins).map(u=>{
       const result=distributions.map(cuts=>{
          let k=0
          while(k<per&&cuts[k]<=u)k++
          return token[k]
       })
       return table(l,codes[0],result)
    }),4)
    const perm=permutation(10000,554231+761*t)
    const roll=table(l,noise[0],perm.map(j=>noise[j]))
    const pass=[...fields.get(m.masks[t]),roll,lift,score,choose].map(i=>{
       const id=l.add(l.items[i].type,l.items[i].parts)
       l.items[id].flags=l.items[i].flags
       return id
    })
    pass.forEach(i=>l.run(i));stages.push(pass)
 }
 return {states,prefix,stages,ctx:ctx[0],counts,dist:m.conditions*m.steps*nn}
}
export function render(c){
 const {l,f,alloc,txt,spec:m,field}=c
 const {front,back,pos}=txt
 const {ramps,banks}=paint(c)
 invariant(ramps.length===front.length&&banks.length===back.length,'Missing color banks')
 f.glyphs[f.mask].rects=[]
 const square=f.allocate([[0,0,1,1]])
 const colors=new Map()
 function palette(ramp){
    const values=ramp.split(' ')
    invariant(values.length===8&&values.every(x=>/^[0-9a-f]{6}$/i.test(x)),'Each ramp must specify eight RGB colors')
    return values.map(hex=>{
       const color='#'+hex
       if(!colors.has(color)){
          const id=f.allocate([[0,0,1,1]])
          if(!f.palette.has(color))f.palette.set(color,f.palette.size)
          f.images.push([id,[[square,f.palette.get(color)]]])
          colors.set(color,id)
       }
       return colors.get(color)
    })
 }
 const subject=ramps.map(palette),scene=banks.map(palette)
 const pigments=[...colors.values()],empty=f.allocate(),x=alloc(m.w),y=alloc(m.h)
 const {states}=field,cond=c.proj.cond,token=range(m.symbols,field.ctx)
 l.run(l.multiple(new Map(token.map((id,i)=>[id,[id,states[i]]]))))
 // Each image has ONE sampled state array. States 0..7 index the scene
 // inks and states 8..15 index the subject inks. There is no compositing.
 l.run(l.add(8,states.map((g,j)=>reverse(l,front,subject.map(r=>j<8?empty:r[j-8]),[],[back,cond,token,g]))))
 l.run(l.add(8,states.map((g,j)=>reverse(l,back,scene.map(r=>j<8?r[j]:empty),[],[cond,token,g]))))
 l.run(lig(l,pigments.flatMap(g=>[[[g,empty],g],[[empty,g],g]])))
 l.run(l.multiple(new Map(pigments.map(g=>[g,[x[0],g,y[0]]]))))
 const dx=alloc(m.w),dy=alloc(m.h),coords=[]
 // The preceding position carries a copy of this pixel's coordinates.
 // The very first pixel always starts at x=0,y=0.
 for(let i=0;i<pos.length-1;i+=3600){
    l.multiple(new Map(pos.slice(i,Math.min(i+3600,pos.length-1)).map((p,j)=>{
       const n=i+j+1
       return [p,[p,dx[n%m.w],dy[Math.floor(n/m.w)]]]
    })))
    coords.push(...l.items.pop().parts)
 }
 l.run(l.add(2,coords))
 l.run(dispatch(l,dx[0],x.map(k=>table(l,x[0],[k])),3))
 l.run(dispatch(l,dy[0],y.map(k=>table(l,y[0],[k])),4))
 l.run(l.multiple(new Map([...dx,...dy].map(g=>[g,[]]))))
 const xs=new Map(x.map((id,i)=>[id,f.scale*i])),ys=new Map(y.map((id,i)=>[id,-f.scale*i]))
 return {gpos:positionTables(pigments,xs,ys),ramps,banks,colors:Object.fromEntries(colors),x,y,square}
}
