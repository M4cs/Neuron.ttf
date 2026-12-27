import fs from 'node:fs'
import {range,invariant} from '../../glyph/binary.mjs'
import {readWords} from '../atlas/language.mjs'
import {lig,reverse,table,dispatch,permutation} from '../type.mjs'

export const palettes={
 ink:'11132b 373860 9ea5c9 f8f5ed',
 red:'230f24 a22044 f14e4b ffdda1',
 orange:'191127 793346 fa8d4d fff4ac',
 yellow:'201529 87432a ffcc48 fffbca',
 green:'081c25 1d6557 84d679 efffb6',
 blue:'0b1231 263db0 5da8f7 ddf8ff',
 purple:'1d113d 5630a5 c28bff fef2e6',
 pink:'250f39 8e2872 ff85ad fff6bd',
 black:'090c18 24253b 757891 dadcec',
 white:'1e2943 617596 b2cdee ffffff',
 cyan:'040f27 0b516a 54d8d6 e5ffe6',
 brown:'241121 673535 c77752 fff1b1',
 gold:'1b0f1f 784227 f8a52a fff5ae',
 sunset:'1d1037 773363 fd7055 ffed94',
 night:'060e23 1a2c62 617fcc b0f5ec',
 sunrise:'201739 78428b ff926f fff1a6',
 aurora:'080f2d 27377c 38cebc e7fc92',
 eclipse:'180f28 721839 fd6634 fedf7a',
 twilight:'1f0f3c 68287c e46292 ffe18e',
 day:'12183c 325e9e 6cd6e5 fffad4',
 neon:'130d31 513099 ef4a99 6affea',
 cosmic:'0a0c27 3c2788 9f64df f7e6bf',
 underwater:'07162a 154982 20abca affeea',
 fire:'1e0c21 882142 ff6333 fff5a0',
 winter:'081832 365388 90bfdc f9faf2',
 violet:'19093c 621f9e c75cca ffe4c7',
 overcast:'1c2131 485978 91a0b8 f1ede2'
}
export function dictionary(spec){
 const atlas=JSON.parse(fs.readFileSync('diffusion/atlas/out/vocab.json'))
 const words={}
 for(const [term,[code,rank]] of Object.entries(atlas.words)){
    const kind=code[0],k=+code.slice(1)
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
    if(ix>0)words[query]=['o'+(ix-1),query==='bigfoot'||query==='red panda'?2:1]
 }
 return {objects:spec.subjects.slice(1),lights:atlas.lights,colors:atlas.colors,scenes:spec.scenes.slice(1),weathers:[],words}
}
// Reduce arbitrary filler around a subject, a scene, a palette and a
// four-digit seed. The exact same parser is used in the script-free proof.
export function condition(c){
 const {f,l,alloc,vocab:v,spec}=c
 const t=readWords(c)
 const names=Object.keys(palettes)
 const colors=alloc(names.length),high=alloc(100),low=alloc(100)
 const [head,link,empty,extra,missing,blankScene]=alloc(6)
 const scenes=alloc(spec.scenes.length),mHi=alloc(35),mLo=alloc(32)
 const lit=alloc(names.length),choice=alloc(spec.scenes.length)
 const [bh,bl,bc,bo,bp,bs]=alloc(6)
 const records=[]
 for(const [kind,arr] of Object.entries(t))for(const [k,id] of arr.entries()){
    const row=[head,bh,bl,bc,bo,bp,bs,extra,f.end]
    if(kind==='o'){row[4]=mHi[(k+1)>>5];row[5]=mLo[(k+1)&31]}
    if(kind==='c'||kind==='l')row[3]=lit[names.indexOf((kind==='c'?v.colors:v.lights)[k])]
    if(kind==='s')row[6]=choice[k+1]
    if(kind==='h')row[1]=id
    if(kind==='u')row[2]=id
    records.push([id,row])
 }
 l.run(l.multiple(new Map(records)))
 l.run(lig(l,[[[f.end,head],link]]))
 const all=range(f.glyphs.length)
 const wild=n=>Array(n).fill(all)
 for(const [blank,values] of [[bh,t.h],[bl,t.u],[bc,lit],[bo,mHi],[bp,mLo],[bs,choice]]){
    l.run(l.add(8,values.map(x=>reverse(l,[blank],[x],[],[...wild(7),x]))))
 }
 const style={mountains:'sunset',city:'aurora',castle:'twilight',islands:'cyan',desert:'gold',forest:'green',ocean:'blue',space:'cosmic',moon:'blue',mars:'fire',underwater:'underwater',jungle:'green',canyon:'orange',volcano:'fire',snow:'winter',lake:'aurora',village:'orange',street:'neon',room:'purple',sky:'day',graveyard:'violet',cafe:'brown',library:'orange'}
 const defaults=spec.scenes.map(s=>names.indexOf(style[s]||'ink'))
 const map=(from,to)=>l.single(new Map(from.map((k,i)=>[k,to[i]])))
 l.run(l.single(new Map([[bh,t.h[52]],[bl,t.u[18]],[bo,mHi[0]],[bp,mLo[0]],[bs,choice[0]]])))
 l.run(l.add(8,choice.map((g,k)=>reverse(l,[bc],[lit[defaults[k]]],[],[all,all,g]))))
 const [a,b,col,oh,ol,sc]=alloc(6)
 const trigger=f.allocate()
 const mixH=permutation(100,310705),mixL=permutation(100,192708)
 l.run(l.chain([head,t.h,t.u,lit,mHi,mLo,choice,extra],[
    [1,map(t.h,mixH.map(i=>high[i]))],[2,map(t.u,mixL.map(i=>low[i]))],[3,map(lit,colors)],
    [6,map(choice,scenes)],[7,map([extra],[trigger])]
 ]))
 // Do not let any other words become part of the projected field.
 const hiClass=alloc(mHi.length),loClass=alloc(mLo.length)
 l.run(l.chain([head,high,low,colors,mHi,mLo],[[4,map(mHi,hiClass)],[5,map(mLo,loClass)]]))
 // Each visible ASCII noise character is the initial state of one
 // pixel. The supplied text contributes noise only. No generated pixel
 // or latent features are passed in from the host.
 const pos=alloc(spec.w*spec.h)
 const [gap,junk]=alloc(2)
 const tape=alloc(4),cell=alloc(4),tone=alloc(4),leading=alloc(4)
 f.chars.set(124,gap)
 for(const [i,k] of [...'~+*#'].entries())f.chars.set(k.charCodeAt(0),tape[i])
 const flags=[...t.h,...t.u,...lit,...mHi,...mLo,...choice,extra,link,f.end,gap]
 l.run(l.single(new Map(flags.map(id=>[id,junk]))))
 for(let k=0;k<11;k++)l.run(lig(l,[[[junk,junk],junk]]))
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
 l.run(l.multiple(new Map(cell.map((g,i)=>[g,[a,b,col,oh,ol,sc,tone[i]]]))))
 l.run(map(leading,tone))
 l.run(l.multiple(new Map([[pos.at(-1),[pos.at(-1),f.end]]])))
 // Broadcast compact tokens without a single per-class pixel array.
 for(const [ids,end] of [[colors,col],[hiClass,oh],[loClass,ol],[scenes,sc]]){
    const copy=dispatch(l,ids[0],ids.map(id=>table(l,end,[id])),8)
    l.run(l.chain([ids],[[0,copy]]))
 }
 const copyH=dispatch(l,high[0],high.map(x=>table(l,a,[x])),8)
 const copyL=dispatch(l,low[0],low.map((_,i)=>table(l,b,[low[(i+1)%100]])),8)
 const rise=table(l,high[0],high.map((_,i)=>high[(i+1)%100]))
 const carry=l.chain([low[99],colors,hiClass,loClass,scenes,tone,pos,high],[[7,rise]])
 const inc=l.chain([high,low,colors,hiClass,loClass,scenes,tone,pos,a,b],[[0,copyH],[1,copyL],[1,carry]])
 l.run(l.chain([high],[[0,inc]]))
 const objects=alloc(spec.subjects.length)
 l.run(lig(l,objects.map((id,i)=>[[hiClass[i>>5],loClass[i&31]],id])))
 const noise=alloc(10000),random=permutation(noise.length,871361)
 l.run(lig(l,random.map((k,i)=>[[high[Math.floor(i/100)],low[i%100]],noise[k]])))
 l.run(l.add(8,tone.map((id,i)=>reverse(l,noise,noise.map((_,j)=>noise[j%2500+2500*i]),[],[colors,objects,scenes,id]))))
 l.run(lig(l,tone.flatMap(k=>pos.map(id=>[[k,id],id]))))
 return {head,link,objects,scenes,colors,pos,noise,defaults}
}
