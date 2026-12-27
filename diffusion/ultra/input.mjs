import fs from 'node:fs'
import {range,invariant} from '../../glyph/binary.mjs'
import {readWords} from '../atlas/language.mjs'
import {lig,reverse,table,dispatch,permutation} from '../type.mjs'

export function dictionary(spec,dir){
 const atlas=JSON.parse(fs.readFileSync(fs.existsSync(dir+'language.json')?dir+'language.json':'diffusion/atlas/out/vocab.json'))
 const words={}
 for(const [term,[code,rank]] of Object.entries(atlas.words)){
    const kind=code[0],k=+code.slice(1)
    if(code==='q0')words[term]=[code,rank]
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
 return {objects:spec.subjects.slice(1),lights:atlas.lights,colors:atlas.colors,scenes:spec.scenes.slice(1),weathers:[],words}
}
// Reduce arbitrary filler around a subject, a scene, a palette and a
// four-digit seed. The exact same parser is used in the script-free proof.
export function condition(c){
 const {f,l,alloc,vocab:v,spec}=c
 // Consume the same ASCII punctuation as filler before the separator.
 // Only a contiguous tape immediately after "|" initializes pixels.
 const [gap,junk]=alloc(2),tape=alloc(spec.symbols),raw=alloc(spec.symbols)
 const cell=alloc(spec.symbols),tone=alloc(spec.symbols),leading=alloc(spec.symbols)
 const map=(from,to)=>l.single(new Map(from.map((k,i)=>[k,to[i]])))
 l.run(l.chain([raw],[[0,map(raw,tape)]],[[gap,...tape]]))
 l.run(map(raw,raw.map(()=>f.space)))
 const t=readWords(c)
 f.chars.set(124,gap)
 for(const [i,k] of [...spec.alphabet].entries())f.chars.set(k.charCodeAt(0),raw[i])
 const high=alloc(100),low=alloc(100)
 const [head,link,extra]=alloc(3)
 const scenes=alloc(spec.scenes.length),mHi=alloc(Math.ceil(spec.subjects.length/32)),mLo=alloc(32)
 const hue=alloc(v.colors.length+1),lit=alloc(spec.scenes.length+v.lights.length),choice=alloc(spec.scenes.length)
 const selected=alloc(hue.length),second=alloc(hue.length),bank=alloc(lit.length),back=alloc(lit.length*2)
 const [bh,bl,bc,bo,bp,bd,br,bt,bs,bg,bm,bk,empty,known,other,noun,duo]=alloc(17)
 // First word record, after substitution:
 // head H L colorA hiA loA colorB hiB loB scene light pair anyColor seen noun extra end
 const records=[]
 for(const [kind,arr] of Object.entries(t))for(const [k,id] of arr.entries()){
    const row=[head,bh,bl,bc,bo,bp,bd,br,bt,bs,bg,bm,bk,empty,other,extra,f.end]
    if(kind==='o'){
        row[4]=row[7]=mHi[(k+1)>>5];row[5]=row[8]=mLo[(k+1)&31];row[14]=noun
    }
    if(kind==='c')row[3]=row[6]=row[12]=hue[k+1]
    if(kind==='l')row[10]=lit[spec.scenes.length+k]
    if(kind==='s')row[9]=choice[k+1]
    if(kind==='h')row[1]=id
    if(kind==='u')row[2]=id
    records.push([id,row])
 }
 for(let i=0;i<records.length;i+=1400)l.run(l.multiple(new Map(records.slice(i,i+1400))))
 l.run(lig(l,[[[f.end,head],link]]))
 const all=range(f.glyphs.length),wild=n=>Array(n).fill(all)
 const zero=(from,x)=>map(from,from.map(()=>x))
 const turn=map([empty],[known])
 l.run(l.add(6,[l.rule([empty],[[0,turn]],[known,...wild(15)]),l.rule([empty],[[0,turn]],[noun,...wild(14)])]))
 // After the first noun, colors belong to the second slot. A single
 // subject also accepts postfix colors via its separate anyColor field.
 l.run(l.add(8,[reverse(l,hue,hue.map(()=>bc),[],[...wild(9),known]),
                 reverse(l,hue,hue.map(()=>bd),[],[...wild(6),empty])]))
 l.run(l.add(8,[reverse(l,mHi,mHi.map(()=>br),[],[...wild(5),empty]),
                 reverse(l,mLo,mLo.map(()=>bt),[],[...wild(4),empty])]))
 l.run(l.add(8,[reverse(l,[bm],[duo],[],[all,known,noun])]))
 for(const [blank,values] of [[bh,t.h],[bl,t.u],[bc,hue],[bo,mHi],[bp,mLo],[bd,hue],[br,mHi],[bt,mLo],[bs,choice],[bg,lit],[bm,[duo]],[bk,hue]]){
    l.run(l.add(8,values.map(x=>reverse(l,[blank],[x],[],[...wild(15),x]))))
 }
 // A lighting term by itself describes the mountain landscape.
 l.run(l.add(8,[reverse(l,[bs],[choice[1]],[bo,...wild(4)],[lit.slice(spec.scenes.length)])]))
 l.run(l.add(8,hue.map(g=>reverse(l,[bc],[g],[],[...wild(7),bm,g]))))
 l.run(l.single(new Map([[bh,t.h[52]],[bl,t.u[18]],[bc,hue[0]],[bd,hue[0]],[bo,mHi[0]],[bp,mLo[0]],[br,mHi[0]],[bt,mLo[0]],[bs,choice[0]]])))
 l.run(l.add(8,choice.map((g,k)=>reverse(l,[bg],[lit[k]],[g]))))
 const [a,b,col,oh,ol,col2,oh2,ol2,sc,ill,count,trigger]=alloc(12)
 const mixH=permutation(100,310705),mixL=permutation(100,192708)
 const hiClass=alloc(mHi.length),loClass=alloc(mLo.length),hiOther=alloc(mHi.length),loOther=alloc(mLo.length)
 const mode=alloc(2),right=f.allocate()
 l.run(l.chain([head,t.h,t.u,hue,mHi,mLo,hue,mHi,mLo,choice,lit,[bm,duo]],[
    [1,map(t.h,mixH.map(i=>high[i]))],[2,map(t.u,mixL.map(i=>low[i]))],[3,map(hue,selected)],
    [4,map(mHi,hiClass)],[5,map(mLo,loClass)],[6,map(hue,second)],[7,map(mHi,hiOther)],[8,map(mLo,loOther)],
    [9,map(choice,scenes)],[10,map(lit,bank)],[11,map([bm,duo],mode)]
 ]))
 l.run(l.chain([head,high,low,selected,hiClass,loClass,second,hiOther,loOther,scenes,bank,mode,all,all,all,extra],[[15,map([extra],[trigger])]]))
 const pos=alloc(spec.w*spec.h)
 const flags=[...t.h,...t.u,...hue,...lit,...mHi,...mLo,...choice,bm,duo,bk,known,empty,other,noun,extra,link,f.end,gap]
 l.run(zero(flags,junk))
 for(let k=0;k<12;k++)l.run(lig(l,[[[junk,junk],junk]]))
 l.run(lig(l,[[[junk,trigger],trigger]]))
 l.run(lig(l,[[[trigger,junk],trigger]]))
 const x=alloc(spec.w),y=alloc(spec.h)
 l.run(l.multiple(new Map(tape.map((id,i)=>[id,[cell[i],x[0],y[0]]]))))
 l.run(l.add(6,x.map((k,j)=>l.rule([x[0]],[[0,table(l,x[0],[x[(j+1)%x.length]])]],[k,y,cell]))))
 const stepRows=[]
 for(let j=0;j<y.length;j++){
    stepRows.push(l.rule([y[0]],[[0,table(l,y[0],[y[(j+1)%y.length]])]],[y[j],cell,x[0]]))
    stepRows.push(l.rule([y[0]],[[0,table(l,y[0],[y[j]])]],[y[j],cell,x.slice(1)]))
 }
 l.run(l.add(6,stepRows))
 l.run(lig(l,pos.map((g,i)=>[[x[i%x.length],y[Math.floor(i/x.length)]],g])))
 l.run(lig(l,cell.map((g,i)=>[[trigger,g],leading[i]])))
 l.run(l.multiple(new Map(cell.map((g,i)=>[g,[a,b,col,oh,ol,col2,oh2,ol2,sc,ill,count,tone[i]]]))))
 l.run(map(leading,tone))
 l.run(l.multiple(new Map([[pos.at(-1),[pos.at(-1),f.end]]])))
 for(const [ids,end] of [[selected,col],[hiClass,oh],[loClass,ol],[second,col2],[hiOther,oh2],[loOther,ol2],[scenes,sc],[bank,ill],[mode,count]]){
    const copy=dispatch(l,ids[0],ids.map(id=>table(l,end,[id])),13)
    l.run(l.chain([ids],[[0,copy]]))
 }
 const copyH=dispatch(l,high[0],high.map(x=>table(l,a,[x])),13)
 const copyL=dispatch(l,low[0],low.map((_,i)=>table(l,b,[low[(i+1)%100]])),13)
 const rise=table(l,high[0],high.map((_,i)=>high[(i+1)%100]))
 const between=[selected,hiClass,loClass,second,hiOther,loOther,scenes,bank,mode,tone,pos]
 const carry=l.chain([low[99],...between,high],[[12,rise]])
 const inc=l.chain([high,low,...between,a,b],[[0,copyH],[1,copyL],[1,carry]])
 l.run(l.chain([high],[[0,inc]]))
 const random=permutation(10000,871361),noise=alloc(10000)
 l.run(lig(l,random.map((k,i)=>[[high[Math.floor(i/100)],low[i%100]],noise[k]])))
 const cut=f.allocate(),grid=range(f.glyphs.length)
 l.run(l.add(8,[reverse(l,[mode[1]],[right],[],[tone,pos.filter((g,i)=>i%spec.w>=spec.w/2)])]))
 const off=(xs,n,mask)=>reverse(l,xs,xs.map(()=>cut),[],[...Array(n).fill(grid),mask])
 l.run(l.add(8,[off(selected,7,right),off(hiClass,6,right),off(loClass,5,right),
       off(second,4,mode),off(hiOther,3,mode),off(loOther,2,mode)]))
 l.run(lig(l,[...scenes,...second].map(g=>[[cut,cut,cut,g],g])))
 l.run(map(second,selected));l.run(map(hiOther,hiClass));l.run(map(loOther,loClass))
 l.run(lig(l,bank.flatMap((g,i)=>[...mode,right].map((x,j)=>[[g,x],back[i+(j?bank.length:0)]]))))
 const objects=alloc(spec.subjects.length)
 l.run(lig(l,objects.map((id,i)=>[[hiClass[i>>5],loClass[i&31]],id])))
 const quantum=noise.length/spec.symbols
 invariant(Number.isInteger(quantum),'Initial alphabet must divide the seed space')
 l.run(l.add(8,tone.map((id,i)=>reverse(l,noise,noise.map((_,j)=>noise[j%quantum+quantum*i]),[],[selected,objects,scenes,back,id]))))
 l.run(lig(l,tone.flatMap(k=>pos.map(id=>[[k,id],id]))))
 const front=alloc(objects.length+v.colors.length)
 l.run(l.multiple(new Map(objects.map((id,i)=>[id,[front[i],id]]))))
 l.run(lig(l,selected.flatMap((g,i)=>front.slice(0,objects.length).map((id,j)=>[[g,id],i?front[objects.length+i-1]:front[j]]))))
 return {head,link,objects,scenes,front,back,pos,noise}
}
