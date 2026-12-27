// Some learned subjects have both a side view with a full body and a
// separate portrait. Use the latter when a counter, cockpit, instrument
// or book covers the lower half. A running or jumping actor retains its
// feet. This changes the conditioning label before any pixels are sampled.
import {reverse} from '../type.mjs'
const faces='cat cow dog horse monkey mouse otter pig rabbit tiger'.split(' ')
const foreground=new Set([
 'driving','sailing','kayaking','piloting','driving a taxi','driving a bus','rowing','ballooning','working','computing','gaming',
 'inside','peek','calling','eating','drinking','sipping','serving','winning','reading','writing','listening','headphones',
 'teaching','singing','singing on stage','directing','mixing music','casting','breathing fire','exhaling flames',
 'playing music','playing piano','playing drums','playing cello','playing accordion','playing saxophone','playing violin',
 'playing trumpet','playing cards','playing chess','writing music','playing at the net','dressed','neckwear','glasses',
 'painting','mixing batter','frying','baking','cooking','preparing food','flipping pancakes','stirring','pouring',
 'pouring tea','grilling','experimenting','washing dishes','wearing a bow','looking out','taking a selfie',
 'flying with wings','a dream above the cup','dreaming in a hiding place','preparing a dish','taking a portrait',
 'a dream within a bubble','painting on canvas','performing a magic trick','photographing','a tool at work'
])
const pairs=new Set(['passenger and driver','two on a bus','two pairs of glasses','two hats','reading together','sharing a meal','dance partners','a selfie for two','taking a photo together','two players','a pair of musicians'])
export function wardrobe(spec,layouts){
 const portraits={}
 for (const name of faces){
    const src=spec.subjects.indexOf(name),dst=spec.subjects.indexOf(name+'-face')
    if(src>0&&dst>0)portraits[src]=dst
 }
 const poses=[]
 for(const row of layouts){
    let slots=[]
    if(pairs.has(row.name))slots=[0,1]
    else if(['performing a duet','driver and passenger','sharing a taxi','a shared microphone'].includes(row.name))slots=[0,2]
    else if(row.nest){
       const {outer,child}=row.nest
       slots=[...poses[outer].filter(k=>k<2),...poses[child].map(i=>i+2)]
    }else if(row.attach){
       const {base,kind,owner=0}=row.attach
       slots=[...poses[base]]
       if(['dressed','glasses','neckwear','headphones'].includes(kind)&&!slots.includes(owner))slots.push(owner)
    }else if(row.quad?.kind==='stack')slots=poses[row.quad.base].map(i=>row.quad.bindings[i])
    else if(row.quad?.kind==='pair')slots=[0,2]
    else if(foreground.has(row.name)||foreground.has(row.name.split(' with ')[0]))slots=[0]
    poses.push(slots)
    if(slots.length)row.portraits=slots
 }
 return portraits
}

export function cast(c,bank,scenes,mode,hue,objects){
 const {vocab:v,l}=c
 const from=Object.keys(v.portraits).map(k=>objects[k]),to=Object.values(v.portraits).map(k=>objects[k])
 const updates=[]
 for(let j=0;j<4;j++){
    const modes=mode.filter((_,i)=>v.layouts[i].portraits?.includes(j))
    if(!modes.length)continue
    const tail=Array(3-j).fill([hue,objects]).flat()
    updates.push(reverse(l,from,to,[],[...tail,bank,scenes,modes]))
 }
 if(from.length&&updates.length)l.run(l.add(8,updates))
}
