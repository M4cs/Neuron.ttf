// Extra GSUB stage after the frozen canonical actor and setting lookups.
// No execution of this file is required for rendering.
import fs from 'node:fs'
import {range,invariant} from '../../glyph/binary.mjs'
import {lig,reverse} from '../type.mjs'

export function recognize(c,{glyph,bar,subjects,heads,solo,actions,chunks,dictionary}){
 const {l,f,alloc,run,expand}=c
 const start=[l.main.length,l.items.length,f.glyphs.length]
 const model=JSON.parse(fs.readFileSync(c.roots+'/model.json'))
 invariant(JSON.stringify(model.actions)===JSON.stringify(actions),'Wrong action order')
 const gs=s=>[...s].map(ch=>ch==='|'?bar:glyph(ch))
 // The first three Cast lookups consume complete canonical prompts. Any
 // leftover token may represent a fragment of an unfamiliar predicate.
 // Restore its exact spelling and delimiter before the fallback runs.
 expand(Array.from(chunks,([word,id])=>[id,gs(word)]))
 const actorText=s=>[s.color,s.actor].filter(Boolean).join(' ')
 const names=[...new Set(subjects.map(actorText))]
 const actors=alloc(names.length)
 const person=s=>actors[names.indexOf(actorText(s))]
 const action=s=>actions.indexOf(s.action)
 const roles=alloc(model.roles.length),outputs=alloc(actions.length)
 const [stop]=alloc(1)
 const verbs=[],objects=[],unary=[],pairs=[]
 const flags=Object.fromEntries(['aux','adv','prep','det','adj'].map(s=>[s,[]]))
 for(const [i,[v,n,key]] of model.roles.entries()){
    if(v>=0)verbs.push([roles[i],model.decisions[v]])
    if(n>=0)objects.push([roles[i],n])
    if(key)flags[key].push(roles[i])
 }
 // An unmatched ending after a recognized actor prefix can supply an
 // additional noun, as in "a fox reading a novel". Matched settings
 // are already single tokens and never satisfy this letter guard.
 const restored=alloc(heads.length),known=alloc(actions.length)
 run(l.add(8,[reverse(l,heads,restored,[],[gs('abcdefghijklmnopqrstuvwxyz')])]))
 expand(restored.map((g,i)=>[g,[person(subjects[i]),known[action(subjects[i])]]]))
 known.forEach((g,i)=>verbs.push([g,[i,...range(actions.length).map(j=>j===i?j:-1)]]))
 const prefixes=[]
 for(const s of subjects){
    if(s.action!=='driving')continue
    // Recover the exact aliases already licensed for this color and actor.
    const aliases=s.forms.filter(q=>q.endsWith(' driving a car')).map(q=>q.slice(2,-' driving a car'.length))
    invariant(aliases.includes(actorText(s)),'Missing canonical actor')
    for(const name of aliases)for(const article of dictionary.articles)for(const style of ['','lonely ']){
       prefixes.push([gs(article+style+name+' '),person(s)])
    }
 }
 run(lig(l,prefixes))
 // Supply the ordinary word terminator on bare prompts. Canonical prompts
 // consumed the bar earlier and do not enter this transducer.
 expand([[bar,[f.space,stop]]])
 const endings=alloc(model.suffixes.length-1)
 run(lig(l,endings.map((g,i)=>[gs(model.suffixes[i]+' '),g])))
 endings.push(f.space)
 const states=alloc(model.terminal.length)
 const multi=[],single=[]
 for(const [stem,index] of model.stems){
    if(stem.length===1)single.push([glyph(stem),states[index]])
    else multi.push([gs(stem),states[index]])
 }
 run(lig(l,multi))
 run(l.single(new Map(single)))
 const reductions=[]
 model.terminal.forEach((row,i)=>row.forEach((role,j)=>{
    if(role>=0)reductions.push([[states[i],endings[j]],roles[role]])
 }))
 run(lig(l,reductions))
 // A modifier can disappear only alongside its syntactic owner.
 for(const group of ['aux','adv']){
    run(lig(l,actors.flatMap(g=>flags[group].map(q=>[[g,q],g]))))
 }
 for(const group of ['adj','det','prep']){
    run(lig(l,flags[group].flatMap(q=>objects.map(([g])=>[[q,g],g]))))
 }
 // Each verb selects a learned row. Its target chooses a column. The
 // first column is used for an unqualified predicate. Missing entries
 // leave the original token in place so a failed match cannot dispatch.
 for(const [v,row] of verbs){
    for(const [n,j] of objects)if(row[j+1]>=0)pairs.push([[v,n],outputs[row[j+1]]])
    if(row[0]>=0)unary.push([v,outputs[row[0]]])
 }
 run(lig(l,pairs))
 run(l.single(new Map(unary)))
 run(lig(l,subjects.flatMap((s,i)=>{
    const key=[person(s),outputs[action(s)]]
    return [[[...key,stop],solo[i]],[key,heads[i]]]
 })))
 c.extraStats={start,wordRoles:roles.length,stems:model.stems.length,terminals:states.length,
    reductions:reductions.length,pairs:pairs.length,unary:unary.length}
}

export function protectStart(c,heads){
 const {l,run,f}=c
 const invalid=f.allocate()
 // A valid actor begins the shaping run. In particular, "not a fox ..."
 // cannot activate the image by matching just its suffix.
 run(l.add(8,[reverse(l,heads,heads.map(()=>invalid),[range(f.glyphs.length)])]))
}

export function activate(c,codes,b0){
 const {l,run,alloc,f}=c
 const live=alloc(codes.length)
 const mark=l.single(new Map(codes.map((g,i)=>[g,live[i]])))
 // The first eligible digit follows a valid world header. A left-to-right
 // contextual lookup propagates this bit along the 3072-character tape.
 run(l.chain([codes],[[0,mark]],[[...b0,...live]]))
 const {start,...stats}=c.extraStats
 const counts=[l.main.length,l.items.length,f.glyphs.length].map((n,i)=>n-start[i])
 // The original selector owns its canonical passes and all world headers.
 fs.writeFileSync(c.roots+'/frontend.json',JSON.stringify({...stats,counts})+'\n')
 return live
}
