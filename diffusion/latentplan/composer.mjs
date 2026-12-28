// Finite text parser and GSUB ancestral controller. The six input digits are
// quantiles, never slot IDs, positions, attributes, or pointers into the fields.
import {Bytes,range,invariant} from '../../glyph/binary.mjs'
import {scatter,typedSingles} from '../engine/columns.mjs'
import {tileCounter} from '../engine/address.mjs'
import {lig,table,reverse} from '../type.mjs'

export function compose(c,meta,u16,{glyph,codes,bar,pending,T,Q},plan,alphabet) {
 const {l,alloc,expand,run,drop}=c
 const {A,W,R,mix,composition:dictionary,w,h}=meta
 const {subjects,settings,defaults}=dictionary
 const N=w*h, actions=['fishing','flying','reading','playing guitar']
 const actorCodes=u16('actors.u16'),worldCodes=u16('worlds.u16'),fusion=u16('fusion.u16')
 const alternatives=u16('heads.u16'),side=plan.side,extent=9*side*side
 invariant(actorCodes.length===A*N&&worldCodes.length===W*N&&fusion.length===R*(mix+1),'Field size')
 invariant(alternatives.length===A*extent&&Q===32,'Local field shape')
 const heads=alloc(subjects.length),solo=alloc(heads.length)
 const worlds=alloc(settings.length),activities=alloc(actions.length*worlds.length)
 const variants=[]
 for(const [i,s] of subjects.entries()){
   for(const form of s.forms){
     invariant(form.startsWith('a ')&&defaults[form]===defaults[s.phrase],'Ambiguous default')
     for(const article of ['the ','a ','']){
       const key=[...article+form.slice(2)].map(glyph)
       invariant(key.length<64,'Long subject phrase')
       variants.push([[...key,bar],solo[i]],[[...key,glyph(' ')],heads[i]])
     }
   }
 }
 run(lig(l,variants))
 run(lig(l,settings.flatMap((s,i)=>s.forms.map(k=>[[...[...k].map(glyph),bar],worlds[i]]))))
 expand(solo.map((g,i)=>[g,[heads[i],worlds[defaults[subjects[i].phrase]]]]))
 const actionRows=actions.map((_,i)=>table(l,worlds[0],activities.slice(i*16,i*16+16)))
 run(scatter(l,heads[0],subjects.map(s=>actionRows[actions.indexOf(s.action)]),1))

 // [prompt, activity, mode, design, slot, tint, shift, camera, head]
 const modes=alloc(4),digits=[32,64,32,64,64,64].map(alloc)
 const modeMap=l.single(new Map([...'AFHM'].map((v,i)=>[codes[alphabet.indexOf(v)],modes[i]])))
 const actionsAt=[[2,modeMap],...digits.map((g,i)=>[3+i,table(l,codes[0],g.slice(0,32))])]
 run(l.chain([heads,activities,...Array(7).fill(codes)],actionsAt))
 for(const j of [1,3,4,5]){
   const q=digits[j],op=[0,1].map(k=>table(l,q[0],q.slice(32*k,32*(k+1))))
   // F/H lock pose direction, hip and sky. A/F preserve the original eye.
   const select=j===5?[1,1,0,0]:[0,1,1,0]
   run(scatter(l,modes[0],select.map(k=>op[k]),1+j))
 }
 const design=alloc(subjects.length*4),slot=alloc(A),camera=alloc(7*32+1)
 const header=[A,7,W,plan.maps.length].map(alloc)
 const [actor,shift,sky,head]=header
 const [d,v,t,x,s,z]=digits
 const indexed=(ids,targets,src)=>[src[0],ids.map(i=>targets[i])]
 const planner=range(A).map(i=>{
   const row=[indexed(plan.tint[i],actor,t),indexed(plan.shift[i],shift,x),indexed(plan.head[i],head,z)]
   if(i<7)row.push([s[0],[...camera.slice(i*32,i*32+32),...Array(32).fill(camera.at(-1))]])
   if(i<design.length)row.push(indexed(plan.slot[i],slot,v))
   if(i<subjects.length)row.push(indexed(plan.design[i],design,d))
   if(i<activities.length)row.push(indexed(plan.camera[i],sky,camera))
   return row
 })
 const choices=typedSingles(l,planner)
 const apply=(src,offset)=>run(scatter(l,src[0],choices.slice(0,src.length),offset))
 apply(heads,3)
 apply(design,1)
 apply(slot,1)
 apply(slot,2)
 apply(shift,1)
 apply(activities,6)
 apply(actor,3)
 drop([...heads,...activities,...modes,...design,...slot])
 c.selector={headers:header.map(ids=>[ids[0],ids.length]),passes:l.main.length,
             items:l.items.map(row=>({...row,parts:row.parts.slice()}))}
 // The four header donors are selected actor, horizontal location, sky, and eye route.
 run(lig(l,codes.flatMap((a,i)=>codes.map((b,j)=>[[a,b],pending[Math.floor(i*T/32)*Q+j]]))))
 const copies=alloc(4),wall=alloc(1)[0],addr=alloc(N),back=alloc(N),raw=alloc(N)
 const shifted=alloc(N+1),fore=alloc(N+1+extent)
 const marks=header.map(g=>alloc(g.length))
 const [actors,positions,skies,headsAt]=marks
 const start=alloc(A),priors=alloc(R),worldR=alloc(R),local=alloc(mix+1)
 const col=alloc(w),line=alloc(h),steps=ids=>ids.map(g=>l.single(new Map([[ids[0],g]])))
 expand(pending.map(g=>[g,[col[0],line[0],g]]))
 run(tileCounter(l,col,steps(col)));run(tileCounter(l,line,steps(line),col[0]))
 run(lig(l,addr.map((g,i)=>[[col[i%w],line[Math.floor(i/w)]],g])))
 expand(addr.map((g,i)=>[g,[...copies,back[i],raw[i]]]))
 const label=k=>k<R?priors[k]:local[k-R]
 const rows=range(R).map(i=>{
   const lo=i*(mix+1)
   const row=[[local[0],Array.from(fusion.subarray(lo,lo+mix+1),k=>priors[k])]]
   for(const [j,ids] of marks.entries()) if(i<ids.length)row.push([copies[j],[ids[i]]])
   if(i<positions.length)row.push([raw[0],range(N).map(k=>{
     const x=k%w-(i-3)
     return shifted[x<0||x>=w?N:k-(i-3)]
   })])
   if(i<headsAt.length){
     const [alt,left,top]=plan.maps[i]
     row.push([shifted[0],range(N+1).map(k=>{
       const x=k%w-left,y=Math.floor(k/w)-top
       if(k===N||alt<0||x<0||x>=side||y<0||y>=side)return fore[k]
       return fore[N+1+alt*side*side+y*side+x]
     })])
   }
   if(i<A)row.push([fore[0],[...Array.from(actorCodes.subarray(i*N,(i+1)*N),label),
                              local[0],...Array.from(alternatives.subarray(i*extent,(i+1)*extent),label)]])
   if(i<W)row.push([back[0],Array.from(worldCodes.subarray(i*N,(i+1)*N),k=>worldR[k])])
   return row
 })
 const children=typedSingles(l,rows)
 const child=(src,delta)=>scatter(l,src[0],children.slice(0,src.length),delta)
 for(const src of header)run(l.chain([src],[[0,child(src,4)]]))
 drop(header.flat())
 for(const src of marks)run(l.chain([src],[[0,child(src,7)]]))
 // [actor, position, sky, head, back, raw, pending] per token.
 const atRows=back.filter((_,i)=>i%w===0)
 run(l.add(8,[reverse(l,actors,start,[],[positions,skies,headsAt,atRows])]))
 run(child(positions,4));run(child(headsAt,2))
 run(child(actors,5));run(child(start,5));run(child(skies,2))
 drop(marks.flat())
 run(child(worldR,1));drop(worldR)
 expand(start.map(g=>[g,[priors[0],wall]]),2600)
 return {priors,wall}
}
