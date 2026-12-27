import { typedColumn, typedSingles } from './columns.mjs'
import {fanout} from './address.mjs'
import {stripe,filmPositions} from './replay.mjs'
import {posteriorStep} from './posterior.mjs'
import {cameraMap} from './camera.mjs'
import {landmarks,arrange,fittedViews} from './fit.mjs'
import {lower,scalar,projectGroups} from './parts.mjs'
// Compiles the trained neural field, a 16-state stochastic denoiser and
// a one-pixel output device. All three execute as standard layout lookups.
import fs from 'node:fs'
import {Bytes,range,invariant} from '../../glyph/binary.mjs'
import {positionTables} from './layout.mjs'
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
 const count=Number(process.argv.find(x=>x.startsWith('--split='))?.slice(8)??2)
 const project=process.argv.includes('--scalar')?scalar:lower
 const part=project(rows,weights,bias,bits,bins,origin,K,D,count)
 const anchor=arrange(c,landmarks(c,{m,part,oCodes,region,xy,bins,origin,K}))
 // Allocate just enough shared projection/CDF scratch. A retrained
 // score network can have a different number of distinct distributions.
 const posterior=fs.readFileSync(dir+'reverse.u8')
 const stride=m.conditions*m.stencils*(m.symbols-1)
 const peak=Math.max(...range(m.steps).map(t=>{
    const seen=new Set()
    for(let j=t*stride;j<(t+1)*stride;j+=m.symbols-1)seen.add(posterior.toString('latin1',j,j+m.symbols-1))
    return seen.size
 }))
 const acc=alloc(Math.max(pos.length,peak,12*(m.w+m.h)+2+3*objects.length)),sig=alloc(32),bg=alloc(sceneWidth),cond=alloc(m.conditions),erase=f.allocate()
 const accStart=xy.map(k=>acc[k])
 const zones=alloc(G),firstSignal=alloc(32),secondSignal=alloc(32),thirdSignal=alloc(32),fourthSignal=alloc(32)
 const use=alloc(4)
 const all=range(f.glyphs.length)
 const other=n=>Array(n).fill(all)
 // [R, ink1, *, object1, ink2, *, object2, ink3, *, object3, ink4, *, object4, light, *, scene, layout, shot, pixel].
 // The layout token in the preceding record addresses the transforms
 // for this record. Synthesize one donor for site zero, then remove it.
 const local=acc.slice(0,pos.length)
 const row=alloc(m.h),col=alloc(m.w),ys=alloc(m.h),xs=alloc(m.w)
 const [x0,y0,viewH,viewL]=alloc(4)
 const sx=alloc(m.w),sy=alloc(m.h)
 const {frames,views,place}=fittedViews(c,anchor,{xs,ys,acc})
 // A view address has two six-bit digits. Write both parts per slot
 // in one pass and then join. This avoids one lookup per unique pose.
 const vh=alloc(Math.ceil(views.length/64)),vl=alloc(64)
 const high=typedColumn(l,viewH,vh),low=typedColumn(l,viewL,vl)
 const address=g=>[high[(g-views[0])>>6],low[(g-views[0])&63]]
 invariant(views.at(-1)===views[0]+views.length-1,'Non-contiguous view bank')
 l.run(l.multiple(new Map([...objects.map(g=>[g,[viewH,viewL,x0,y0,g]]),...scenes.map(g=>[g,[x0,y0,g]])])))
 l.run(fanout(l,mode[0],[5,6,11,12,17,18,23,24],frames.map(ids=>ids.flatMap(address))))
 l.run(lig(l,views.map((g,i)=>[[vh[i>>6],vl[i&63]],g])))
 // The first donor must disappear even for thousands of layouts.
 // Canonicalize just that marker to avoid a giant ligature set.
 l.run(l.chain([txt.head,mode],[[1,table(l,mode[0],mode.map(()=>mode[0]))]]))
 l.run(lig(l,[[[txt.head,mode[0]],txt.head]]))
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
    const move=typedColumn(l,marker,copies)
    l.run(fanout(l,donor[0],[8,13,18,23],move.map(id=>Array(4).fill(id))))
    l.run(dispatch(l,scene[0],move,25))
 }
 l.run(l.multiple(new Map([...row,...col,...sx,...sy].map(g=>[g,[]]))))
 l.run(lig(l,[[[txt.head,pos.at(-1)],txt.head]]))
 place(local)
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
 const resolve=()=>l.run(dispatch(l,zones[0],typedSingles(l,range(G).map(g=>[
    [objects[0],objects.map((_,i)=>oCodes[i*G+g])],
    [scenes[0],scenes.map((_,i)=>bCodes[i*G+g])]
 ])),2))
 const drop=arr=>l.run(l.multiple(new Map(arr.map(g=>[g,[]]))))
 const splits=projectGroups(c,{part,m,ids,rows,weights,bias,bits,bins,origin,K,D,acc,zones,erase,firstSignal,secondSignal,thirdSignal,fourthSignal,bg,sceneWidth,resolve})
 // [R, ink1, sig1, ink2, sig2, ink3, sig3, ink4, sig4, light, bg, layout, pixel].
 // Gate latent signals by depth before sampling. No occupancy stencil
 // or finished raster is read from disk. Activated sites start at 2.
 const signals=[firstSignal,secondSignal,thirdSignal,fourthSignal],orders=new Map()
 for(const [j,r] of c.vocab.layouts.entries()){
    const key=r.order.join()
    if(!orders.has(key))orders.set(key,{order:r.order,ids:[]})
    orders.get(key).ids.push(mode[j])
 }
 const choose=[]
 for(const {order,ids:cur} of orders.values()){
    for(const [j,k] of order.entries()){
       const test=j+1<order.length?[signals[k].slice(2),...other(2*(3-k)),back,bg]:[]
       choose.push(reverse(l,cur,cur.map(()=>use[k]),test))
    }
 }
 l.run(l.add(8,choose))
 l.run(l.add(8,signals.flatMap((g,i)=>[
    reverse(l,g,sig,[],[...other(2*(3-i)),back,bg,use[i]]),
    reverse(l,g,g.map(()=>erase))
 ])))
 l.run(l.add(8,[reverse(l,front,front.map(()=>erase),[],[erase])]))
 drop([erase,...use])

 l.run(dispatch(l,sig[0],typedSingles(l,sig.map((_,i)=>[[bg[0],cond.slice(i*sceneWidth,(i+1)*sceneWidth)]])),2))
 drop(sig)

 return {cond,splits,anchor,physical:ids.length,scratch:acc}
}


export function initialize(c){
 const {f,l,txt,alloc,spec:m,dir}=c
 const {noise,pos,front,back}=txt,cond=c.proj.cond
 const raw=fs.readFileSync(dir+'reverse.u8')
 const C=m.symbols,nn=m.stencils,per=C-1
 invariant(C===16&&nn===C*16&&raw.length===m.steps*m.conditions*nn*per,'Inconsistent posterior table')
 // Group adjacent conditioning values in a single GSUB table.
 // This changes only indexing, keeping all posterior rows byte-exact.
 const pack=16
 invariant(m.conditions%pack===0,'Posterior group mismatch')
 // The input lexer has finished. Its first contiguous run of temporary
 // IDs is disjoint from every value live in the reverse process.
 const early=range(nn*pack,4)
 const live=[0,1,2,3,txt.head, ...front,...back,...pos,...cond,...noise,...c.proj.scratch]
 const states=alloc(C),ctx=live.every(g=>g<4||g>early.at(-1))?early:alloc(nn*pack)
 const replay=c.replay?.length,history=replay?alloc(C):[],saves=[]
 const codes=c.proj.scratch
 const alphabet=range(f.glyphs.length)
 const token=ctx.slice(0,C)
 // Noise letters determine the initial color at every position.
 const stateParts=[]
 for(let at=0;at<pos.length;at+=4000){
    l.multiple(new Map(pos.slice(at,at+4000).map(k=>[k,[ctx[0],k]])))
    stateParts.push(...l.items.pop().parts)
 }
 l.run(l.add(2,stateParts))
 const group=noise.length/C
 l.run(l.add(8,range(C-1,1).map(j=>reverse(l,[ctx[0]],[ctx[j]],
    [noise.slice(group*j,group*(j+1)),front,back,cond]))))
 const prefix=l.main.slice(),stages=[]
 const snapshot=step=>{
    if(c.replay?.includes(step))saves.push({step,id:l.multiple(new Map(token.map((g,i)=>[g,[g,history[i]]])))})
 }
 snapshot(0)
 const order=[-1,1]
 // During sampling the six glyphs per site are [noise, foreground,
 // background, condition, state, position]. Classify the five metadata
 // fields as base glyphs. A vertical lookup can skip them and reach the
 // state in the next row after w comparisons instead of 6*w.
 const targets=[noise,front,back,cond,pos,...(replay?[history]:[])].sort((a,b)=>a[0]-b[0])
 const def=new Bytes().u32(0x10000).words([12,0,0,0,2,targets.length])
 for(const a of targets)def.words([a[0],a.at(-1),a===history?3:1])
 c.gdef=def.finish()
 const stencils=mask=>order.map((offset,k)=>{
    const before=Array(Math.max(-offset*6,0)).fill(alphabet)
    const after=Array(Math.max(offset*6,1)).fill(alphabet)
    after[0]=k===0?pos.filter((_,i)=>i%m.w!==0):pos.filter((_,i)=>i%m.w!==m.w-1)
    const scale=C*(1<<k)
    const matches=ctx.slice(0,2*scale).filter((g,j)=>(j&mask)!==0)
    if(offset<0)before[0]=matches
    else after[5]=matches
    const id=l.add(8,[reverse(l,ctx.slice(0,scale),ctx.slice(scale,scale*2),before,after)])
    l.items[id].flags=replay?8:0
    return id
 })
 // CDF identity is local to a time step. Reuse the projection layer's
 // now-dead accumulator alphabet. This factors repeated distributions
 // without changing the outcome of any draw.
 const stride=nn/4
 const shift=range(pack).map(i=>table(l,ctx[0],ctx.slice(i*stride,(i+1)*stride)))
 const counts=[]
 for(let t=0;t<m.steps;t++){
    // Allocate passes in feature order. Distinct stage lookups may share
    // their static children without duplicating large transition bodies.
    const horizontal=stencils(m.masks[t])
    const perm=permutation(10000,554231+761*t)
    const roll=table(l,noise[0],perm.map(j=>noise[j]))
    const lift=dispatch(l,cond[0],cond.map((_,i)=>shift[i%pack]))
    const {score,choose,resolve,distinct}=posteriorStep(l,t,{m,raw,noise,cond,token,ctx,pack,codes,alphabet,replay})
    counts.push(distinct)
    const pass=[...horizontal,roll,lift,score,choose,...resolve]
    pass.forEach(i=>l.run(i));stages.push(pass);snapshot(t+1)
 }
 return {states,prefix,stages,history,saves,ctx:ctx[0],counts,dist:m.conditions*m.steps*nn}
}
export function render(c){
 const {l,f,alloc,txt,spec:m,field}=c
 const {front,back,pos}=txt
 const {ramps,banks}=paint(c)
 invariant(ramps.length===front.length&&banks.length===back.length,'Missing color banks')
 f.glyphs[f.mask].rects=[]
 const square=f.allocate([[0,0,1,1]])
 // Reuse blank, unencoded parser and view registers as color glyphs.
 // The low token bank remains visible on regular frames. The strip may
 // also contain palette digits from the noise bank and site addresses.
 const start=1+Math.max(3,...f.chars.values(),field.ctx+m.symbols-1)
 const stop=Math.min(txt.head,front[0],back[0],pos[0],txt.noise[0],c.proj.cond[0],c.proj.scratch[0],field.states[0],field.history[0]??Infinity)
 const total=new Set([...ramps,...banks].flatMap(r=>r.split(' '))).size
 const reuse=start+total<=stop
 const colors=new Map()
 function palette(ramp){
    const values=ramp.split(' ')
    invariant(values.length===8&&values.every(x=>/^[0-9a-f]{6}$/i.test(x)),'Each ramp must specify eight RGB colors')
    return values.map(hex=>{
       const color='#'+hex
       if(!colors.has(color)){
           const id=reuse?start+colors.size:f.allocate()
           const glyph=f.glyphs[id]
           invariant(!glyph.advance&&!glyph.rects.length,'Color glyph still in use')
           glyph.rects=[[0,0,1,1]]
          if(!f.palette.has(color))f.palette.set(color,f.palette.size)
          f.images.push([id,[[square,f.palette.get(color)]]])
          colors.set(color,id)
       }
       return colors.get(color)
    })
 }
 const subject=ramps.map(palette),scene=banks.map(palette)
 let next=start+total
 const markers=n=>{
    if(!reuse||next+n>stop)return alloc(n)
    const ids=range(n,next)
    next+=n
    return ids
 }
 const pigments=[...colors.values()],empty=markers(1)[0],x=markers(m.w),y=markers(m.h)
 const {states}=field,cond=c.proj.cond,token=range(m.symbols,field.ctx)
 l.run(l.multiple(new Map(token.map((id,i)=>[id,[id,states[i]]]))))
 // Each image has ONE sampled state array. States 0..7 index the scene
 // inks and states 8..15 index the subject inks. There is no compositing.
 l.run(l.add(8,states.map((g,j)=>reverse(l,front,subject.map(r=>j<8?empty:r[j-8]),[],[back,cond,token,g]))))
 l.run(l.add(8,states.map((g,j)=>reverse(l,back,scene.map(r=>j<8?r[j]:empty),[],[cond,token,g]))))
 l.run(lig(l,pigments.flatMap(g=>[[[g,empty],g],[[empty,g],g]])))
 l.run(l.multiple(new Map(pigments.map(g=>[g,[x[0],g,y[0]]]))))
 const dx=markers(m.w),dy=markers(m.h),coords=[]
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
 const replay=field.saves.length
 l.run(dispatch(l,dx[0],typedColumn(l,x[0],x),3))
 l.run(dispatch(l,dy[0],typedColumn(l,y[0],y),4))
 l.run(l.multiple(new Map([...dx,...dy].map(g=>[g,[]]))))
 if(replay)c.strip=stripe(c,{subject,scene,token})
 const xs=new Map(x.map((id,i)=>[id,f.scale*i])),ys=new Map(y.map((id,i)=>[id,-f.scale*i]))
 return {gpos:positionTables(pigments,xs,ys,replay?g=>filmPositions(g,c,pigments):null),ramps,banks,colors:Object.fromEntries(colors),x,y,square}
}
