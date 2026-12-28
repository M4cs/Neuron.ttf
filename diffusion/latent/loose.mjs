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
 const basis=[heads.length,d.actions.length,d.colors.length,d.lights.length,worlds.length].map(n=>alloc(n+1))
 const [who,verb,co,light,where]=basis
 const rel=c.stamps?alloc(d.relations.length+1):null
 const other=c.stamps?alloc(d.count+2):null
 const channels=c.stamps?[co,other,who,rel,verb,light,where]:c.tints?[co,who,verb,light,where]:basis
 const blank=channels.map(r=>r[0])
 const encode=row=>channels.map(ids=>{
   if(ids===rel)return rel[(row[5]??-1)+1]
   if(ids===other)return (row[5]??-1)>=0?other.at(-1):other[0]
   return ids[row[basis.indexOf(ids)]+1]
 })
 expand([...values.map(([k,row])=>[k,encode(row)]),[stop,blank]])
 // Lookups read the next block, which already carries the first nonempty
 // value to its right. This takes a fixed number of scans, even for long prompts.
 const nouns=c.stamps?who.slice(1+d.first,1+d.first+d.count):null
 for(const j of (c.stamps?[2,4,5,6,0,3,1]:range(channels.length))){
    const row=channels[j]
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
    const coords=rel.slice(1)
    const left=table(l,pic[0],secondary), right=table(l,nouns[0],primary)
    const layout=table(l,coords[0],d.relations.map(k=>heads[k.index]))
    run(l.add(6,[l.rule([pic,nouns,coords],[[0,left],[1,right],[2,layout]])]))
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
