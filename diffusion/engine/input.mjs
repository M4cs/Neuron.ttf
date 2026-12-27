import fs from 'node:fs'
import {range,invariant} from '../../glyph/binary.mjs'
import {cameras,cameraSeeds} from './camera.mjs'
import {readWords} from './tokenize.mjs'
import {grammar} from './relations.mjs'
import {lig,reverse,table,dispatch,permutation} from '../type.mjs'

export function dictionary(spec,dir){
 const atlas=JSON.parse(fs.readFileSync(fs.existsSync(dir+'language.json')?dir+'language.json':'diffusion/atlas/out/vocab.json'))
 const words={}
 for(const [term,[code,rank]] of Object.entries(atlas.words)){
    const kind=code[0],k=+code.slice(1)
    if(code==='q0'||code==='q1')words[term]=[code,rank]
    if(!'olswc'.includes(kind))continue
    if(kind==='o'){
       const obj=atlas.objects[k][0],i=spec.subjects.indexOf(obj)
       if(i>0)words[term]=['o'+(i-1),rank]
    }else if(kind==='s'){
       const i=spec.scenes.indexOf(atlas.scenes[k])
       if(i>0)words[term]=['s'+(i-1),rank]
    }else if(kind==='w'){
       const defaults=['street','snow','ocean','forest','space','garden','sky','forest','underwater','camp','garden','city']
       words[term]=['s'+(spec.scenes.indexOf(defaults[k])-1),2]
    }else words[term]=[code,rank]
 }
 // Terms that denote a landscape, weather, or color keep that sense.
 // Reserve an explicit icon phrase when no unambiguous synonym survives.
 const represented=new Set(Object.values(words).map(([code])=>code))
 for(const [i,label] of spec.subjects.slice(1).entries()){
    const plain=label.replaceAll('-',' ')
    if(!represented.has('o'+i)||words[plain]?.[0]!=='o'+i){
       words['icon of '+plain]=['o'+i,0]
    }
 }
 for(const [query,label] of Object.entries({
    'sun disc':'sun', 'sun icon':'sun', 'moon icon':'full-moon','moon symbol':'crescent-moon',
    'single star':'star','a star':'star','star icon':'star','star shape':'star',
    'rainbow icon':'rainbow','circle':'red-circle','square':'white-large-square',
    'pet cat':'cat','fluffy cat':'cat','red panda':'panda','spaceman':'astronaut',
    'astronaut helmet':'astronaut','space ship':'rocket','spacesuit':'astronaut',
    'fighter jet':'airplane','sports car':'racing-car','racecar':'racing-car',
    'coffee mug':'hot-beverage','coffee cup':'hot-beverage','bigfoot':'gorilla',
    'video game controller':'video-game','gamepad':'video-game','floppy':'floppy-disk'
 })){
    const ix=spec.subjects.indexOf(label)
    if(ix>0&&!words[query])words[query]=['o'+(ix-1),query==='bigfoot'||query==='red panda'?2:1]
 }
 for(const q of ['two','pair of','a pair of'])words[q]=['q0',0]
 for(const q of ['three','trio of','a trio of'])words[q]=['q1',0]
 // Supply an unambiguous phrase even when the bare name means a scene.
 for(const [i,s] of spec.scenes.slice(1).entries())words['scene of '+s.replaceAll('-',' ')]=['s'+i,0]
 const rules=grammar(spec,words)
 const languages=JSON.parse(fs.readFileSync('diffusion/expand/out/languages.json'))
 for(const [i,lens] of cameras.entries())for(const phrase of lens.phrases)words[phrase]=['f'+i,0]
 const fallback={}
 const additions={...JSON.parse(fs.readFileSync('diffusion/expand/out/fallback.json')),
    ...JSON.parse(fs.readFileSync('diffusion/expand/out/domain-words.json'))}
 for(const [term,[code,rank]] of Object.entries(additions)){
    if(words[term]||!term||rank>=4&&rank<=5&&term.length<4)continue
    const k=+code.slice(1)
    let target=code
    if(code[0]==='o'){
       const ix=spec.subjects.indexOf(atlas.objects[k]?.[0])
       if(ix<=0)continue
       target='o'+(ix-1)
    }else if(code[0]==='s'||code[0]==='w'){
       const defaults=['street','snow','ocean','forest','space','garden','sky','forest','underwater','camp','garden','city']
       const ix=spec.scenes.indexOf(code[0]==='s'?atlas.scenes[k]:defaults[k])
       if(ix<=0)continue
       target='s'+(ix-1)
    }
    if('oslc'.includes(target[0]))fallback[term]=[target,rank]
 }
 // "I would love a..." is a common preamble. A standalone "love"
 // still has an associative result, just like other abstract concepts.
 if(words.love){fallback.love=[words.love[0],6]; delete words.love}
 return {...rules,cameras,cameraSeeds,languages,fallback,sceneInks:atlas.sceneInks,objects:spec.subjects.slice(1),lights:atlas.lights,colors:atlas.colors,scenes:spec.scenes.slice(1),weathers:[],words}
}
// Read three independently modified nouns, two interactions, one scene,
// one light and one four-digit seed. Only the word stream is expanded.
// The remaining input is a tape of two 4-bit noise symbols per site.
export function condition(c){
 const {f,l,alloc,vocab:v,spec}=c
 const map=(from,to)=>l.single(new Map(from.map((k,i)=>[k,to[i]])))
 const constant=(from,x)=>map(from,from.map(()=>x))
 const emit=(rows,k=3300)=>{
    const parts=[]
    for(let i=0;i<rows.length;i+=k){
       l.multiple(new Map(rows.slice(i,i+k)));parts.push(...l.items.pop().parts)
    }
    return l.add(2,parts)
 }
 const drop=g=>l.run(emit([...new Set(g)].map(k=>[k,[]]),5000))
 const [gap]=alloc(1),tape=alloc(spec.symbols),raw=alloc(spec.symbols)
 const packet=alloc(spec.symbols**2),cell=alloc(packet.length),tone=alloc(packet.length),leading=alloc(packet.length)
 l.run(l.chain([raw],[[0,map(raw,tape)]],[[gap,...tape]]))
 l.run(constant(raw,f.space))
 const t=readWords(c)
 f.chars.set(124,gap)
 for(const [i,k] of [...spec.alphabet].entries())f.chars.set(k.charCodeAt(0),raw[i])
 // Mark each token with how many nouns have already been read. A third
 // subject is a first-class operand and isn't a merged pair of symbols.
 const count=alloc(4),countWords=[...Object.values(t).flat(),gap]
 drop([f.space])
 l.run(emit(countWords.map(g=>[g,[count[0],g]])))
 const flow=[]
 for(let i=0;i<count.length;i++){
    const after=count[Math.min(3,i+1)]
    flow.push(l.rule([count[0]],[[0,constant([count[0]],after)]],[count[i],t.o]))
    if(i)flow.push(l.rule([count[0]],[[0,constant([count[0]],count[i])]],[count[i],countWords]))
 }
 l.run(l.add(6,flow))
 const B=alloc(t.o.length),C=alloc(t.o.length)
 const bInk=alloc(t.c.length),cInk=alloc(t.c.length),link2=alloc(t.r.length)
 const [ignored]=alloc(1)
 l.run(l.add(8,[
   reverse(l,t.o,B,[count[1]]),reverse(l,t.o,C,[count[2]]),reverse(l,t.o,t.o.map(()=>ignored),[count[3]]),
   reverse(l,t.c,bInk,[count[1]]),reverse(l,t.c,cInk,[count[2]]),reverse(l,t.c,t.c.map(()=>ignored),[count[3]]),
   reverse(l,t.r,link2,[count[2]]),reverse(l,t.r,t.r.map(()=>ignored),[[count[0],count[3]]])
 ]))
 drop([...count,ignored])
 // Each recognized word contributes a sparse record. A right-to-left
 // scan takes the first nonblank entry in each column. The separator
 // supplies one all-default record so an empty prompt is well formed.
 const [head,link]=alloc(2)
 const hi=alloc(Math.ceil(spec.subjects.length/32)),lo=alloc(32)
 const ink=alloc(t.c.length+1),scene=alloc(spec.scenes.length),illum=alloc(t.l.length+1),role=alloc(t.r.length)
 const frame=alloc(1+t.f.length)
 const columns=[t.h,t.u,ink,hi,lo,role,ink,hi,lo,role,ink,hi,lo,illum,scene,ink,frame]
 const defaults=[52,18,0,0,0,1,0,0,0,1,0,0,0,0,0,0,0]
 const blank=alloc(columns.length)
 const records=[]
 const record=(k,at,vals)=>{
    const row=blank.slice()
    for(let j=0;j<vals.length;j++)row[at+j]=vals[j]
    if(at===2||at===6||at===10)row[15]=vals[0]
    records.push([k,[head,...row,f.end]])
 }
 for(const [field,arr] of [[3,t.o],[7,B],[11,C]])
    arr.forEach((g,i)=>record(g,field,[hi[(i+1)>>5],lo[(i+1)&31]]))
 for(const [at,arr,shift] of [[0,t.h,0],[1,t.u,0],[2,t.c,1],[5,t.r,0],[6,bInk,1],[9,link2,0],[10,cInk,1],[13,t.l,1],[14,t.s,1],[16,t.f,1]])
    arr.forEach((g,i)=>record(g,at,[columns[at][i+shift]]))
 for(const k of [...t.q,...t.z,...t.p,gap])record(k,0,[])
 l.run(emit(records,1300))
 l.run(lig(l,[[[f.end,head],link]]))
 const alphabet=range(f.glyphs.length),skip=n=>Array(n).fill(alphabet)
 const scans=[]
 for(const [i,col] of columns.entries())for(const g of col)
    scans.push(reverse(l,[blank[i]],[g],[],[...skip(columns.length),g]))
 // Separate lookups are important. A match in a column cannot mask the
 // advancement of another record in a different column.
 for(let i=0;i<scans.length;i+=150)l.run(l.add(8,scans.slice(i,i+150)))
 l.run(map(blank,columns.map((g,i)=>g[defaults[i]])))
 const unique=new Map(columns.map(col=>[col,alloc(col.length)]))
 const active=columns.map(col=>unique.get(col))
 const anyColor=alloc(ink.length)
 active[15]=anyColor
 l.run(l.chain([head,...columns],columns.map((col,i)=>[i+1,map(col,active[i])])))
 drop([...columns.flat(),link,f.end])
 const [hh,ll,hue,mHi,mLo,verb]=active
 const light=active[13],place=active[14],objects=alloc(spec.subjects.length)
 l.run(lig(l,objects.map((g,i)=>[[mHi[i>>5],mLo[i&31]],g])))
 // [head H L ink A verb ink B verb ink C light scene anyColor frame].
 // A preposition leading to a setting alone is never an interaction.
 l.run(l.add(8,[reverse(l,verb,verb.map(()=>verb[0]),[],[hue,objects[0]])]))
 l.run(l.add(8,hue.slice(1).map((g,i)=>reverse(l,[hue[0]],[g],[ll],[objects,verb[0],...Array(7).fill(range(f.glyphs.length)),anyColor[i+1]]))))
 const index=name=>v.relations.findIndex(r=>r.name===name)
 const item=name=>objects[spec.subjects.indexOf(name)]
 // A context can choose a better vehicle, prop or camera pose. All of
 // these are ordinary learned labels and reusable across prompts.
 const groups=new Map()
 const special=new Map()
 const defaultScenes=[]
 for(const {when,object,role:effective,variant,setting} of v.overrides){
    const r=verb[index(effective)]
    let code=r
    if(setting){
       const key=r+'-'+setting
       if(!special.has(key)){
          const id=f.allocate()
          special.set(key,{id,r,where:place[spec.scenes.indexOf(setting)]})
       }
       code=special.get(key).id
    }
    const k=when+'-'+code
    if(!groups.has(k))groups.set(k,{raw:verb[index(when)],code,labels:[],variants:[]})
    const group=groups.get(k)
    group.labels.push(item(object));group.variants.push(item(variant||object))
 }
 const commands=[]
 for(const {raw,code,labels,variants} of groups.values()){
    const actions=[]
    if(raw!==code)actions.push([0,constant([raw],code)])
    if(labels.some((id,i)=>id!==variants[i]))actions.push([2,map(labels,variants)])
    if(actions.length)commands.push(l.rule([raw,hue,labels],actions))
 }
 if(commands.length)l.run(l.add(6,commands))
 const preset=[...special.values()]
 const verbs=[...verb,...preset.map(q=>q.id)]
 const beforeScene=(k,n)=>[k,...Array(n).fill(verbsAndFields)]
 const verbsAndFields=[...verbs,...objects,...hue,...light]
 for(const n of [6,3])for(const {id,where} of preset)
    defaultScenes.push(reverse(l,[place[0]],[where],beforeScene(id,n)))
 if(defaultScenes.length)l.run(l.add(8,defaultScenes))
 if(preset.length)l.run(map(preset.map(q=>q.id),preset.map(q=>q.r)))
 const mode=alloc(v.layouts.length),all=range(f.glyphs.length),wild=n=>Array(n).fill(all)
 // The two actions describe a joint framing, including which subject
 // takes priority at overlapping sites. The last slot reuses anyColor.
 const find=[]
 for(const [j] of v.relations.entries())find.push(reverse(l,anyColor,anyColor.map(()=>mode[j]),[verb[j],hue,objects,verb[0],hue,objects,light,place]))
 for(const row of v.triples)find.push(reverse(l,anyColor,anyColor.map(()=>mode[row.index]),[verb[index(row.first)],hue,objects,verb[index(row.second)],hue,objects,light,place]))
 find.push(reverse(l,anyColor,anyColor.map(()=>mode[v.defaultTriple])))
 l.run(l.add(8,find))
 const defaultsTo=[]
 for(const n of [6,3])for(const [j,r] of v.relations.entries())if(r.setting)
    defaultsTo.push(reverse(l,[place[0]],[place[spec.scenes.indexOf(r.setting)]],beforeScene(verb[j],n)))
 defaultsTo.push(reverse(l,[place[0]],[place[1]],[objects[0],...wild(6),light.slice(1)]))
 l.run(l.add(8,defaultsTo))
 drop(verb)
 const bank=alloc(spec.scenes.length+v.lights.length),back=bank
 l.run(l.add(8,place.map((g,i)=>reverse(l,[light[0]],[bank[i]],[],[g]))))
 l.run(map(light.slice(1),bank.slice(spec.scenes.length)))
 // [head H L ink A ink B ink C light scene mode frame]. Every field is
 // represented directly in the shaper at this point.
 const scenes=place,selected=hue
 c.header={head,objects,hue,bank,scenes,mode,hh,ll,framing:active[16]}
 if(process.argv.includes('--parser'))return c.header

 const framing=active[16].slice(1)
 // Last two digits select a shot unless the user has specified one.
 const automatic=[]
 for(const k of new Set(v.cameraSeeds)){
    const seeds=ll.filter((_,i)=>v.cameraSeeds[i]===k)
    automatic.push(reverse(l,[active[16][0]],[framing[k]],[seeds,...wild(6),bank,place,mode]))
 }
 l.run(l.add(8,automatic))
 // Split object addresses into two compact words for the fan-out.
 l.run(emit(objects.map((g,i)=>[g,[mHi[i>>5],mLo[i&31]]])))
 const high=alloc(100),low=alloc(100)
 l.run(map(hh,permutation(100,310705).map(i=>high[i])))
 l.run(map(ll,permutation(100,192708).map(i=>low[i])))
 const [trigger]=alloc(1)
 l.run(emit(framing.map(k=>[k,[k,trigger]])))
 const pos=alloc(spec.w*spec.h),x=alloc(spec.w),y=alloc(spec.h)
 l.run(lig(l,tape.flatMap((a,i)=>tape.map((b,j)=>[[a,b],packet[i*spec.symbols+j]]))))
 l.run(emit(packet.map((id,i)=>[id,[cell[i],x[0],y[0]]])))
 l.run(l.add(6,x.map((k,j)=>l.rule([x[0]],[[0,table(l,x[0],[x[(j+1)%x.length]])]],[k,y,cell]))))
 const stepRows=[]
 for(let j=0;j<y.length;j++){
    stepRows.push(l.rule([y[0]],[[0,table(l,y[0],[y[(j+1)%y.length]])]],[y[j],cell,x[0]]))
    stepRows.push(l.rule([y[0]],[[0,table(l,y[0],[y[j]])]],[y[j],cell,x.slice(1)]))
 }
 l.run(l.add(6,stepRows))
 l.run(lig(l,pos.map((g,i)=>[[x[i%x.length],y[Math.floor(i/x.length)]],g])))
 l.run(lig(l,cell.map((g,i)=>[[trigger,g],leading[i]])))
 const src=[selected,mHi,mLo,selected,mHi,mLo,selected,mHi,mLo,back,scenes,mode,framing]
 // Class 0 in the broadcast context must exclude every other field.
 // Give each position its own temporary IDs until fan-out is complete.
 const vars=src.map((a,i)=>i>=3&&i<9?alloc(a.length):a)
 l.run(l.chain([head,high,low,...src],range(6,3).map(i=>[3+i,map(src[i],vars[i])])))
 const marks=new Map([...new Set(vars)].map(group=>[group,f.allocate()]))
 const [a,b]=alloc(2),stride=vars.length+4
 const spots=vars.map(g=>marks.get(g))
 l.run(emit(cell.map((g,i)=>[g,[a,b,...spots,tone[i]]])))
 l.run(map(leading,tone))
 l.run(emit([[pos.at(-1),[pos.at(-1),f.end]]]))
 for(const [ids,end] of marks){
    const copy=dispatch(l,ids[0],ids.map(id=>table(l,end,[id])),stride)
    l.run(l.chain([ids],[[0,copy]]))
 }
 const copyH=dispatch(l,high[0],high.map(x=>table(l,a,[x])),stride)
 const copyL=dispatch(l,low[0],low.map((_,i)=>table(l,b,[low[(i+1)%100]])),stride)
 const rise=table(l,high[0],high.map((_,i)=>high[(i+1)%100]))
 const between=[...vars,tone,pos]
 const carry=l.chain([low[99],...between,high],[[stride-1,rise]])
 const inc=l.chain([high,low,...between,a,b],[[0,copyH],[1,copyL],[1,carry]])
 l.run(l.chain([high],[[0,inc]]))
 for(let i=3;i<9;i++)l.run(map(vars[i],src[i]))
 const random=permutation(10000,871361),noise=alloc(10000)
 l.run(lig(l,random.map((k,i)=>[[high[Math.floor(i/100)],low[i%100]],noise[k]])))
 l.run(lig(l,objects.map((id,i)=>[[mHi[i>>5],mLo[i&31]],id])))
 const quantum=noise.length/spec.symbols
 invariant(Number.isInteger(quantum)&&spec.channels===2,'Use the two-channel input tape')
 const coarse=alloc(spec.symbols),fine=alloc(spec.symbols)
 l.run(emit(tone.map((id,i)=>[id,[coarse[Math.floor(i/spec.symbols)],fine[i%spec.symbols]]])))
 // Sample x_T from the first nibble and rotate the within-cell posterior
 // draw by the second nibble. Later rounds permute the full noise state.
 const tail=[selected,objects,selected,objects,selected,objects,back,scenes,mode,framing]
 l.run(l.add(8,coarse.map((id,i)=>reverse(l,noise,noise.map((_,j)=>noise[j%quantum+quantum*i]),[],[...tail,id]))))
 l.run(l.add(8,fine.map((id,i)=>reverse(l,noise,noise.map((_,j)=>noise[Math.floor(j/quantum)*quantum+(j%quantum+39*i)%quantum]),[],[...tail,coarse,id]))))
 drop([...coarse,...fine])
 const front=alloc(objects.length+v.colors.length)
 l.run(emit(objects.map((id,i)=>[id,[front[i],id]])))
 const paint=front.slice(0,objects.length)
 l.run(l.add(8,selected.slice(1).map((g,i)=>reverse(l,paint,paint.map(()=>front[objects.length+i]),[g]))))
 drop(selected)
 return {head,objects,scenes,front,back,pos,noise,mode,framing}
}
