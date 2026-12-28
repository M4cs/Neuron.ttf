// Hierarchical masked generation. The first two layers sample a graph of
// appearance codes. No input character carries a location or a pixel value.
// A conditional patch posterior follows in the ordinary PLAY pass sequence.
import {range,invariant} from '../../glyph/binary.mjs'
import {tileCounter} from '../engine/address.mjs'
import {scatter,typedSingles} from '../engine/columns.mjs'
import {lig,reverse,table} from '../type.mjs'

export function film(c,prior,{glyph,codes,bar,pending,T,Q,clusters,read}){
 const {l,f,run,alloc,expand,drop}=c
 const {w,h,R,prompts,root}=prior
 const ring=prior.ring,{V,S,M}=ring
 const N=w*h,U=ring.latents??V*prompts.length,P=V*U
 invariant(S===6&&clusters.length===P*N,'Photographic ring size')
 const heads=alloc(prompts.length),styles=alloc(ring.even.length),nodes=alloc(U),pairs=alloc(P),backgrounds=alloc(M)
 const words=Array.from('abcdefghijklmnopqrstuvwxyz',glyph),tail=alloc(26),stop=f.allocate()
 const wordmap=new Map(Object.entries(ring.words).map(([k,v])=>[k,heads[v]]))
 const env=alloc(ring.atmospheres.length+1),nil=env[0],lights=env.slice(1)
 for(const [word,i] of Object.entries(ring.sky))wordmap.set(word,lights[i])
 // Tokenize whole words. Preserve the first matching subject and setting.
 expand([[bar,[f.space,stop]]])
 run(l.add(8,[reverse(l,words,tail,[words])]))
 run(lig(l,Array.from(wordmap,([s,g])=>[[glyph(s[0]),...Array.from(s.slice(1),v=>tail[v.charCodeAt(0)-97]),f.space],g])))
 drop([...words,...tail,f.space])
 const no=f.allocate(),junk=f.allocate()
 const who=[no,...heads]
 expand([...heads.map(k=>[k,[k,nil]]),...lights.map(k=>[k,[no,k]]),[stop,[no,nil]]])
 run(l.add(8,heads.map(k=>reverse(l,[no],[k],[],[env,[k]]))))
 run(l.add(8,lights.map(k=>reverse(l,[nil],[k],[],[who,[k]]))))
 run(l.add(8,[reverse(l,who,who.map(()=>junk),[env])]))
 run(l.add(8,[reverse(l,env,env.map(()=>junk),[[junk]])]))
 drop([junk])
 // One global appearance mode. Noise positions 1..6 sample structure.
 // Position 7 chooses the photographic environment. All other pairs are
 // independent reveal-time and quantile values for the local diffusion.
 const climate=alloc(M),extra=f.allocate()
 const sky=env.map((k,i)=>table(l,codes[0],ring.background[i].map(v=>climate[v])))
 run(scatter(l,env[0],sky,S+2))
 if(ring.byScene){
    // The word channel reweights the learned distribution over styles,
    // leaving the editor unaware of any visual control ID.
    const requests=alloc(heads.length*env.length)
    run(lig(l,heads.flatMap((h,i)=>env.map((v,j)=>[[h,v],requests[i*env.length+j]]))))
    const sample=ring.byScene.flat().map(row=>table(l,codes[0],row.map(v=>styles[v])))
    run(scatter(l,requests[0],sample,1))
    drop([...requests,...env])
 }else{
    drop(env)
    run(lig(l,heads.flatMap((k,i)=>codes.map((g,j)=>[[k,g],styles[root[i][j]]]))))
 }
 // Sample even vertices conditioned on the global mode. Unseen vertices
 // keep a uniform quantile, not a guess at their eventual neighbor value.
 const odd=alloc(32)
 const leaf=table(l,codes[0],odd)
 for(let j=0;j<S;j++){
    const tables=j%2?styles.map(()=>leaf):styles.map((k,i)=>table(l,codes[0],ring.even[i][j/2].map(v=>nodes[v])))
    run(scatter(l,styles[0],tables,1+j))
 }
 drop(styles)
 // Duplicate the first code at the seam of the ring for the last bridge.
 const last=f.allocate(),tag=f.allocate()
 expand(climate.map((k,i)=>[k,[last,backgrounds[i],tag,extra]]))
 const clone=nodes.map(k=>table(l,last,[k]))
 run(l.add(6,nodes.map((k,i)=>l.rule([[last]],[[0,clone[i]]],[[k],odd,nodes,odd,nodes,odd]))))
 const intermediate=alloc(U*32)
 run(scatter(l,nodes[0],nodes.map((k,i)=>table(l,odd[0],intermediate.slice(32*i,32*i+32))),1))
 const convert=nodes.map((g,j)=>{
    const i0=Math.floor(j/V)*V
    const from=intermediate.slice(i0*32,(i0+V)*32)
    const to=from.map((k,i)=>nodes[ring.bridge[i0+Math.floor(i/32)][j%V][i%32]])
    return reverse(l,from,to,[],[[g]])
 })
 run(l.add(8,convert))
 // Adjacent sampled codes select an interpolated local posterior. Each
 // pair is broadcast once. Only the matching angular sector consumes it.
 const lhs=alloc(U),rhs=alloc(U)
 expand(nodes.map((k,i)=>[k,[rhs[i],lhs[i]]]))
 run(lig(l,lhs.flatMap((k,i)=>range(V).map(j=>[[k,rhs[Math.floor(i/V)*V+j]],pairs[i*V+j]]))))
 drop([...lhs,...rhs])
 run(lig(l,codes.flatMap((a,i)=>codes.map((b,j)=>[[a,b],pending[Math.floor(i*T/32)*Q+j]]))))
 const priors=alloc(R),addr=alloc(N),wall=f.allocate(),field=alloc(S),bg=f.allocate()
 const x=alloc(w),y=alloc(h),steps=ids=>ids.map(g=>l.single(new Map([[ids[0],g]])))
 expand(pending.map(k=>[k,[x[0],y[0],k]]))
 run(tileCounter(l,x,steps(x)))
 run(tileCounter(l,y,steps(y),x[0]))
 run(lig(l,addr.map((g,i)=>[[x[i%w],y[Math.floor(i/w)]],g])))
 const direction=read('direction.u16'),world=read('world.u16')
 invariant(direction.length===N&&world.length===M*N,'Invalid learned environment')
 // Compress the temporary alphabet by recycling the distribution IDs
 // once the imagery has been localized. 'tag'/'extra' pad the first record.
 expand(addr.map(g=>[g,[...field,bg,g]]),1500)
 const stride=S+3
 const slots=range(S).map(()=>alloc(P))
 for(let j=S-1;j>=0;j--)run(l.add(8,[reverse(l,pairs,slots[j],[],[j===S-1?backgrounds:slots[j+1]])]))
 const propagate=typedSingles(l,range(P).map(i=>field.map((k,j)=>[k,[slots[j][i]]])))
 for(const row of slots)run(l.chain([row],[[0,scatter(l,row[0],propagate,stride)]]))
 run(l.chain([backgrounds],[[0,scatter(l,backgrounds[0],backgrounds.map(k=>table(l,bg,[k])),stride)]]))
 const unused=alloc(N)
 // Collect wall positions before replacing the coordinates.
 const edge=addr.filter((_,i)=>i%w===0)
 expand(edge.map(g=>[g,[g,wall]]))
 const fill=pairs.map((k,i)=>table(l,addr[0],Array.from(clusters.subarray(i*N,i*N+N),(v,j)=>v<R?priors[v]:unused[j])))
 for(let i=0;i<S;i++){
    const area=addr.filter((_,j)=>direction[j]===i)
    if(!area.length)continue
    const delta=S+1-i
    const after=[...slots.slice(i+1),backgrounds,area]
    run(l.add(6,[l.rule([slots[i]],[[0,scatter(l,slots[i][0],fill,delta)]],[],after)]))
 }
 run(scatter(l,backgrounds[0],backgrounds.map((g,i)=>table(l,unused[0],Array.from(world.subarray(i*N,i*N+N),v=>priors[v]))),1))
 drop([...slots.flat(),...backgrounds,extra,tag])
 // A boundary must sit before (not inside) the first site of each row.
 // The real domain is now strictly [prior, pending] per site.
 const first=alloc(R)
 run(l.add(8,[reverse(l,priors,first,[],[[wall]])]))
 drop([wall])
 expand(first.map((k,i)=>[k,[wall,priors[i]]]),2400)
 return {priors,wall}
}
