// Extension of the isolated Wide compiler. Operates on source in memory only.
// (1) Fold duplicate caption distributions.
// (2) Prove a pair state unreachable before omitting any spatial row.
// (3) Share a lookup between two distinct, non-overlapping spatial alphabets.
import fs from 'node:fs'
import {registerHooks} from 'node:module'

function repack(source) {
  function patch(a,b,replacement) {
    const i=source.indexOf(a), j=source.indexOf(b,i+a.length)
    if(i<0||j<0||source.indexOf(a,i+1)!==-1)throw Error('Outdated compact hook at '+a)
    source=source.slice(0,i)+replacement.trim()+'\n '+source.slice(j)
  }
  function exact(a,b) {
    if(source.split(a).length!==2)throw Error('Outdated compact rule at '+a)
    source=source.replace(a,()=>b)
  }
  exact('const rules=ring.names.map(([a,b,i])=>[[wordmap.get(a),wordmap.get(b)],heads[i]])',String.raw`
    const flagged=ring.phraseCues||{}, specialized=[]
    const rules=ring.names.map(([a,b,i],j)=>{
        let output=heads[i]
        if(Object.hasOwn(flagged,j)){
            output=f.allocate()
            specialized.push([output,[heads[i],lights[flagged[j]]]])
        }
        return [[wordmap.get(a),wordmap.get(b)],output]
    })`)
  exact('run(lig(l,rules))','run(lig(l,rules));if(specialized.length)expand(specialized)')
  exact('const no=f.allocate(),junk=f.allocate()',String.raw`
    if(ring.actorFirst?.length && ring.locations?.length){
        const q=ring.locations.slice().sort(([a],[b])=>a-b)
        const from=q.map(([i])=>heads[i]),to=q.map(([,i])=>lights[i])
        const cast=ring.actorFirst.map(i=>heads[i]).sort((a,b)=>a-b)
        run(l.add(8,[reverse(l,from,to,[],[cast]),reverse(l,from,to,[],[lights,cast]),reverse(l,from,to,[cast,lights])]))
    }
    if(ring.combinations?.length){
        // Resolve the first two neighboring cue words even if the named
        // subject falls between them. Mark only the first. No routing in JS.
        const sets=new Map()
        for (const [a,b,k] of ring.combinations) for(const [i,j] of [[a,b],[b,a]]) {
            if(!sets.has(j))sets.set(j,[])
            sets.get(j).push([i,k])
        }
        const hits=[]
        for(const [k,q] of sets){
            q.sort(([a],[b])=>a-b)
            const from=q.map(([a])=>lights[a]), to=q.map(([,c])=>lights[c])
            hits.push(reverse(l,from,to,[],[[lights[k]]]),reverse(l,from,to,[],[heads,[lights[k]]]))
        }
        if(hits.length)run(l.add(8,hits))
    }
    const no=f.allocate(),junk=f.allocate()`)
  patch('const N=w*h,U=','const tiles=ring.tiles', String.raw`
    invariant(ring.pack===4&&ring.wings&&ring.byScene&&!ring.tiles&&V===2&&S===6,'Expected Harbor pack 4')
    invariant(Number.isInteger(M)&&M>=1&&M<=64&&ring.background.length===ring.atmospheres.length+1&&
        ring.background.every(row=>row.length===32&&row.every(v=>Number.isInteger(v)&&v>=0&&v<M)),'Unexpected scene table')
    const N=w*h,U=ring.latents,full=U*V
    invariant(U===ring.even.length*V&&ring.bridge.length===U,'Bad mode count')
    const live=[],rank=new Int32Array(full).fill(-1)
    let tied=0
    for(let base=0;base<U;base+=V){
        const valid=v=>Number.isInteger(v)&&v>=base&&v<base+V
        invariant(ring.even[base/V][1].every(valid),'Invalid center')
        let diagonal=true
        for(let k=base;k<base+V;k++){
            invariant(ring.bridge[k].length===V&&ring.bridge[k].every(r=>r.length===32&&r.every(valid)),'Invalid bridge')
            invariant(ring.wings[k].every(r=>r.every(valid)),'Invalid wing')
            // For either center outcome all 32 possible inputs must preserve
            // both wings, and the like-endpoint bridge must also agree. The
            // opposite-endpoint bridge then has no path for any input string.
            const same=row=>row.every(v=>v===k)
            if(!ring.wings[k].every(same)||!same(ring.bridge[k][k%V]))diagonal=false
        }
        if(diagonal)tied++
        for(const d of diagonal?[0,3]:[0,1,2,3]){
            rank[base*V+d]=live.length
            live.push(base*V+d)
        }
    }
    const P=live.length,two=P>4380
    let cut=two?Math.ceil(P/2):P
    // All six pairs must remain on the same side of the bank boundary.
    while(cut<P&&live[cut]%(V*V)!==0)cut++
    invariant(cut<=4530&&cut*2>=P&&P>=U,'Two-bank capacity exceeded')
    function usingBanks(row){
        const children=typedSingles(l,range(cut).map(i=>i+cut<P?[...row(i,0),...row(i+cut,1)]:row(i,0)))
        return range(P).map(i=>children[i%cut])
    }
    const flat=ring.compactFlat===true||(U>4608&&2*tied===U)
    invariant(!flat||2*tied===U,'Global broadcast requires identical states at all six vertices')
    const bands=flat?1:S
    const stats={styles:U/V,full,live:P,tied,children:cut,banks:two?2:1,flat}
  `)
  exact('clusters.length===P*cells','clusters.length===full*cells')
  exact('nodes=alloc(U)','nodes=alloc(flat?0:U)')
  exact('backgrounds=alloc(M)','backgrounds=alloc(two?2*M:M)')
  exact('S===6&&M===1&&ring.wings','S===6&&ring.wings')
  exact("if(tight)invariant(ring.byScene&&M===1,'Single atmosphere required')",
        "if(tight)invariant(ring.byScene,'Expected scene grammar')")
  patch('const requests=alloc(heads.length*env.length)','run(scatter(l,requests[0]', String.raw`
    invariant(ring.byScene.length===heads.length&&ring.byScene.every(rows=>rows.length===env.length&&
        rows.every(row=>row.length===32&&row.every(v=>Number.isInteger(v)&&v>=0&&v<styles.length))),
        'Invalid subject and scenery distributions')
    const matrix=[],keys=new Map()
    const classes=ring.byScene.flat().map(row=>{
        const key=row.join(',')
        if(!keys.has(key)){
            keys.set(key,matrix.length)
            matrix.push(row.map(v=>styles[v]))
        }
        return keys.get(key)
    })
    const requests=alloc(matrix.length)
    run(lig(l,heads.flatMap((h,i)=>env.map((v,j)=>[[h,v],requests[classes[i*env.length+j]]]))))
    stats.queries=classes.length
    stats.distinct=matrix.length
    // Each bank selects its own disjoint range of the 32 noise symbols.
    // The same seed therefore picks the exact same style after splitting.
    const count=Math.ceil(matrix.length/4608),span=Math.ceil(matrix.length/count)
    const channels=[codes,...range(count-1).map(()=>alloc(32))]
    if(count>1)run(l.add(8,channels.slice(1).map((out,i)=>
        reverse(l,codes,out,[requests.slice((i+1)*span,(i+2)*span)]))))
    const children=typedSingles(l,range(span).map(i=>channels.flatMap((q,b)=>{
        const row=matrix[b*span+i]
        return row?[[q[0],row]]:[]
    })))
    const sample=matrix.map((_,i)=>children[i%span])
    stats.queryBanks=count
    console.log('Compact',JSON.stringify(stats))
  `)
  patch('run(lig(l,lhs.flatMap','drop([...lhs,...rhs])', String.raw`
    run(lig(l,live.map(raw=>{
        const i=Math.floor(raw/V),j=raw%V
        return [[lhs[i],rhs[Math.floor(i/V)*V+j]],pairs[rank[raw]]]
    })))
  `)
  // A tied graph has the same posterior at every site as one broadcast
  // of its sampled center. Retain the full graph and all six noise inputs
  // if even one style can draw a different wing or an independent bridge.
  const a=source.indexOf('const odd=alloc(32)'),z=source.indexOf('run(lig(l,codes.flatMap')
  if(!(a>=0&&z>a))throw Error('Cannot bracket graph sampler')
  source=source.slice(0,a)+String.raw`
    function broadcast(){
        const tag=f.allocate(),skip=f.allocate(),digit=alloc(32)
        const center=table(l,codes[0],digit),ignore=table(l,codes[0],codes.map(()=>skip))
        for(let j=0;j<S;j++)run(scatter(l,styles[0],styles.map(()=>j===2?center:ignore),1+j))
        const measure=typedSingles(l,styles.map((_,i)=>[[digit[0],ring.even[i][1].map(v=>pairs[v])]]))
        run(scatter(l,styles[0],measure,3))
        drop([...styles,skip])
        expand(climate.map((k,i)=>[k,[backgrounds[i],tag,extra]]))
        return {tag,pool:[]}
    }
    function graph(){
  `+source.slice(a,z)+String.raw`
        return {tag,pool:[...lhs,...rhs].slice(intermediate.length)}
    }
    const tight=true,reuse=true
    const {tag,pool}=flat?broadcast():graph()
  `+source.slice(z)
  exact('field=alloc(S)','field=alloc(bands)')
  exact('const stride=S+3','const stride=bands+3')
  exact('const active=tight?alloc(P):null','const active=!flat&&tight?alloc(P):null')
  // Both global banks use the same address ordinal; the destination glyph
  // alphabet distinguishes them in a packed SingleSubst. The background
  // token relays one additional bank bit independently of the scene ID.
  const relay='run(l.chain([backgrounds],[[0,scatter(l,backgrounds[0],backgrounds.map(k=>table(l,bg,[k])),stride)]]))'
  exact(relay,'')
  patch('const propagate=typedSingles','if(tight){', String.raw`
    if(two)run(l.add(8,[reverse(l,backgrounds.slice(0,M),backgrounds.slice(M),[pairs.slice(cut)])]))
    const sceneMark=M===1?backgrounds.map(k=>table(l,bg,[k])):typedSingles(l,backgrounds.map(k=>[[bg,[k]]]))
    run(l.chain([backgrounds],[[0,scatter(l,backgrounds[0],sceneMark,stride)]]))
    const fields=[field,two?alloc(bands):null]
    if(two){
        // Reverse traversal observes the already relabeled right neighbor.
        const rules=field.map((k,j)=>reverse(l,[k],[fields[1][j]],[],[j===bands-1?backgrounds.slice(M):[fields[1][j+1]]]))
        run(l.add(8,rules))
    }
    const propagate=usingBanks((i,b)=>fields[b].map(k=>[k,[(flat?pairs:active)[i]]]))
    if(flat)run(l.chain([pairs],[[0,scatter(l,pairs[0],propagate,stride)]]))
    else
  `)
  patch('const pure=reuse','// Collect wall positions',String.raw`
    invariant(world.every(v=>v<R)&&clusters.every(v=>v<=R),'Prior or world contains invalid cells')
    const pure=M===1&&clusters.every(v=>v<R)
    // A transparent site receives a temporary site address. Unlike the
    // paired spatial dispatch, world resolution has its own private lookup
    // and finishes before any output symbol is live in the sampler.
    const unused=pure?addr:c.symbols.slice(0,N)
    invariant(pure||unused.length===N&&unused.every((v,j)=>v===unused[0]+j),'Missing transparent site IDs')
  `)
  patch('const fill=reuse?','for(let i=0;i<S;i++){', String.raw`
    // Never reuse output symbols. An already unmasked site can be the
    // destination of a typed posterior child on a later iteration.
    // lhs/rhs are dead after the pair ligatures. Their first 64 IDs
    // overlap the earlier bridge quantiles, so keep those reserved.
    const second=two?(pool.length>=N?pool.slice(0,N):alloc(N)):[]
    if(two){
        invariant(second.length===N&&second.every((v,j)=>v===second[0]+j),'Need an unused contiguous code range')
        run(l.add(8,[reverse(l,local,second,[backgrounds.slice(M)])]))
    }
    const fill=usingBanks((i,b)=>[[(b?second:local)[0],pattern(live[i])]])
    if(flat)run(scatter(l,pairs[0],fill,2))
    else
  `)
  exact('const area=local.filter((_,j)=>directions[j]===i)','const area=[...local,...second].filter((_,j)=>directions[j%N]===i)')
  patch('if(!pure)run(scatter(l,backgrounds','if(tiles){',String.raw`
    if(!pure){
        const skyRows=range(M).map(i=>table(l,unused[0],Array.from(world.subarray(i*N,i*N+N),v=>priors[v])))
        run(scatter(l,backgrounds[0],backgrounds.map((g,i)=>skyRows[i%M]),1))
    }
  `)
  return source
}

const wide=new URL('./wide_native.mjs',import.meta.url)
registerHooks({
  load(url,ctx,next){
    if(url!==wide.href)return next(url,ctx)
    const src=fs.readFileSync(wide,'utf8'),needle="source:compact(fs.readFileSync(studio, 'utf8'))"
    if(src.split(needle).length!==2)throw Error('Unexpected Wide compiler')
    return {format:'module',source:repack.toString()+'\n'+src.replace(needle,"source:repack(compact(fs.readFileSync(studio, 'utf8')))"),shortCircuit:true}
  }
})
await import(wide.href)
