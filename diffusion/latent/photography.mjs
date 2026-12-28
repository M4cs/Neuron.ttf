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
 const multiplex=Number(ring.pack)>=3
 const N=w*h,U=ring.latents??V*prompts.length,P=V*U
 const tiles=ring.tiles,side=tiles?.side??1,areaSize=side*side,cells=N/areaSize
 invariant(S===6&&clusters.length===P*cells&&w%side===0&&h%side===0,'Photographic ring size')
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
 // Collapse multiword names before resolving dual-role location terms.
 // The grouping lives in GSUB. It consumes no control characters from JS.
 if(ring.names?.length){
    const rules=ring.names.map(([a,b,i])=>[[wordmap.get(a),wordmap.get(b)],heads[i]])
    invariant(rules.every(([t,h])=>t.every(Number.isInteger)&&Number.isInteger(h)),'Unknown compound term')
    run(lig(l,rules))
 }
 if(ring.locations?.length){
    const loc=ring.locations.slice().sort(([a],[b])=>a-b)
    run(l.add(8,[reverse(l,loc.map(([i])=>heads[i]),loc.map(([,j])=>lights[j]),[heads])]))
 }
 const no=f.allocate(),junk=f.allocate()
 const who=[no,...heads]
 expand([...heads.map(k=>[k,[k,nil]]),...lights.map(k=>[k,[no,k]]),[stop,[no,nil]]])
 run(l.add(8,heads.map(k=>reverse(l,[no],[k],[],[env,[k]]))))
 run(l.add(8,lights.map(k=>reverse(l,[nil],[k],[],[who,[k]]))))
 run(l.add(8,[reverse(l,who,who.map(()=>junk),[env])]))
 run(l.add(8,[reverse(l,env,env.map(()=>junk),[[junk]])]))
 drop([junk])
 // One global appearance mode. Noise positions 1..6 sample structure.
 // Position 7 chooses the Iris environment, or is reserved in Studio. Remaining pairs are
 // independent reveal-time and quantile values for the local diffusion.
 const climate=alloc(M),extra=f.allocate()
 const sky=env.map((k,i)=>table(l,codes[0],ring.background[i].map(v=>climate[v])))
 run(scatter(l,env[0],sky,S+2))
 if(ring.byScene){
    // The word channel reweights the learned distribution over styles,
    // leaving the editor unaware of any visual control ID.
    const requests=alloc(heads.length*env.length)
    run(lig(l,heads.flatMap((h,i)=>env.map((v,j)=>[[h,v],requests[i*env.length+j]]))))
    const matrix=ring.byScene.flat().map(row=>row.map(v=>styles[v]))
    const sample=multiplex?typedSingles(l,matrix.map(row=>[[codes[0],row]])):matrix.map(row=>table(l,codes[0],row))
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
 const rolls=multiplex?range(S/2).map(()=>alloc(32)):null
 // Give each sampled region a disjoint input alphabet. One typed child
 // then holds all three probabilities as well as a spatial dictionary row.
 if(ring.wings)invariant(multiplex&&ring.wings.length===U&&ring.wings.every(a=>a.length===2&&a.every(x=>x.length===32)),'Missing conditional tables')
 const even=multiplex?typedSingles(l,styles.map((k,i)=>rolls.map((a,d)=>[a[0],ring.even[i][d].map(v=>nodes[v])]))):null
 for(let j=0;j<S;j++){
    if(multiplex&&!(j%2)){
        const label=table(l,codes[0],rolls[j/2])
        run(scatter(l,styles[0],styles.map(()=>label),1+j))
        if(ring.wings&&j!==2)continue
    }
    const tables=j%2?styles.map(()=>leaf):even||styles.map((k,i)=>table(l,codes[0],ring.even[i][j/2].map(v=>nodes[v])))
    run(scatter(l,styles[0],tables,1+j))
 }
 drop(styles)
 if(ring.wings){
    // The middle vertex is known. Condition both outer quantiles on it.
    // Distinct alphabets prevent either reverse pass consuming its own output.
    const emit=(i,d)=>ring.wings[i][d].map(v=>{
        invariant(Number.isInteger(v)&&Math.floor(v/V)===Math.floor(i/V),'Conditional node crossed a style')
        return nodes[v]
    })
    run(l.add(8,nodes.map((g,i)=>reverse(l,rolls[0],emit(i,0),[],[odd,[g]]))))
    run(l.add(8,nodes.map((g,i)=>reverse(l,rolls[2],emit(i,1),[[g],odd]))))
 }
 // Duplicate the first code at the seam of the ring for the last bridge.
 const last=f.allocate(),tag=f.allocate()
 expand(climate.map((k,i)=>[k,[last,backgrounds[i],tag,extra]]))
 const clone=multiplex?typedSingles(l,nodes.map(k=>[[last,[k]]])):nodes.map(k=>table(l,last,[k]))
 run(l.add(6,nodes.map((k,i)=>l.rule([[last]],[[0,clone[i]]],[[k],odd,nodes,odd,nodes,odd]))))
 // In whole-scene mode all bridges are resolved before the position
 // counters start. Reuse their inert glyph IDs for those later passes.
 const reuse=!!ring.pack,tight=ring.pack===2||ring.pack===4,small=tight||multiplex
 if(tight)invariant(ring.byScene&&M===1,'Single atmosphere required')
 const origin=f.glyphs.length
 // Both input states belong to the same style. The right-hand glyph
 // identifies that style, so only the left-hand within-style index is live.
 const intermediate=alloc((small?V:U)*32)
 const reveal=range(small?V:U).map(i=>table(l,odd[0],intermediate.slice(32*i,32*i+32)))
 run(scatter(l,nodes[0],nodes.map((g,i)=>reveal[small?i%V:i]),1))
 const convert=nodes.map((g,j)=>{
    const i0=Math.floor(j/V)*V
    const from=small?intermediate:intermediate.slice(i0*32,(i0+V)*32)
    const to=from.map((k,i)=>nodes[ring.bridge[i0+Math.floor(i/32)][j%V][i%32]])
    return reverse(l,from,to,[],[[g]])
 })
 run(l.add(8,convert))
 if(reuse){
    invariant(f.glyphs.slice(origin).every(g=>!g.rects.length&&!g.advance),'Live bridge outline')
    c.selectorTop=f.glyphs.length
    f.glyphs.length=origin
 }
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
 // The atmospheric marker and distance to the target already identify
 // the band. In compact mode phases share IDs and the same stride lookup.
 const slots=range(S).map(()=>tight?pairs:alloc(P))
 if(!tight)for(let j=S-1;j>=0;j--)run(l.add(8,[reverse(l,pairs,slots[j],[],[j===S-1?backgrounds:slots[j+1]])]))
 const active=tight?alloc(P):null
 const pick=j=>run(l.add(8,[reverse(l,pairs,active,[],[...slots.slice(j+1),backgrounds])]))
 const close=()=>run(l.add(1,l.items[l.single(new Map(active.map((id,j)=>[id,pairs[j]])))].parts))
 const propagate=typedSingles(l,range(P).map(i=>field.map((k,j)=>[k,[tight?active[i]:slots[j][i]]])))
 if(tight){
    // Class-based scatter requires each intervening glyph to belong to
    // class zero. Mark just the selected band, then restore the stored ID.
    const send=scatter(l,active[0],propagate,stride)
    // Every use needs a fresh lookup index. Shapers execute feature
    // lookups in numeric index order and merge repeated indices.
    for(let j=S-1;j>=0;j--){pick(j);run(l.chain([active],[[0,send]]));close()}
 }else for(const row of slots)run(l.chain([row],[[0,scatter(l,row[0],propagate,stride)]]))
 run(l.chain([backgrounds],[[0,scatter(l,backgrounds[0],backgrounds.map(k=>table(l,bg,[k])),stride)]]))
 const pure=reuse&&ring.byScene&&M===1
 if(pure)invariant(clusters.every(v=>v<(tiles?tiles.count:R)),'Expected complete whole-scene prior')
 const unused=pure?addr:alloc(N)
 // Collect wall positions before replacing the coordinates.
 const edge=addr.filter((_,i)=>i%w===0)
 expand(edge.map(g=>[g,[g,wall]]))
 // Optional learned dictionary of spatial priors, shared across all classes.
 // Before the reverse pass the output alphabet is empty and can index tiles.
 const ids=tiles?c.symbols.slice(0,tiles.count):priors
 const phases=tiles?alloc(areaSize):[]
 const index=range(N).map(j=>Math.floor(j/(w*side))*w/side+Math.floor((j%w)/side))
 if(tiles){
    invariant(pure&&ids.length===tiles.count,'Tile alphabet too large')
    expand(addr.map((g,j)=>[g,[addr[index[j]],phases[Math.floor(j/w)%side*side+j%side]]]),2200)
 }
 const local=addr.slice(0,cells)
 const directions=local.map((g,j)=>direction[Math.floor(j/(w/side))*w*side+(j%(w/side))*side])
 invariant(direction.every((v,j)=>directions[index[j]]===v),'Tile spans multiple spatial regions')
 const pattern=i=>Array.from(clusters.subarray(i*cells,i*cells+cells),(v,j)=>v<ids.length?ids[v]:unused[j])
 const fill=reuse?typedSingles(l,range(P).map(i=>[[addr[0],pattern(i)]])):pairs.map((k,i)=>table(l,addr[0],pattern(i)))
 for(let i=0;i<S;i++){
    const area=local.filter((_,j)=>directions[j]===i)
    if(!area.length)continue
    const delta=S+1-i
    const after=[...slots.slice(i+1),backgrounds,area]
    const row=tight?active:slots[i]
    if(tight)pick(i)
    run(l.add(6,[l.rule([row],[[0,scatter(l,row[0],fill,delta)]],[],after)]))
    if(tight)close()
 }
 if(!pure)run(scatter(l,backgrounds[0],backgrounds.map((g,i)=>table(l,unused[0],Array.from(world.subarray(i*N,i*N+N),v=>priors[v]))),1))
 if(tiles){
    const basis=read('basis.u16')
    invariant(basis.length===tiles.count*areaSize&&basis.every(v=>v<R),'Invalid prior basis')
    const decode=phases.map((g,j)=>reverse(l,ids,ids.map((v,i)=>priors[basis[i*areaSize+j]]),[],[[g]]))
    run(l.add(8,decode))
 }
 drop([...(tight?pairs:slots.flat()),...backgrounds,extra,tag,...phases])
 // A boundary must sit before (not inside) the first site of each row.
 // The real domain is now strictly [prior, pending] per site.
 const first=reuse&&N>=R?addr.slice(0,R):alloc(R)
 run(l.add(8,[reverse(l,priors,first,[],[[wall]])]))
 drop([wall])
 expand(first.map((k,i)=>[k,[wall,priors[i]]]),2400)
 return {priors,wall}
}
