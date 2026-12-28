// Independent phrase and setting selectors, then per-site inference.
// Input text contains the prompt and random digits, never numeric poses,
// patch assignments, coordinates or literal scene identifiers.
import {range,invariant} from '../../glyph/binary.mjs'
import {scatter,typedSingles} from '../family/columns.mjs'
import {tileCounter} from '../family/address.mjs'
import {lig,reverse,table} from '../type.mjs'
const defaultsForActions=['fishing','flying','reading','playing guitar']
export function compose(c,meta,u16,{glyph,codes,bar,pending,T,Q}) {
 const {l,f,alloc,expand,run,drop}=c
 const {A,W,R,mix,composition:dictionary,w,h}=meta
 const {subjects,settings,defaults}=dictionary
 const actions=dictionary.actions||defaultsForActions
 const N=w*h
 invariant(A===16*subjects.length&&W===settings.length*actions.length*4&&settings.length===16&&R>=A+W,'Unexpected dispatch width')
 const heads=alloc(subjects.length),solo=alloc(heads.length)
 const worlds=alloc(settings.length),activities=alloc(actions.length*worlds.length)
 const variants=[]
 // The expanded grammar shares entire word tokens. Keep the trailing
 // delimiter, so a complete noun phrase and a prefix remain distinct.
 const chunks=new Map()
 if(dictionary.articles){
    const vocab=new Set([...subjects,...settings].flatMap(s=>s.forms.flatMap(t=>t.split(' '))))
    for(const a of dictionary.articles)if(a)vocab.add(a.trim())
    const entries=[]
    for(const t of vocab)for(const end of [' ','|']){
        const id=f.allocate()
        chunks.set(t+end,id)
        entries.push([[[...t].map(glyph),end===' '?f.space:bar].flat(),id])
    }
    run(lig(l,entries))
 }
 const spell=(text,ended)=>{
    if(!chunks.size)return [...text].map(glyph).concat(ended?bar:f.space)
    const tokens=text.split(' ')
    return tokens.map((t,i)=>{
        const g=chunks.get(t+(ended&&i===tokens.length-1?'|':' '))
        invariant(g!==undefined,'Unknown lexical token '+t)
        return g
    })
 }
 for(const [i,s] of subjects.entries()){
    for(const form of s.forms){
       invariant(form.startsWith('a ')&&defaults[form]===defaults[s.phrase],'Ambiguous default')
       for(const article of (dictionary.articles||['the ','a ',''])){
           const text=article+form.slice(2)
           const key=spell(text,true)
           invariant(key.length<=64,'Long subject phrase')
           variants.push([key,solo[i]],[spell(text,false),heads[i]])
       }
    }
 }
 run(lig(l,variants))
 run(lig(l,settings.flatMap((s,i)=>s.forms.map(k=>[spell(k,true),worlds[i]]))))
 expand(solo.map((g,i)=>[g,[heads[i],worlds[defaults[subjects[i].phrase]]]]))
 const actionRows=actions.map((_,i)=>table(l,worlds[0],activities.slice(i*16,i*16+16)))
 run(scatter(l,heads[0],subjects.map(s=>actionRows[actions.indexOf(s.action)]),1))
 // Lower four bits choose style and gesture, plus a matched orientation.
 // The fifth bit switches between two learned sky layouts.
 const choice=alloc(16),encoded=alloc(activities.length*32)
 const header=alloc(A+W),a0=header.slice(0,A),b0=header.slice(A)
 run(lig(l,activities.flatMap((g,i)=>codes.map((u,k)=>[[g,u],encoded[i*32+k]]))))
 expand(encoded.map((g,i)=>{
     const n=i%16,world=Math.floor(i/32)*4+Number(n>=10)+(i%32>=16?2:0)
     return [g,[choice[n],b0[world]]]
 }),3000)
 run(lig(l,heads.flatMap((g,i)=>choice.map((q,k)=>[[g,q],a0[i*16+k]]))))
 c.selector={first:header[0],a:A,w:W,passes:l.main.length,items:l.items.length}
 if(!u16)return
 const actorCodes=u16('actors.u16'),worldCodes=u16('worlds.u16'),fusion=u16('fusion.u16')
 const pool=meta.boundaryRows||0
 const route=pool?u16('route.u16'):null
 invariant(actorCodes.length===A*N&&worldCodes.length===W*N&&fusion.length===(pool?pool*mix:R*(mix+1)),'Field size mismatch')
 if(pool)invariant(pool<=A+W&&route.length===R&&route.every(i=>i<pool),'Bad boundary pooling')
 run(lig(l,codes.flatMap((a,i)=>codes.map((b,j)=>[[a,b],pending[Math.floor(i*T/32)*Q+j]]))))
 const [copy,wall]=alloc(2),addr=alloc(N),back=alloc(N),fore=alloc(N)
 const markers=alloc(A+W),actors=markers.slice(0,A),skies=markers.slice(A),start=alloc(A)
 const priors=alloc(R),localWorld=pool?Array.from(new Set(worldCodes)).sort((a,b)=>a-b):range(R)
 const worldR=alloc(localWorld.length),local=alloc(mix+1)
 const skyGlyphs=[]
 for(const [i,key] of localWorld.entries())skyGlyphs[key]=worldR[i]
 const x=alloc(w),y=alloc(h),steps=ids=>ids.map(g=>l.single(new Map([[ids[0],g]])))
 expand(pending.map(g=>[g,[x[0],y[0],g]]))
 run(tileCounter(l,x,steps(x)))
 run(tileCounter(l,y,steps(y),x[0]))
 run(lig(l,addr.map((g,i)=>[[x[i%w],y[Math.floor(i/w)]],g])))
 expand(addr.map((g,i)=>[g,[copy,copy,back[i],fore[i]]]),2200)
 // Child rows share a lookup slot when the destination alphabets are
 // disjoint. Only a guarded, typed parent may request a child lookup.
 const rows=range(pool?Math.max(pool,A+W):R).map(i=>{
     const size=pool?mix:mix+1
     const begin=i*size
     const row=pool&&i>=pool?[]:[[local[pool?1:0],Array.from(fusion.subarray(begin,begin+size),k=>priors[k])]]
     if(i<markers.length)row.push([copy,[markers[i]]])
     if(i<A)row.push([fore[0],Array.from(actorCodes.subarray(i*N,(i+1)*N),k=>k<R?priors[k]:local[k-R])])
     if(i<W)row.push([back[0],Array.from(worldCodes.subarray(i*N,(i+1)*N),k=>skyGlyphs[k])])
     return row
 })
 const children=typedSingles(l,rows)
 const donate=children.slice(0,markers.length)
 // Class zero is required in the skipped positions of a class rule.
 // Keep the two consecutive donors in distinct classes, one pass each.
 for(const [src,idx] of [[a0,donate.slice(0,A)],[b0,donate.slice(A)]])
    run(l.chain([src],[[0,scatter(l,src[0],idx,2)]]))
 drop(header)
 for(const [src,idx] of [[actors,donate.slice(0,A)],[skies,donate.slice(A)]])
    run(l.chain([src],[[0,scatter(l,src[0],idx,5)]]))
 // [actor, world, back address, fore address, reveal/quantile] per site.
 const atRows=back.filter((_,i)=>i%w===0)
 run(l.add(8,[reverse(l,actors,start,[],[skies,atRows])]))
 run(scatter(l,actors[0],children.slice(0,A),3))
 run(scatter(l,start[0],children.slice(0,A),3))
 run(scatter(l,skies[0],children.slice(0,W),1))
 drop(markers)
 // Pure foreground priors are already final. The remaining sites use a
 // background or a learned foreground/background product assignment.
 if(pool){
    // Only partially visible tiles need the pooled product. A completely
    // transparent foreground carries the exact world ID past this pass.
    run(l.add(8,[reverse(l,worldR,localWorld.map(k=>priors[k]),[],[local[0]])]))
    drop([local[0]])
    // The character markers were deleted above. Reuse that dead alphabet.
    const pooled=markers.slice(0,pool)
    run(table(l,worldR[0],localWorld.map(k=>pooled[route[k]])))
    run(scatter(l,pooled[0],children.slice(0,pool),1))
    drop(pooled)
 } else {
    run(scatter(l,worldR[0],children,1))
    drop(worldR)
 }
 expand(start.map(g=>[g,[priors[0],wall]]),2600)
 return {priors,wall}
}
