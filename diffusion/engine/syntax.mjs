import {reverse,lig,dispatch} from '../type.mjs'
import {typedColumn} from './columns.mjs'

// Move an adjective-like action to the first subject, before the normal
// object/target disambiguation pass. "Dancing blue fox" and "blue fox
// dancing" produce the same operand stream. Keep later verbs where they
// are so "a cow jumping over a log" never becomes "a cow and a jumping log".
export function adjectiveOrder(c,t){
 const {l,alloc,vocab:v}=c
 const role=name=>t.r[v.relations.findIndex(r=>r.name===name)]
 const [open,closed,tail]=alloc(3)
 const candidates=v.leading.map(role),markers=alloc(candidates.length)
 const tokens=Object.values(t).flat(),subjects=new Set(t.o)
 const emit=rows=>l.run(l.multiple(new Map(rows)))
 const drop=ids=>emit(ids.map(g=>[g,[]]))
 emit(tokens.map(g=>[g,[subjects.has(g)?closed:open,g]]))
 l.run(l.chain([open],[[0,l.single(new Map([[open,closed]]))]],[closed,tokens]))
 const counts=[[],[t.c],[t.c,t.c]]
 const prefix=counts.map(fields=>reverse(l,candidates,markers,[open],
    [...fields.flatMap(field=>[open,field]),closed,t.o]))
 // In "dreaming of a flying pig" the inner adjective belongs to the pig.
 for(const fields of counts.slice(0,2))prefix.push(reverse(l,candidates,markers,
    [closed,v.innerLeading.map(role),closed],[...fields.flatMap(field=>[closed,field]),closed,t.o]))
 l.run(l.add(8,prefix))
 drop([open,closed])
 emit(t.o.map(g=>[g,[g,tail]]))
 const fill=typedColumn(l,tail,candidates)
 l.run(l.add(6,counts.map(fields=>l.rule([markers,...fields,t.o,tail],
    [[0,dispatch(l,markers[0],fill,fields.length+2)]]))))
 drop([...markers,tail])
 // "With" joins a second musician when the next noun is a partner.
 // Instrument nouns still belong to the first performer.
 const who=new Set(v.withPartner.people)
 const beside=role('beside'),withPeople=t.o.filter((_,i)=>who.has(v.objects[i]))
 l.run(l.add(8,[[],[t.c]].map(extra=>reverse(l,[role('holding')],[beside],
     [v.withPartner.roles.map(role)],[...extra,withPeople]))))
 const pairs=v.joins.map(({first,second,role:effective})=>[[role(first),role(second)],role(effective)])
 if(pairs.length)l.run(lig(l,pairs))
}

export function syntax(rules,words){
 // Keep common framing phrases out of the action vocabulary. These
 // occur before the first noun and should not imply a paintbrush.
 for(const w of ['drawing of','painting of','sketch of','drawing depicting','painting depicting','drawing showing','watercolor painting of','photograph of','picture of','portrait of','photo of','image of','draw me','paint me','give me','make me','show me','please draw','please paint','draw a picture of','paint a picture of','render a picture of','make a picture of'])words[w]=['r0',0]
 for(const w of ['dragon breathing fire','fire breathing dragon','fire breathing dragons'])delete words[w]
 const leading=rules.filter(rule=>rule.implicit&&![
    'looking up','standing guard','dreaming of','giving','hugging','smelling','decorating','feeding','petting','repairing a car'
 ].includes(rule.name)).map(r=>r.name)
 const joins=[]
 const names=new Set(rules.map(k=>k.name))
 const join=(a,b,role=a)=>{
    if(names.has(a)&&names.has(b)&&names.has(role))joins.push({first:a,second:b,role})
 }
 join('jumping','over','jumping over')
 join('running','chasing','chasing')
 join('running','leading','leading')
 join('piloting','over','flying over')
 join('flying free','over','flying over')
 join('jumping','inside')
 join('sleeping','on','lying on')
 join('swimming','under','under')
 join('dancing','under','under')
 join('dreaming of','holding')
 join('photographing','holding')
 join('writing','holding')
 join('fishing','holding')
 join('singing','holding')
 join('climbing','on')
 join('playing music','holding')
 join('reading','holding')
 join('painting','holding')
 join('computing','on','working')
 join('gaming','on','working')
 join('diving','inside')
 const innerLeading=['painting','photographing','dreaming of'].filter(n=>names.has(n))
 return {leading,joins,innerLeading}
}

// In "two kissing penguins" the action joins two instances of the
// named subject. Preserve their colors before moving other modifiers.
export function paired(c,t,gap){
 const {l,vocab:v,alloc}=c
 if(!v.paired.length)return
 const role=name=>t.r[v.relations.findIndex(r=>r.name===name)]
 const verbs=v.paired.map(role)
 const tags=alloc(verbs.length),[target,dye]=alloc(2)
 const join=lig(l,verbs.map((g,i)=>[[t.q[0],g],tags[i]]))
 const options=[[],[t.c]]
 l.run(l.add(6,options.map(extra=>l.rule([t.q[0],verbs,...extra,t.o],[[0,join]]))))
 const double=colors=>l.multiple(new Map(t.o.map(g=>[g,[g,target,...colors,g]])))
 l.run(l.add(6,options.map(extra=>l.rule([tags,...extra,t.o],[[extra.length+1,double(extra.length?[dye]:[])]]))))
 const fill=typedColumn(l,target,verbs)
 l.run(l.add(6,options.map(extra=>l.rule([tags,...extra,t.o,target],[[0,dispatch(l,tags[0],fill,extra.length+2)]]))))
 l.run(l.add(8,t.c.map(g=>reverse(l,[dye],[g],[tags,g,t.o,verbs]))))
 l.run(l.multiple(new Map(tags.map(g=>[g,[]]))))

 // The ordinary quantity pass already repeated the colored nouns in
 // "two green frogs hugging". Move the trailing predicate between them
 // before it can collect an implicit toy or a second, unwanted partner.
 const [pad,remove]=alloc(2)
 const joined=l.multiple(new Map(t.o.map(g=>[g,[g,pad]])))
 const erase=ids=>l.single(new Map(ids.map(g=>[g,remove])))
 const endVerb=erase(verbs)
 const middle=verbs.map(g=>l.single(new Map([[pad,g]])))
 l.run(l.add(6,options.map(extra=>{
    const unit=[...extra,t.o]
    return l.rule([t.q[0],...unit,...unit,verbs],[[unit.length,joined]])
 })))
 l.run(l.add(6,options.flatMap(extra=>verbs.map((g,i)=>{
    const unit=[...extra,t.o],at=unit.length+1
    return l.rule([t.q[0],...unit,pad,...unit,g],[[at,middle[i]],[at*2,endVerb]])
 }))))
 // For a unary action, a repeated composition keeps every prop bound
 // to its actor. Explicit targets, e.g. "two frogs driving a car",
 // retain independent actors so they can share the vehicle.
 const unary=v.leading.map(role)
 const end=[gap,...t.l,...t.s,...t.f,...t.h]
 const clear=erase([...t.o,...t.c]),group=[]
 for(const [i,q] of t.q.entries()){
    const lens=t.f[v.cameras.findIndex(row=>row.tiles?.length===i+2)]
    const select=l.single(new Map([[q,lens]]))
    for(const extra of options){
       const unit=[...extra,t.o],rest=Array(i+1).fill(unit).flat()
       group.push(l.rule([q,unary,...unit],[[0,select]]))
       for(const tail of [[end],[role('inside'),t.s]])group.push(l.rule([q,...unit,...rest,unary,...tail],
          [[0,select],...rest.map((_,j)=>[j+1+unit.length,clear])]))
    }
 }
 l.run(l.add(6,group))
 l.run(l.multiple(new Map([[pad,[]],[remove,[]]])))
 // Reciprocal verbs can follow two explicit subjects. Only promote the
 // conjunction at a phrase end. "A and B chasing C" keeps all three.
 const mutually=v.mutual.map(role),beside=role('beside')
 const move=mutually.map(k=>l.single(new Map([[beside,k]])))
 const discard=erase(mutually)
 const states=[]
 for(const extra of options)for(const suffix of [[end],[role('inside'),t.s]]){
    for(const [i,verb] of mutually.entries()){
       states.push(l.rule([t.o,beside,...extra,t.o,verb],[[1,move[i]],[3+extra.length,discard]],[],suffix))
    }
 }
 l.run(l.add(6,states))
 l.run(l.multiple(new Map([[remove,[]]])))
}

export function addProps(spec,v,atlas){
 const paired=['kissing','hugging','fighting','talking','facing','dancing','chasing','boxing','high five','sharing'].filter(k=>v.relations.some(r=>r.name===k))
 const insertions=[]
 const people=atlas.objects.filter(r=>r[1]==='People & Body'||r[1]==='Animals & Nature'||['robot','alien','ghost','zombie','monster','ogre','goblin','alien-monster','snowman','snowman-without-snow','jack-o-lantern','clown-face','skull','devil','pile-of-poo','toad','bigfoot','teddy-bear','unicorn'].includes(r[0])).map(r=>r[0])
 const foods=atlas.objects.filter(r=>r[1]==='Food & Drink').map(r=>r[0])
 const bind=(role,prop,link,omit=[],only=null)=>{
    if(!spec.subjects.includes(prop)||![role,link].every(role=>v.relations.some(r=>r.name===role)))return
    const implicit=v.intransitive.find(r=>r.role===role)?.object
    const reserved=new Set([prop,implicit,...omit,...v.overrides.filter(k=>k.when===role&&k.variant).map(k=>k.object)])
    insertions.push({role,prop,link,omit:[...reserved].filter(x=>spec.subjects.includes(x)),only})
 }
 bind('painting','action-easel','on canvas',['artist-palette','paintbrush','crayon','pencil','pen'])
 bind('photographing','action-camera','photo subject',['action-selfie-stick','selfie','camera','camera-with-flash','mobile-phone','movie-camera','video-camera'])
 bind('dreaming of','action-thought-bubble','thought',['thought-balloon','speech-balloon','zzz'])
 bind('cooking','action-prep-counter','ingredient',['egg','shallow-pan-of-food','cooking','action-frying-pan','pot-of-food','steaming-bowl','action-soup-pot','bowl-with-spoon'],foods)
 bind('preparing food','action-prep-counter','ingredient',['egg','shallow-pan-of-food','cooking','action-frying-pan','pot-of-food','steaming-bowl','action-soup-pot','bowl-with-spoon'],foods)
 bind('playing tennis','action-tennis-racket','recipient',[],people)
 bind('jumping a fence','action-hurdle','recipient',[],people)
 bind('interviewing','action-microphone','recipient',[],people)
 bind('reading','action-open-book','recipient',[],people)
 bind('feeding','red-apple','recipient',[],people)
 bind('high five','action-high-five','recipient',[],people)
 bind('performing a magic trick','action-magic-hat','recipient',[],people)
 for(const row of insertions)if(['painting','photographing','dreaming of'].includes(row.role))row.nested=v.nestedRoles
 const withPartner={people,roles:v.relations.filter(r=>r.name.startsWith('playing ')||
    ['singing','singing on stage','mixing music','reading','writing music'].includes(r.name)).map(r=>r.name)}
 // A hat or teacup has already occupied a slot. A prop can use the
 // last slot only when the first pair has an applicable composition.
 const equipped=new Set(['wearing','glasses','neckwear','headphones','dressed','peek'])
 const byRole=new Map()
 for(const {when,object,role} of v.overrides){
    if(!equipped.has(role)||!['wearing','inside','holding','on','peek'].includes(when))continue
    if(!byRole.has(when))byRole.set(when,[])
    byRole.get(when).push(object)
 }
 const insertAfter=[...byRole].map(([role,objects])=>({role,objects}))
 return {paired,mutual:paired,insertions,withPartner,insertAfter,insertBefore:insertAfter}
}
// A tool can be added between an actor and a target. Count the existing
// operands first, preserving all explicit nouns in longer interactions.
export function insertProps(c,t,gap){
 const {l,f,vocab:v,alloc}=c
 if(!v.insertions.length)return
 const role=name=>t.r[v.relations.findIndex(r=>r.name===name)]
 const noun=name=>t.o[v.objects.indexOf(name)]
 const counts=alloc(5),yes=f.allocate(),third=f.allocate(),accepted=[yes,third]
 const tokens=[...Object.values(t).flat(),gap]
 const emit=rows=>l.run(l.multiple(new Map(rows)))
 emit(tokens.map(g=>[g,[counts[0],g]]))
 const flow=[]
 for(const [i,k] of counts.entries()){
    const to=j=>[[0,l.single(new Map([[counts[0],counts[Math.min(j,4)]]]))]]
    flow.push(l.rule([counts[0]],to(i+1),[k,t.o]))
    if(i)flow.push(l.rule([counts[0]],to(i),[k,tokens]))
 }
 l.run(l.add(6,flow))
 l.run(l.add(8,[reverse(l,[counts[2],counts[3]],[yes,third],[],[gap])]))
 l.run(l.add(8,accepted.map(flag=>reverse(l,counts,counts.map(()=>flag),[],[tokens,flag]))))
 const approved=[]
 for(const {role:name,objects} of v.insertAfter){
    for(const extra of [[],[t.c,third]])approved.push(reverse(l,[third],[yes],
       [t.o,third,role(name),third,...extra,objects.map(noun)],[t.r]))
 }
 for(const {role:name,objects} of v.insertBefore){
    for(const a of [[],[t.c,accepted]])for(const b of [[],[t.c,accepted]])
       approved.push(reverse(l,[third],[yes],[t.o],
          [t.r,accepted,...a,t.o,accepted,role(name),accepted,...b,objects.map(noun)]))
 }
 for(const row of v.insertions)if(row.nested){
    const inner=row.nested.map(role)
    for(const a of [[],[t.c,accepted]])for(const b of [[],[t.c,accepted]])
       approved.push(reverse(l,[third],[yes],[t.o],
          [role(row.role),accepted,...a,t.o,accepted,inner,accepted,...b,t.o]))
 }
 l.run(l.add(8,approved))
 const rules=[]
 for(const {role:name,prop,link,omit,only} of v.insertions){
    const k=role(name),except=new Set(omit),allowed=only?new Set(only):null
    const targets=t.o.filter((g,i)=>!except.has(v.objects[i])&&(!allowed||allowed.has(v.objects[i])))
    const replace=l.multiple(new Map([[k,[k,noun(prop),role(link)]]]))
    for(const extra of [[],[t.c,accepted]])rules.push(l.rule([k],[[0,replace]],[t.o,yes],[accepted,...extra,targets]))
 }
 l.run(l.add(6,rules))
 emit([...counts,...accepted].map(k=>[k,[]]))
}
