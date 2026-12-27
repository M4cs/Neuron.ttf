// Compiles the trained neural field, a 16-state stochastic denoiser and
// a one-pixel output device. All three execute as standard layout lookups.
import fs from 'node:fs'
import {range,invariant} from '../../glyph/binary.mjs'
import {positionTables} from '../../glyph/layout.mjs'
import {reverse,permutation,table,dispatch,lig} from '../type.mjs'
import {paint} from './colors.mjs'

export function projection(c){
 const {f,l,alloc,spec:m,txt,dir}=c
 const {objects,scenes,back,pos}=txt
 const B=m.block,K=B*B,G=m.blocks,D=m.features
 const paired=pos.map((_,i)=>{
    const half=m.w/2
    const x=i%half,y=Math.floor(i/m.w)
    const u=Math.floor(m.w/2+(x+.5-half/2)*4/3)
    const v=Math.max(0,Math.min(m.h-1,Math.floor(m.h/2+(y+.5-m.h/2)*4/3)))
    return v*m.w+u
 })
 const solo=back.slice(0,back.length/2),duet=back.slice(back.length/2)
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
 const active=d=>ids.filter((_,i)=>bits[rows[i]*(D/8)+(d>>3)]&(1<<(d%8)))
 const bins=m.modulus||124,origin=m.origin??-17,sceneWidth=m.conditions/32
 const acc=alloc(K*bins),sig=alloc(32),bg=alloc(sceneWidth),cond=alloc(m.conditions),erase=f.allocate()
 const initial=xy.map(k=>acc[k*bins+((bias.readInt16LE(2*k)-origin+bins)%bins)])
 const expand=places=>l.multiple(new Map(pos.map((g,i)=>[g,[initial[places[i]],initial[i],g]])))
 l.run(l.add(6,[l.rule([solo,pos],[[1,expand(range(pos.length))]]),l.rule([duet,pos],[[1,expand(paired)]])]))
 // The two accumulators uniquely identify the position of each code
 // even when the same glyph also occurs in the noise or position slot.
 for(const [stamps,codes,before] of [[objects,oCodes,true],[scenes,bCodes,false]]){
    const rules=range(G).flatMap(g=>{
       const where=pos.filter((_,i)=>region[i]===g),dual=pos.filter((_,i)=>region[paired[i]]===g)
       const dst=stamps.map((_,i)=>codes[i*G+g])
       return before?[reverse(l,stamps,dst,[],[scenes,solo,acc,acc,where]),...(dual.length?[reverse(l,stamps,dst,[],[scenes,duet,acc,acc,dual])]:[])]:
         [reverse(l,stamps,dst,[],[back,acc,acc,where])]
    })
    l.run(l.add(8,rules))
 }
 const all=range(f.glyphs.length)
 // [seed, inks, object vector, scene vector, light, accumulator A, B, position].
 // Each weight is added iff the corresponding learned bit is on. Both
 // streams share the same signed kernel, applied independently at runtime.
 for(let d=0;d<D;d++){
    const enabled=active(d)
    if(!enabled.length)continue
    const taps=[],add=[]
    for(let k=0;k<K;k++){
       const delta=weights.readInt8(d*K+k)
       if(delta===0)continue
       for(let j=0;j<bins;j++){
          taps.push(acc[k*bins+j])
          add.push(acc[k*bins+(j+bins+delta)%bins])
       }
    }
    if(taps.length)l.run(l.add(8,[reverse(l,taps,add,[enabled,all,all])]))
 }
 const clipped=acc.map((_,j)=>Math.max(0,Math.min(31,Math.floor((j%bins+origin+2)/3))))
 l.run(l.add(8,[reverse(l,acc,clipped.map(x=>sig[x]),[oCodes,all,back]),
                  ...(sceneWidth===10?[reverse(l,acc,clipped.map(x=>bg[x>=20?9:8]),[bCodes.slice(0,G),back,all])]:[]),
                  reverse(l,acc,clipped.map(x=>bg[x>>2]),[bCodes,back,all])]))
 l.run(dispatch(l,sig[0],sig.map((_,i)=>table(l,bg[0],cond.slice(i*sceneWidth,(i+1)*sceneWidth)))))
 // [seed, inks, light, condition, position] after collapsing scratch space.
 for(const tail of [[back,sig,cond],[erase,back,sig,cond]]){
    const clear=[]
    for(let k=0;k<ids.length;k+=30000){
       const members=ids.slice(k,k+30000)
       clear.push(reverse(l,members,members.map(()=>erase),[],tail))
    }
    l.run(l.add(8,clear))
 }
 l.run(table(l,sig[0],sig.map(()=>erase)))
 l.run(lig(l,back.map(g=>[[erase,erase,g,erase],g])))
 return {cond,physical:ids.length,scratch:acc}
}


export function initialize(c){
 const {f,l,txt,alloc,spec:m,dir}=c
 const {noise,pos,front,back}=txt,cond=c.proj.cond
 const raw=fs.readFileSync(dir+'reverse.u8')
 const C=m.symbols,nn=m.stencils,per=C-1
 invariant(C===16&&nn===C*16&&raw.length===m.steps*m.conditions*nn*per,'Inconsistent posterior table')
 const states=alloc(C),ctx=alloc(nn),outcomes=alloc(C)
 const alphabet=range(f.glyphs.length)
 const token=ctx.slice(0,C)
 // Noise letters determine the initial color at every position.
 l.run(l.multiple(new Map(pos.map(k=>[k,[ctx[0],states[0],k]]))))
 const group=noise.length/C
 l.run(l.add(8,range(C-1,1).map(j=>reverse(l,[states[0]],[states[j]],
    [noise.slice(group*j,group*(j+1)),front,back,cond,token]))))
 l.run(l.add(8,range(C-1,1).map(j=>reverse(l,[ctx[0]],[ctx[j]],[],[states[j]]))))
 const prefix=l.main.slice(),stages=[]
 const order=[-1,1,-m.w,m.w]
 const stencils=mask=>order.map((offset,k)=>{
    const step=offset*7+1
    const before=Array(Math.max(-step,0)).fill(alphabet)
    const after=Array(Math.max(step,2)).fill(alphabet)
    after[1]=k===0?pos.filter((_,i)=>i%m.w!==0):k===1?pos.filter((_,i)=>i%m.w!==m.w-1):pos
    const matches=states.filter((g,j)=>(j&mask)!==0)
    if(step<0)before[0]=matches
    else after[step-1]=matches
    const scale=C*(1<<k)
    return l.add(8,[reverse(l,ctx.slice(0,scale),ctx.slice(scale,scale*2),before,after)])
 })
 const fields=new Map([...new Set(m.masks)].map(k=>[k,stencils(k)]))
 // CDF identity is local to a time step. Reuse the projection layer's
 // now-dead accumulator alphabet. This factors repeated distributions
 // without changing the outcome of any draw.
 const codes=c.proj.scratch
 const counts=[]
 const update=l.add(8,outcomes.map((g,k)=>reverse(l,states,states.map(()=>states[k]),[g])))
 const renew=table(l,outcomes[0],token)
 for(let t=0;t<m.steps;t++){
    const distributions=[],index=new Map()
    const score=dispatch(l,cond[0],cond.map((_,id)=>{
       const off=(t*m.conditions+id)*nn*per
       const lookup=new Uint16Array(nn)
       for(let i=0;i<nn;i++){
          const a=off+i*per,key=raw.toString('latin1',a,a+per)
          if(!index.has(key)){
             index.set(key,distributions.length)
             distributions.push(raw.subarray(a,a+per))
          }
          lookup[i]=codes[index.get(key)]
       }
       return table(l,ctx[0],lookup)
    }))
    counts.push(index.size)
    invariant(index.size<=codes.length,'CDF dictionary too large '+index.size)
    const used=codes.slice(0,index.size)
    const choose=l.add(8,range(m.bins).map(u=>{
       const low=Math.ceil(10000*u/m.bins),high=Math.ceil(10000*(u+1)/m.bins)
       const result=distributions.map(cuts=>{
          let k=0
          while(k<per&&cuts[k]<=u)k++
          return outcomes[k]
       })
       return reverse(l,used,result,[noise.slice(low,high),front,back,cond])
    }))
    const perm=permutation(10000,554231+761*t)
    const roll=table(l,noise[0],perm.map(j=>noise[j]))
    const pass=[...fields.get(m.masks[t]),roll,score,choose,update,renew].map(i=>l.add(l.items[i].type,l.items[i].parts))
    pass.forEach(i=>l.run(i));stages.push(pass)
 }
 return {states,prefix,stages,ctx:ctx[0],counts,dist:m.conditions*m.steps*nn}
}
export function render(c){
 const {l,f,alloc,txt,spec:m,field}=c
 const {front,back,pos}=txt
 const {ramps,banks}=paint(c)
 invariant(ramps.length===front.length&&banks.length*2===back.length,'Missing color banks')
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
 const subject=ramps.map(palette),scene=[...banks,...banks].map(palette)
 const pigments=[...colors.values()],empty=f.allocate(),x=alloc(m.w),y=alloc(m.h)
 const {states}=field,cond=c.proj.cond,token=range(m.symbols,field.ctx)
 // Each image has ONE sampled state array. States 0..7 index the scene
 // inks and states 8..15 index the subject inks. There is no compositing.
 l.run(l.add(8,states.map((g,j)=>reverse(l,front,subject.map(r=>j<8?empty:r[j-8]),[],[back,cond,token,g]))))
 l.run(l.add(8,states.map((g,j)=>reverse(l,back,scene.map(r=>j<8?r[j]:empty),[],[cond,token,g]))))
 l.run(lig(l,pigments.flatMap(g=>[[[g,empty],g],[[empty,g],g]])))
 l.run(l.multiple(new Map(pigments.map(g=>[g,[x[0],g,y[0]]]))))
 l.run(l.add(8,x.slice(1).map((g,i)=>reverse(l,[x[0]],[g],[],[pigments,y,cond,token,states,pos.filter((_,p)=>p%m.w===i+1)]))))
 l.run(l.add(8,y.slice(1).map((g,i)=>reverse(l,[y[0]],[g],[],[cond,token,states,pos.slice((i+1)*m.w,(i+2)*m.w)]))))
 const xs=new Map(x.map((id,i)=>[id,f.scale*i])),ys=new Map(y.map((id,i)=>[id,-f.scale*i]))
 return {gpos:positionTables(pigments,xs,ys),ramps,banks,colors:Object.fromEntries(colors),x,y,square}
}
