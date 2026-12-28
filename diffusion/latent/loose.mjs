// Native word-boundary tokenization and parallel right-to-left feature pooling.
// The browser passes lowercase words and a tape. No client writes control glyphs.
import {range,invariant} from '../../glyph/binary.mjs'
import {lig,reverse,table} from '../type.mjs'
export function loose(c,g,{glyph,bar,solo,heads,worlds}){
 const {l,f,run,expand,drop,alloc}=c
 const d=g.loose
 const letters=Array.from('abcdefghijklmnopqrstuvwxyz',glyph)
 const tail=alloc(26),stop=f.allocate()
 // An initial character cannot be the suffix of an unknown word.
 expand([[bar,[f.space,stop]]])
 run(l.add(8,[reverse(l,letters,tail,[letters])]))
 const raw=Object.keys(d.lex)
 const vocab=Array.from(new Set(raw.flatMap(k=>k.split(' '))))
 const tokens=new Map(vocab.map(k=>[k,f.allocate()]))
 run(lig(l,vocab.map(w=>{
    invariant(/^[a-z]+$/.test(w)&&w.length<=58,'Word outside native alphabet: '+w)
    return [[glyph(w[0]),...Array.from(w.slice(1),z=>tail[z.charCodeAt(0)-97]),f.space],tokens.get(w)]
 })))
 const ids=new Map(),values=[]
 const pack=a=>{
   const line=a.join(',')
   if(!ids.has(line)){const k=f.allocate();ids.set(line,k);values.push([k,a])}
   return ids.get(line)
 }
 // Combine multi-word units first. An unmatched word keeps two adjacent
 // terms separate until the pooling stage.
 const phrases=raw.map(k=>[k.split(' ').map(w=>tokens.get(w)),pack(d.lex[k])])
 run(lig(l,phrases))
 drop([...letters,...tail,f.space,...tokens.values()])
 if(d.binding?.adjacent){
    const isNoun=v=>v[0]>=d.first&&v[0]<d.first+d.count
    const nouns=values.filter(([,v])=>isNoun(v)).map(([id])=>id)
    // A color reading only applies in front of another nominal.
    // Ignore articles and unmatched words as with the other slots.
    const mixed=values.filter(([,v])=>(v[6]??-1)>=0)
    for(const [id,v] of mixed){
       const option=pack([v[6],-1,-1,-1,-1])
       const color=pack(v.slice(0,5))
       run(l.add(8,[reverse(l,[id],[color],[],[nouns])]))
       run(table(l,id,[option]))
    }
    const pair=pack([-1,-1,-1,-1,-1,0])
    const prefix=alloc(nouns.length)
    run(l.add(8,[reverse(l,nouns,prefix,[],[nouns])]))
    expand(prefix.map((g,i)=>[g,[nouns[i],pair]]))
 }
 const basis=[heads.length,d.actions.length,d.colors.length,d.lights.length,worlds.length].map(n=>alloc(n+1))
 const [who,verb,co,light,where]=basis
 const bind=d.binding
 const rel=c.stamps?alloc(d.relations.length+1+(bind?1:0)):null
 const propHue=bind?alloc(co.length+1):null
 const fence=bind?f.allocate():0
 if(bind)co.push(fence)
 const other=c.stamps?alloc(d.count+2):null
 const amount=c.amounts?alloc(c.amounts.length+1):null
 const channels=c.stamps?[...(bind?[propHue]:[]),co,...(amount?[amount]:[]),other,who,rel,verb,light,where]:c.tints?[co,who,verb,light,where]:basis
 const blank=channels.map(r=>r[0])
 const encode=row=>channels.map(ids=>{
   if(ids===amount)return amount[bind.amounts.indexOf(row[7])+1]
   if(bind&&ids===propHue)return row[5]===d.relations.length?propHue.at(-1):propHue[0]
   if(bind&&ids===co&&row[5]===d.relations.length)return fence
   if(ids===rel)return rel[(row[5]??-1)+1]
   if(ids===other)return (row[5]??-1)>=0?other.at(-1):other[0]
   return ids[row[basis.indexOf(ids)]+1]
 })
 expand([...values.map(([k,row])=>[k,encode(row)]),[stop,blank]])
 // Lookups read the next block, which already carries the first nonempty
 // value to its right. This takes a fixed number of scans, even for long prompts.
 const nouns=c.stamps?who.slice(1+d.first,1+d.first+d.count):null
 for(const j of (amount?[4,6,7,8,1,5,3,2,0]:bind?[3,5,6,7,1,4,2,0]:c.stamps?[2,4,5,6,0,3,1]:range(channels.length))){
    const row=channels[j]
    if(bind&&row===propHue){
       // At an object-taking verb, capture only a following color. A fence
       // stops the subject's adjective from crossing this boundary.
       const keys=co.slice(1,-1)
       run(l.add(8,keys.map((k,i)=>reverse(l,[row.at(-1)],[row[i+1]],[],[...channels.slice(1),row,[k]]))))
       run(table(l,row.at(-1),[row[0]]))
    }
    if(row===other){
       // Only a preposition captures a following noun. Its N channel has
       // already been pooled. Unknown words cannot enter this lookup.
       run(l.add(8,nouns.map((g,i)=>reverse(l,[other.at(-1)],[other[1+i]],[],[[g]]))))
       run(table(l,other.at(-1),[other[0]]))
    }
    const between=[...channels.slice(j+1),...channels.slice(0,j)]
    run(l.add(8,row.slice(1).map(k=>reverse(l,[row[0]],[k],[],[...between,[k]]))))
 }
 // Retain the first block. A marker precedes every later record.
 const skip=f.allocate()
 for(let j=0;j<channels.length;j++){
    const row=channels[j]
    run(l.add(8,[reverse(l,row,row.map(()=>skip),[j===0?where:[skip]])]))
 }
 drop([skip])
 if(c.stamps){
    const [secondary,primary]=c.stamps
    const pic=other.slice(1,-1)
    if(bind){
       run(table(l,propHue[1],c.toolTints))
       drop([propHue[0]])
       run(table(l,fence,[co[0]]));co.pop()
    }
    const coords=rel.slice(1,d.relations.length+1)
    const left=table(l,pic[0],secondary), right=table(l,nouns[0],primary)
    const layout=table(l,coords[0],d.relations.map(k=>heads[k.index]))
    if(amount){
       // Alone, a pair of named objects uses the existing two-place layout.
       // A direct object uses the separately conditioned miniature bank.
       const at=table(l,rel[0],[heads[d.relations[0].index]])
       const twice=alloc(nouns.length)
       const into=table(l,nouns[0],twice)
       run(l.add(6,[l.rule([[amount[1]],[other[0]],nouns,[rel[0]],[verb[0]]],[[2,into],[3,at]])]))
       expand(twice.map((k,i)=>[k,[secondary[i],primary[i]]]))
    }
    run(l.add(6,[l.rule([pic,nouns,coords],[[0,left],[1,right],[2,layout]])]))
    if(bind){
       const aim=rel.at(-1),rules=[]
       if(bind.implicit){
          const implicit=[]
          for(const [k,n] of bind.implicit.entries()){
             if(n<0)continue
             const assume=table(l,other[0],[pic[n]])
             implicit.push(l.rule([[other[0]],nouns,[aim],[verb[k+1]]],[[0,assume]]))
          }
          if(implicit.length)run(l.add(6,implicit))
       }
       // Factor S,V,O rather than enumerating triples. The original
       // independent identity columns reach the same latent sampler.
       for(const [j,poses] of bind.poses.entries()){
          const types=nouns.filter((_,k)=>bind.group[k]===j)
          if(!types.length)continue
          const convert=l.single(new Map(verb.slice(1).flatMap((v,k)=>poses[k]>=0?[[v,heads[poses[k]]]]:[])))
          const buckets=new Map()
          for(const [k,skip] of bind.keep.entries()){
              if(poses[k]<0)continue
              const id=skip.join('.')
              if(!buckets.has(id))buckets.set(id,{skip,lex:[]})
              buckets.get(id).lex.push(verb[k+1])
          }
          for(const {skip,lex} of buckets.values()){
             const targets=skip.length?pic.filter((v,k)=>!skip.includes(k)):pic
             rules.push(l.rule([targets,types,[aim],lex],[[0,left],[1,right],[3,convert]]))
          }
       }
       run(l.add(6,rules))
       if(bind.vehicles){
          const select=Object.entries(bind.vehicles).filter(([,k])=>k!==bind.ride).map(([i,k])=>{
             const match=table(l,verb[bind.ride+1],[verb[k+1]])
             return l.rule([[pic[i]],nouns,[aim],[verb[bind.ride+1]]],[[3,match]])
          })
          run(l.add(6,select))
       }
    }
    if(amount){
       // A count only survives on a bound object.
       run(l.add(8,[reverse(l,amount.slice(1),c.amounts,[],[secondary,primary,[rel.at(-1)]] )]))
       drop(amount)
    }
    drop([...other,...rel])
    // A motion requests a pose independently from the subject's identity.
    const marked=alloc(d.count), stamp=table(l,nouns[0],marked)
    const rows=(d.bodyTable||[d.motion]).map((table,k)=>{
       const subjects=d.groups?nouns.filter((v,i)=>d.groups[i]===k):nouns
       const motion=verb.slice(1).filter((_,j)=>table[j]>=0)
       const choose=l.single(new Map(verb.slice(1).flatMap((g,i)=>table[i]>=0?[[g,heads[table[i]]]]:[])))
       return l.rule([subjects,motion],[[0,stamp],[1,choose]])
    })
    run(l.add(6,rows))
    expand(marked.map((g,i)=>[g,[secondary[i],primary[i]]]))
 }
 // Action and color are conditional on the subject actually being able
 // to perform the action. Other nouns keep their own identities.
 const mix=[]
 for(const [a,b,k,h] of d.combine)mix.push([c.tints?[co[k+1],who[a+1],verb[b+1]]:[who[a+1],verb[b+1],co[k+1]],heads[h]])
 run(lig(l,mix))
 // If no visual concept was recognized, discard the sentinel. The tape
 // stays unarmed for meaningless text, as it does in the strict grammar.
 const nothing=f.allocate()
 run(lig(l,[[c.stamps?[co[0],who[0],verb[0],light[0],where[0]]:blank,nothing]]))
 drop([nothing])
 run(table(l,who[0],[heads[d.empty],...heads]))
 if(c.tints){run(table(l,co[1],c.tints));drop([...verb,co[0]])}
 else drop([...verb,...co])
 // Apply an explicit light to the supplied place or the default place.
 // For default scenery, contextual substitution looks through the light tag.
 const defaults=g.subjects.map(s=>g.defaults[s.phrase])
 const groups=new Map()
 for(const [i,x] of defaults.entries()){
    if(!groups.has(x))groups.set(x,[])
    groups.get(x).push(heads[i])
 }
 run(l.add(8,Array.from(groups,([j,source])=>reverse(l,[where[0]],[where[j+1]],[source,light]))))
 run(l.add(8,d.relamp.map((ids,i)=>reverse(l,where.slice(1),ids.map(v=>worlds[v]),[[light[i+1]]]))))
 run(table(l,where[1],worlds))
 drop(light)
}
