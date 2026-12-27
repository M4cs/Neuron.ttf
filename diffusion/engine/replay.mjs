import { typedSingles } from './columns.mjs'
// A PLAY variation can keep successive denoiser states in a second
// alphabet and print them below each other. Each source pixel still
// goes through the sampler exactly once. No frame cache is embedded.
import {Bytes,range,invariant} from '../../glyph/binary.mjs'

export function axis(l,f,prefix,stages,suffix,strip=null){
 const n=stages.length,options=n+Number(!!strip)
 f.playhead=n
 const raw=l.build()
 const v=new Bytes().words([1,0]).u32(options)
 const refs=range(options).map(()=>[v.ref32(),v.ref32()])
 const start=i=>Math.max(-16384,Math.round((i-.5-n)*16384/n))
 for(let i=0;i<options;i++){
    const [condition,sub]=refs[i]
    v.set32(condition,v.length)
    v.u16(1).u32(6).words([1,0,...(i===n?[8192,16384]:[start(i),start(i+1)-1])])
    v.set32(sub,v.length)
    v.words([1,0,1,0]).u32(12)
    const ops=i===n?strip:[...prefix,...stages.slice(0,i).flat(),...suffix]
    v.words([0,ops.length,...ops])
 }
 const u16=i=>256*raw[i]+raw[i+1]
 return new Bytes().u32(0x10001).words([u16(4)+4,u16(6)+4,u16(8)+4]).u32(raw.length+4)
    .blob(raw.slice(10)).blob(v.finish()).finish()
}

// ContextSubst 2 and ContextPos 2 share the same binary structure.
// Each first-glyph class can apply a sequence of actions at fixed positions.
function series(l, type, alphabet, classes, rows) {
 const b=new Bytes().u16(2),cover=b.ref16(),def=b.ref16()
 const n=rows.length
 const first=alphabet[0],last=alphabet.at(-1)
 invariant(last===first+alphabet.length-1&&classes.length===alphabet.length,'Noncontiguous series')
 b.u16(n+1).u16(0)
 const refs=rows.map(()=>b.ref16())
 rows.forEach((actions,i)=>{
    const span=actions.at(-1)[0]
    b.set16(refs[i],b.length).words([1,4,span+1,actions.length]).zero(2*span)
    for(const pair of actions)b.words(pair)
 })
 b.set16(def,b.length).words([1,first,classes.length]).words(classes)
 b.set16(cover,b.length).words([2,1,first,last,0])
 return l.add(type,[b.finish()])
}

function spread(l,first,ids,count,delta){
 const alphabet=range(ids.length,first),classes=range(ids.length,1)
 return series(l,5,alphabet,classes,ids.map(id=>range(count).map(j=>[delta+j,id])))
}

// All pigments are zero advance. Position each series with two class
// lookups keyed by one site marker instead of two markers per frame.
export function filmPositions(l,c,pigments){
 const {spec:m,field,f,film}=c
 const n=field.saves.length
 const first=pigments[0],last=pigments.at(-1)
 invariant(last-first+1===pigments.length,'Noncontiguous ink palette')
 function single(axis,value){
    const b=new Bytes().words([1,8,axis,value,2,1,first,last,0])
    return l.add(1,[b.finish()])
 }
 const x=range(m.w).map(i=>single(1,f.scale*i))
 const y=range(m.h*n).map(i=>single(2,-f.scale*i))
 const horiz=x.map(id=>range(n).map(j=>[j+1,id]))
 const vert=range(m.h).map(i=>range(n).map(j=>[j+1,y[(n-1-j)*m.h+i]]))
 l.run(series(l,7,film,film.map((_,i)=>1+i%m.w),horiz))
 l.run(series(l,7,film,film.map((_,i)=>1+Math.floor(i/m.w)),vert))
}

export function stripe(c,{subject,scene,token}){
 const {l,f,field,txt,spec:m}=c
 const {front,back,noise,pos}=txt
 const {history,saves,prefix,stages}=field
 const n=saves.length
 invariant(n&&m.h*n*f.scale<32768,'Replay row out of range')
 c.film=c.proj.scratch.slice(0,pos.length)
 invariant(c.film.length===pos.length,'Missing strip positions')
 const start=l.main.length
 function expand(ids,size,values){
    const parts=[]
    for(let i=0;i<ids.length;i+=size){
        l.multiple(new Map(ids.slice(i,i+size).map((g,j)=>[g,values(g,i+j)])))
        parts.push(...l.items.pop().parts)
    }
    l.run(l.add(2,parts))
 }
 const drop=ids=>expand(ids,9000,()=>[])
 drop([...noise,...c.proj.cond,...token])
 // Every site has a subject palette, a scene palette and n successive
 // states ordered newest first. The clock is implicit in their order.
 // The original noise alphabet is free for temporary palette identifiers.
 const page=64,k=Math.ceil(front.length/page)
 const hi=noise.slice(0,k),lo=noise.slice(k,k+page)
 const tmp=noise.slice(k+page,k+page+k*8)
 invariant(tmp.length===8*k,'Insufficient palette scratch space')
 expand(front,4000,(_,i)=>[hi[Math.floor(i/page)],lo[i%page]])
 // The two subject digits each control one contextual write over the
 // entire run of states. The first child leaves background states alone.
 // The last dispatch handles only those untouched states.
 // Both state classes are present when the first two lookups run.
 // Keep these child sets in separate slots so unselected states pass
 // through unchanged until the matching palette arrives.
 const selectors=typedSingles(l,[
    ...hi.map((_,i)=>[[history[8],tmp.slice(8*i,8*i+8)]]),
    ...lo.map((_,j)=>[[tmp[0],hi.flatMap((_,i)=>subject[i*page+j]??subject[0])]]),
    ...scene.map(values=>[[history[0],values]])
 ])
 l.run(spread(l,hi[0],selectors.slice(0,k),n,3))
 l.run(spread(l,lo[0],selectors.slice(k,k+page),n,2))
 l.run(spread(l,back[0],selectors.slice(k+page),n,1))
 drop([...hi,...lo,...back])
 // One invisible marker positions the entire series. Shift each donor to
 // the site that follows it, supplying the first from the text header.
 expand(pos,5000,(_,i)=>i+1===pos.length?[]:[c.film[i+1]])
 l.run(l.multiple(new Map([[txt.head,[txt.head,c.film[0]]]])))
 const body=l.main.splice(start)
 return [...prefix,...saves.filter(row=>row.step===0).map(r=>r.id),
    ...stages.flatMap((ops,i)=>[...ops,...saves.filter(row=>row.step===i+1).map(r=>r.id)]),...body]
}
