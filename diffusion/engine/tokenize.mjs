import {prepareLocales,latinPairs} from '../expand/languages.mjs'
import {range,invariant} from '../../glyph/binary.mjs'
import {table,lig,reverse,permutation} from '../type.mjs'

export function readWords(c){
 const {l,f,vocab:v,alloc}=c
 const punctuation=f.space
 const ab='abcdefghijklmnopqrstuvwxyz0123456789'
 const chars=alloc(ab.length),middle=alloc(ab.length),first=alloc(ab.length),inner=alloc(ab.length)
 const alphabet=[...chars,...middle,...first,...inner]
 const glyph=x=>chars[ab.indexOf(x)]??punctuation
 const normalized=x=>x.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'')
 for(const [a,b] of [[32,126],[160,255],[0x2010,0x2027]])for(let j=a;j<=b;j++)f.chars.set(j,glyph(normalized(String.fromCharCode(j))))
 latinPairs(c,glyph)
 const groups={f:alloc(v.cameras.length),r:alloc(v.relations.length),o:alloc(v.objects.length),l:alloc(v.lights.length),w:alloc(v.weathers.length),
    s:alloc(v.scenes.length),c:alloc(v.colors.length),q:alloc(2),p:alloc(5),z:alloc(2),h:alloc(100),u:alloc(100)}
 const extras=Object.values(groups).flat()
 const token=key=>groups[key[0]][Number(key.slice(1))]
 const duplicate=id=>{const {type,parts}=l.items[id];return l.add(type,parts)}
 const collapse=lig(l,[[[punctuation,punctuation],punctuation]])
 l.run(collapse)
 for(let i=1;i<6;i++)l.run(duplicate(collapse))
 // Mark the left and right boundaries before consulting any word entries.
 // The previous letter can't have changed yet in the first (reverse) pass.
 l.run(l.add(8,[reverse(l,chars,middle,[chars])]))
 l.run(l.add(8,[reverse(l,[...chars,...middle],[...first,...inner],[],[alphabet])]))
 // Split the initial match by the first two letters so every group
 // remains addressable with a 16-bit LigatureSet offset.
 const prefixes=new Map(),pairs=[]
 const prefix=(a,b)=>{
    const k=a*65536+b
    if(!prefixes.has(k)){
       const id=f.allocate()
       prefixes.set(k,id);pairs.push([[a,b],id])
    }
    return prefixes.get(k)
 }
 const encodeWord=w=>{
    const plain=[...w].map(x=>ab.indexOf(x))
    if(plain.length===1)return [chars[plain[0]]]
    const end=middle[plain.at(-1)],start=first[plain[0]]
    if(plain.length===2)return [start,end]
    return [prefix(start,inner[plain[1]]),...plain.slice(2,-1).map(i=>inner[i]),end]
 }
 const encode=s=>s.split(' ').flatMap((word,i)=>i?[punctuation,...encodeWord(word)]:encodeWord(word))
 const rules=[],single=new Map(),secondary=[],rare=new Map(),weaker=new Map()
 for(const [s,[key]] of Object.entries(v.words)){
    const g=encode(s),out=token(key)
    invariant(out!=null&&g.every(x=>x!=null),'Unknown term '+s)
    if(g.length===1)single.set(g[0],out)
    else rules.push([g,out])
 }
 // Build prefix tokens for both lexicons before committing the table.
 // Core tokens are substituted first and are no longer available to
 // a later approximate phrase; guesses cannot steal a known word.
 for(const [phrase,[key,rank]] of Object.entries(v.fallback||{})){
    const g=encode(phrase),label=token(key)
    invariant(label!=null&&g.every(x=>x!=null),'Unknown approximate term '+phrase)
    if(rank===6&&!weaker.has(label))weaker.set(label,f.allocate())
    const out=rank===6?weaker.get(label):label
    if(g.length===1)rare.set(g[0],out)
    else secondary.push([g,out])
 }
 const lc=prepareLocales(c,{encode,token,groups,alphabet,prefixes,punctuation})
 for(let i=0;i<100;i++){
    const a=26+Math.floor(i/10),b=26+i%10
    pairs.push([[first[a],inner[b]],groups.h[i]],[[inner[a],middle[b]],groups.u[i]])
 }
 // The dictionary contains no three-digit words with a digit prefix.
 l.run(lig(l,pairs))
 lc.match()
 l.run(lig(l,rules))
 if(single.size)l.run(l.single(single))
 if(secondary.length)l.run(lig(l,secondary))
 if(rare.size)l.run(l.single(rare))
 lc.shared()
 // Only an entire four-digit word is a seed. Ignore isolated digit
 // pairs in phrases such as "1080p" or "abc12".
 const halves=groups.h.concat(groups.u),valid=alloc(halves.length)
 l.run(l.chain([groups.h,groups.u],[[0,l.single(new Map(halves.slice(0,100).map((g,i)=>[g,valid[i]])))],
     [1,l.single(new Map(halves.slice(100).map((g,i)=>[g,valid[100+i]])))]]))
 l.run(l.single(new Map(halves.map(g=>[g,punctuation]))))
 l.run(l.single(new Map(valid.map((g,i)=>[g,halves[i]]))))
 // Reduce filler to a single empty marker, then absorb it with a neighbour.
 // A word can never match just the first or last part of an unknown word.
 const filler=[...alphabet,...prefixes.values()]
 l.run(l.single(new Map(filler.map(k=>[k,punctuation]))))
 for(let i=0;i<7;i++)l.run(duplicate(collapse))
 l.run(l.multiple(new Map([[punctuation,[]]])))
 lc.colors()
 // Last-resort associative labels (e.g. an abstract emotion) are valid
 // only for an otherwise empty prompt. Propagate any concrete match to
 // both ends, then remove weak tags before noun and action assignment.
 if(weaker.size){
    const weak=[...weaker.values()],tokens=[...extras,...weak]
    const [flag,clear,drop]=alloc(3)
    const primary=new Set([...groups.o,...groups.l,...groups.s,...groups.c])
    l.run(l.multiple(new Map(tokens.map(k=>[k,[primary.has(k)?flag:clear,k]]))))
    const yes=l.single(new Map([[clear,flag]]))
    l.run(l.chain([clear],[[0,yes]],[flag,tokens]))
    l.run(l.add(8,[reverse(l,[clear],[flag],[],[tokens,flag])]))
    l.run(l.add(8,[reverse(l,weak,weak.map(()=>drop),[flag])]))
    l.run(l.multiple(new Map([[drop,[]],[flag,[]],[clear,[]]])))
    l.run(l.single(new Map([...weaker.entries()].map(([a,b])=>[b,a]))))
 }
 // Quantity modifiers bind to one noun, including a color or size in between.
 const paint=[...groups.c,...groups.z]
 const copy=alloc(3)
 for(const [j,q] of groups.q.entries()){
    const many=mark=>l.multiple(new Map(groups.o.map(k=>[k,[k,...Array(j+1).fill([...mark,k]).flat()]])))
    const repeat=[many([]),many([copy[0]]),many(copy.slice(1))]
    l.run(l.add(6,[l.rule([q,groups.o],[[1,repeat[0]]]),l.rule([q,paint,groups.o],[[2,repeat[1]]]),
                   l.rule([q,paint,paint,groups.o],[[3,repeat[2]]])]))
 }
 l.run(l.add(6,paint.flatMap(g=>copy.map((id,i)=>l.rule([id],[[0,table(l,id,[g])]],
      i===0?[g,groups.o]:i===1?[g,paint,groups.o]:[g,groups.o,paint])))))
 return groups
}
