// Independent phrase and setting selectors, then per-site inference.
// Input text contains the prompt and random digits, never numeric poses,
// patch assignments, coordinates or literal scene identifiers.
import {paged} from './paged.mjs'
import {loose} from './loose.mjs'
import {range,invariant} from '../../glyph/binary.mjs'
import {scatter,typedSingles} from '../engine/columns.mjs'
import {tileCounter} from '../engine/address.mjs'
import {lig,reverse,table} from '../type.mjs'
const defaultsForActions=['fishing','flying','reading','playing guitar']
export function compose(c,meta,u16,{glyph,codes,bar,pending,T,Q}) {
 const {l,f,alloc,expand,run,drop}=c
 const {A,W,R,mix,composition:dictionary,w,h}=meta
 const {subjects,settings,defaults}=dictionary
 const actions=dictionary.actions||defaultsForActions
 const N=w*h
 const routing=dictionary.routing
 const styles=routing?routing.slots*routing.climates:16
 const worldCount=routing?routing.worlds:4
 if(routing?.direct){
    const {actorIds,worldIds,climate}=routing
    invariant(actorIds.length===subjects.length&&worldIds.length===actions.length*settings.length&&climate.length===settings.length,'Wrong direct route shape')
    invariant(actorIds.every(row=>row.length===styles&&row.every(i=>i>=0&&i<A))&&worldIds.every(row=>row.length===worldCount&&row.every(i=>i>=0&&i<W)),'Control outside bank')
    invariant((R>=A+W||meta.dense&&meta.pages)&&!c.outputGroup,'Unexpected direct route size')
 } else invariant(A===styles*subjects.length&&W===settings.length*actions.length*worldCount&&(routing||settings.length===16)&&R>=A+W,'Unexpected dispatch width')
 const packed=!!routing?.packed
 const early=packed?alloc(A+W):null
 const junk=packed?f.allocate():null
 if(dictionary.dyes)c.tints=alloc(dictionary.dyes.length)
 if(dictionary.stencil)c.stamps=[alloc(dictionary.stencil.count),alloc(dictionary.stencil.count)]
 if(dictionary.loose?.binding)c.toolTints=alloc(dictionary.dyes.length)
 if(dictionary.loose?.binding?.amounts)c.amounts=alloc(dictionary.loose.binding.amounts.length)
 const scratch=f.glyphs.length
 const heads=alloc(subjects.length),solo=alloc(heads.length)
 const worlds=alloc(settings.length),activities=alloc(actions.length*worlds.length)
 if(dictionary.loose){
    invariant(packed&&routing.direct,'Free parser requires shared direct controls')
    loose(c,dictionary,{glyph,bar,solo,heads,worlds})
 } else {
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
 // Share the article + leading word. This keeps the individual
 // LigatureSet records within 16-bit offsets for larger grammars.
 const prefixes=new Map()
 if(routing?.direct){
    const starts=new Set(subjects.flatMap(s=>s.forms.map(t=>t.split(' ')[1])))
    const entries=[]
    for(const a of dictionary.articles.filter(Boolean))for(const word of starts){
       const first=chunks.get(a),next=chunks.get(word+' ')
       const key=f.allocate()
       prefixes.set(first+'/'+next,key)
       entries.push([[first,next],key])
    }
    run(lig(l,entries))
 }
 const spell=(text,ended)=>{
    if(!chunks.size)return [...text].map(glyph).concat(ended?bar:f.space)
    const tokens=text.split(' ')
    const ids=tokens.map((t,i)=>{
        const g=chunks.get(t+(ended&&i===tokens.length-1?'|':' '))
        invariant(g!==undefined,'Unknown lexical token '+t)
        return g
    })
    if(!prefixes.size)return ids
    const result=[]
    for(let i=0;i<ids.length;i++){
        const combined=prefixes.get(ids[i]+'/'+ids[i+1])
        result.push(combined??ids[i])
        if(combined)i++
    }
    return result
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
 if(packed){
    // Restrict nouns to the beginning. An object named "beach" or
    // "moon" in the setting must stay available to the world reader.
    const keys=[...new Set(variants.map(([g])=>g[0]))]
    const initial=alloc(keys.length)
    const starts=new Map(keys.map((k,j)=>[k,initial[j]]))
    run(l.single(starts))
    run(l.add(8,[reverse(l,initial,keys,[range(f.glyphs.length)])]))
    for(const [v] of variants)v[0]=starts.get(v[0])
 }
 run(lig(l,variants))
 run(lig(l,settings.flatMap((s,i)=>s.forms.map(k=>[spell(k,true),worlds[i]]))))
 expand(solo.map((g,i)=>[g,[heads[i],worlds[defaults[subjects[i].phrase]]]]))
 if(routing?.direct){
    // A suffix alone cannot form an image for an unsupported sentence.
    const invalid=f.allocate()
    run(l.add(8,[reverse(l,heads,heads.map(()=>invalid),[range(f.glyphs.length)])]))
 }
 }
 const actionRows=actions.map((_,i)=>table(l,worlds[0],activities.slice(i*worlds.length,(i+1)*worlds.length)))
 run(scatter(l,heads[0],subjects.map(s=>actionRows[actions.indexOf(s.action)]),1))
 // Lower four bits choose style and gesture, plus a matched orientation.
 // The fifth bit switches between two learned sky layouts.
 const choice=alloc(styles),encoded=alloc(routing?.direct?0:activities.length*32)
 const header=early??alloc(A+W),a0=header.slice(0,A),b0=header.slice(A)
 if(routing?.direct){
    // A single word can serve many camera/pose combinations. Select its
    // world and climate independently, without allocating 32 copies of
    // each activity or duplicating fields for equivalent controls.
    const climates=alloc(routing.climates),trash=f.allocate()
    expand(activities.map((g,i)=>[g,[climates[routing.climate[i%worlds.length]],g]]))
    run(l.add(8,range(worldCount).map(k=>reverse(l,activities,activities.map((_,i)=>b0[routing.worldIds[i][k]]),[],
       [codes.filter((g,s)=>Math.floor(s/routing.slots)%worldCount===k)]))))
    run(l.add(8,range(routing.slots).map(k=>reverse(l,climates,climates.map((_,i)=>choice[i*routing.slots+k]),[],
       [b0,codes.filter((g,s)=>s%routing.slots===k)]))))
    run(l.add(8,[reverse(l,codes,codes.map(()=>trash),[b0])]))
    drop([trash])
    run(lig(l,heads.flatMap((g,i)=>choice.map((q,k)=>[[g,q],a0[routing.actorIds[i][k]]]))))
 } else {
 run(lig(l,activities.flatMap((g,i)=>codes.map((u,k)=>[[g,u],encoded[i*32+k]]))))
 expand(encoded.map((g,i)=>{
     if(routing){
        // Pose and lighting share a slot across nouns, with a separate
        // landscape style. Light and viewpoint come from shaped words.
        const env=Math.floor(i/32),slot=i%32
        const a=(env%routing.climates)*routing.slots+slot%routing.slots
        const b=env*worldCount+Math.floor(slot/routing.slots)%worldCount
        return [g,[choice[a],b0[b]]]
     }
     const n=i%16,world=Math.floor(i/32)*4+Number(n>=10)+(i%32>=16?2:0)
     return [g,[choice[n],b0[world]]]
 }),3000)
 run(lig(l,heads.flatMap((g,i)=>choice.map((q,k)=>[[g,q],a0[i*styles+k]]))))
 }
 if(packed){
    // Remap residual words to an inert glyph. Every live sequence now
    // uses only header + tape, so blank parser slots are recyclable.
    const top=f.glyphs.length
    for(let g=scratch;g<top;g+=30000)run(table(l,g,range(Math.min(30000,top-g)).map(()=>junk)))
    invariant(f.glyphs.slice(scratch).every(g=>!g.rects.length&&!g.advance),'Live outline in parser range')
    f.glyphs.length=scratch
    c.selectorTop=top
 }
 c.selector={first:header[0],a:A,w:W,passes:l.main.length,items:l.items.length}
 if(!u16){if(c.tints)drop(c.tints);if(c.stamps)drop(c.stamps.flat());return}
 const actorCodes=u16('actors.u16'),worldCodes=u16('worlds.u16'),fusion=u16('fusion.u16')
 const pool=meta.boundaryRows||0
 const route=pool?u16('route.u16'):null
 invariant(actorCodes.length===A*N&&worldCodes.length===W*N&&fusion.length===(pool?pool*mix:R*(mix+1)),'Field size mismatch')
 if(pool)invariant(pool<=A+W&&route.length===R&&route.every(i=>i<pool),'Bad boundary pooling')
 let live=codes
 if(routing?.direct){
    // Only activate digits following a header and continue through the
    // contiguous tape. Rejection is cheap and does not paint a suffix.
    live=alloc(codes.length)
    const mark=l.single(new Map(codes.map((g,i)=>[g,live[i]])))
    run(l.chain([codes],[[0,mark]],[[...b0,...live]]))
 }
 run(lig(l,live.flatMap((a,i)=>live.map((b,j)=>[[a,b],pending[Math.floor(i*T/32)*Q+j]]))))
 if(meta.pages)return paged(c,meta,u16,{header,a0,b0,pending})
 const [copy,wall]=alloc(2),addr=alloc(N),back=alloc(N),fore=alloc(N)
 const donateWorld=packed?f.allocate():copy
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
 expand(addr.map((g,i)=>[g,[copy,donateWorld,back[i],fore[i]]]),2200)
 // Child rows share a lookup slot when the destination alphabets are
 // disjoint. Only a guarded, typed parent may request a child lookup.
 const rows=range(pool?Math.max(pool,packed?Math.max(A,W):A+W):R).map(i=>{
     const size=pool?mix:mix+1
     const begin=i*size
     const row=pool&&i>=pool?[]:[[local[pool?1:0],Array.from(fusion.subarray(begin,begin+size),k=>priors[k])]]
     if(packed){
        if(i<A)row.push([copy,[actors[i]]])
        if(i<W)row.push([donateWorld,[skies[i]]])
     } else if(i<markers.length)row.push([copy,[markers[i]]])
     if(i<A){
        const values=Array.from(actorCodes.subarray(i*N,(i+1)*N),k=>k<R?priors[k]:local[k-R])
        if(!meta.sparse)row.push([fore[0],values])
        else {
           // Skip transparent spans. Each additional SingleSubst range
           // costs three words. Shorter runs stay in the dense payload.
           let first=0
           for(let p=0;p<N;){
             if(values[p]!==local[0]){p++;continue}
             let end=p+1
             while(end<N&&values[end]===local[0])end++
             if(end-p>3||end===N||!p){
               if(p>first)row.push([fore[first],values.slice(first,p)])
               first=end
             }
             p=end
           }
           if(first<N)row.push([fore[first],values.slice(first)])
        }
     }
     if(i<W)row.push([back[0],Array.from(worldCodes.subarray(i*N,(i+1)*N),k=>skyGlyphs[k])])
     return row
 })
 const children=typedSingles(l,rows)
 const donate=packed?[...children.slice(0,A),...children.slice(0,W)]:children.slice(0,markers.length)
 // Class zero is required in the skipped positions of a class rule.
 // Keep the two consecutive donors in distinct classes, one pass each.
 for(const [src,idx] of [[a0,donate.slice(0,A)],[b0,donate.slice(A)]])
    run(l.chain([src],[[0,scatter(l,src[0],idx,2)]]))
 if(c.outputGroup){
    const keys=dictionary.subjects.map(row=>c.outputGroup.names.indexOf(row.actor))
    invariant(keys.every(i=>i>=0),'Missing noun routing')
    run(table(l,a0[0],a0.map((g,i)=>c.outputGroup.ids[keys[Math.floor(i/styles)]])))
    drop(b0)
 } else drop(header)
 for(const [src,idx] of [[actors,donate.slice(0,A)],[skies,donate.slice(A)]])
    run(l.chain([src],[[0,scatter(l,src[0],idx,5)]]))
 // [actor, world, back address, fore address, reveal/quantile] per site.
 const atRows=back.filter((_,i)=>i%w===0)
 run(l.add(8,[reverse(l,actors,start,[],[skies,atRows])]))
 run(scatter(l,actors[0],children.slice(0,A),3))
 run(scatter(l,start[0],children.slice(0,A),3))
 if(meta.sparse)run(table(l,fore[0],fore.map(()=>local[0])))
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
