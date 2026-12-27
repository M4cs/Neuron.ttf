// Compiles the trained neural field, a four-state stochastic denoiser and
// a one-pixel output device. All three execute as standard layout lookups.
import fs from 'node:fs'
import {range,invariant} from '../../glyph/binary.mjs'
import {positionTables} from '../../glyph/layout.mjs'
import {reverse,permutation,table,dispatch,lig} from '../type.mjs'
import {palettes} from './input.mjs'

export function projection(c){
 const {f,l,alloc,spec:m,txt,dir}=c
 const {objects,scenes,pos}=txt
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
       const key=bits.toString('base64',(base+k)*D/8,(base+k+1)*D/8)
       if(!known.has(key)){
          const g=f.allocate()
          ids.push(g);rows.push(base+k);known.set(key,g)
       }
       return known.get(key)
    })
 }
 const oCodes=stream(0,objects.length*G),bCodes=stream(oCodes.length,scenes.length*G)
 for(const [stamps,codes,before] of [[objects,oCodes,true],[scenes,bCodes,false]]){
    const rules=range(G).map(g=>{
       const where=pos.filter((_,i)=>region[i]===g)
       return reverse(l,stamps,stamps.map((_,i)=>codes[i*G+g]),[],before?[scenes,where]:[where])
    })
    l.run(l.add(8,rules))
 }
 const weights=fs.readFileSync(dir+'matrix.i8'),bias=fs.readFileSync(dir+'bias.i16')
 console.log('Physical condition vectors',ids.length,'of',valid)
 invariant(weights.length===K*D&&bias.length===K*2,'Projection size mismatch')
 // The low seven bits are the integer accumulator. The upper bits
 // select a filter tap. Addition modulo 128 is exact when the final
 // signed response lies in [-24,103]. Verify it for every embedding.
 const active=d=>ids.filter((_,i)=>bits[rows[i]*(D/8)+(d>>3)]&(1<<(d%8)))
 const bins=128,acc=alloc(K*bins),sig=alloc(32),bg=alloc(8),cond=alloc(256),erase=f.allocate()
 const initial=xy.map(k=>acc[k*bins+(bias.readInt16LE(2*k)&127)])
 l.run(l.multiple(new Map(pos.map((g,i)=>[g,[initial[i],initial[i],g]]))))
 const all=range(f.glyphs.length)
 // [seed, palette, object vector, scene vector, accumulator A, B, position].
 // Each weight is added iff the corresponding learned bit is on. Both
 // streams share the same signed kernel, applied independently at runtime.
 for(let d=0;d<D;d++){
    const enabled=active(d)
    if(!enabled.length)continue
    const add=acc.map((_,j)=>{
       const k=j>>7
       return acc[k*bins+((j+weights.readInt8(d*K+k))&127)]
    })
    l.run(l.add(8,[reverse(l,acc,add,[enabled,all])]))
 }
 const clipped=acc.map((_,j)=>Math.max(0,Math.min(31,(((j+24)&127)-23)>>1)))
 l.run(l.add(8,[reverse(l,acc,clipped.map(x=>sig[x]),[oCodes,all]),
                  reverse(l,acc,clipped.map(x=>bg[x>>2]),[bCodes,all])]))
 l.run(dispatch(l,sig[0],sig.map((_,i)=>table(l,bg[0],cond.slice(i*8,i*8+8)))))
 // [seed, palette, condition, position] after collapsing scratch space.
 l.run(table(l,ids[0],ids.map(()=>erase)))
 l.run(table(l,sig[0],sig.map(()=>erase)))
 l.run(lig(l,cond.map(g=>[[erase,erase,erase,g],g])))
 return {cond,physical:ids.length}
}

export function initialize(c){
 const {f,l,txt,alloc,spec:m,dir}=c
 const {noise,pos}=txt
 const palette=txt.colors
 const cond=c.proj.cond
 const raw=fs.readFileSync(dir+'reverse.u8')
 invariant(raw.length===m.steps*m.stencils*m.conditions*3,'Inconsistent posterior table')
 const states=alloc(4),ctx=alloc(m.stencils),outcomes=alloc(4)
 const dist=[],rows=new Uint16Array(raw.length/3),codes=new Map()
 for(let i=0;i<raw.length;i+=3){
    const key=raw[i]*65536+raw[i+1]*256+raw[i+2]
    if(!codes.has(key)){
       codes.set(key,f.allocate());dist.push([raw[i],raw[i+1],raw[i+2]])
    }
    rows[i/3]=codes.get(key)
 }
 const alphabet=range(f.glyphs.length)
 // [seed, palette, condition, context, state, position]. State is never
 // changed until the entire noisy four-neighbour stencil has been read.
 l.run(l.multiple(new Map(pos.map(k=>[k,[ctx[0],states[0],k]]))))
 l.run(l.add(8,[1,2,3].map(j=>reverse(l,[states[0]],[states[j]],
    [noise.slice(2500*j,2500*(j+1)),palette,cond,ctx]))))
 l.run(l.add(8,[1,2,3].map(j=>reverse(l,[ctx[0]],[ctx[j]],[],[states[j]]))))
 const prefix=l.main.slice(),stages=[]
 const stencil=[]
 const limits=[1,4,16,64,256]
 for(const [k,offset] of [-1,1,-m.w,m.w].entries()){
    const step=offset*6+1
    const before=Array(Math.max(-step,0)).fill(alphabet)
    const after=Array(Math.max(step,2)).fill(alphabet)
    // Do not connect the first pixel of one line to the last of another.
    after[1]=k===0?pos.filter((_,i)=>i%m.w!==0):k===1?pos.filter((_,i)=>i%m.w!==m.w-1):pos
    const scale=limits[k+1]
    const rules=[]
    for(let j=1;j<=3;j++){
       if(step<0)before[0]=states[j]
       else after[step-1]=states[j]
       rules.push(reverse(l,ctx.slice(0,scale),ctx.slice(j*scale,(j+1)*scale),before,after))
    }
    stencil.push(l.add(8,rules))
 }
 const sample=l.add(8,range(m.bins).map(u=>{
    const low=Math.ceil(10000*u/m.bins),high=Math.ceil(10000*(u+1)/m.bins)
    const choice=dist.map(([a,b,d])=>outcomes[u<a?0:u<b?1:u<d?2:3])
    return reverse(l,range(dist.length,rows[0]),choice,[noise.slice(low,high),palette,cond])
 }))
 const update=l.add(8,outcomes.map((g,k)=>reverse(l,states,states.map(()=>states[k]),[g])))
 const renew=table(l,outcomes[0],ctx.slice(0,4))
 for(let t=0;t<m.steps;t++){
    // The finite kernel takes 256 neural conditions and 4^5 stencils.
    // No argument of this function refers to object IDs, position or seed.
    const score=dispatch(l,cond[0],cond.map((_,id)=>{
       const off=(t*m.conditions+id)*m.stencils
       return table(l,ctx[0],rows.subarray(off,off+m.stencils))
    }))
    const perm=permutation(10000,554231+761*t)
    const roll=table(l,noise[0],perm.map(j=>noise[j]))
    const pass=[...stencil,score,roll,sample,update,renew].map(i=>l.add(l.items[i].type,l.items[i].parts))
    pass.forEach(i=>l.run(i));stages.push(pass)
 }
 return {states,prefix,stages,ctx:ctx[0],dist:dist.length}
}

export function render(c){
 const {l,f,alloc,txt,spec:m,field}=c
 const {colors,pos}=txt
 // The only nonempty outline is a single square. All four colors are
 // emitted through it. No frame, wallpaper, tile, icon or letter outline.
 f.glyphs[f.mask].rects=[]
 const square=f.allocate([[0,0,1,1]])
 const pixels=Object.values(palettes).map(ramp=>ramp.split(' ').map(hex=>{
    const color='#'+hex
    if(!f.palette.has(color))f.palette.set(color,f.palette.size)
    const id=f.allocate([[0,0,1,1]])
    f.images.push([id,[[square,f.palette.get(color)]]])
    return id
 }))
 const x=alloc(m.w),y=alloc(m.h),color=alloc(4)
 l.run(l.multiple(new Map(pos.map((p,i)=>[p,[x[i%m.w],color[0],y[Math.floor(i/m.w)]]]))))
 l.run(dispatch(l,field.states[0],field.states.map((_,j)=>table(l,color[0],[color[j]])),2))
 l.run(l.add(8,colors.map((g,i)=>reverse(l,color,pixels[i],[g,c.proj.cond,range(4,field.ctx),field.states,x]))))
 const xs=new Map(x.map((id,i)=>[id,f.scale*i])),ys=new Map(y.map((id,i)=>[id,-f.scale*i]))
 return {gpos:positionTables(pixels.flat(),xs,ys),pixels,x,y,square}
}
