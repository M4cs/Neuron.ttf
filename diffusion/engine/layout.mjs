// OpenType layout assembly. Chains use logical order even though the binary
// stores its backtrack coverages in reverse order. Each subtable is independent.
import {variationRecords} from '../../glyph/playhead.mjs'
import {Bytes, range, invariant} from '../../glyph/binary.mjs'
function intervals(ids){
 const out=[]
 for(let i=0;i<ids.length;){
    const start=i
    while(i+1<ids.length && ids[i+1]===ids[i]+1)i++
    out.push([ids[start],ids[i],start]);i++
 }
 return out
}
function coverage(ids){
 invariant(ids.length>0,'Empty glyph coverage')
 const groups=intervals(ids), b=new Bytes()
 if(groups.length*3>=ids.length)return b.u16(1).u16(ids.length).words(ids).finish()
 b.u16(2).u16(groups.length)
 for(const group of groups)b.words(group)
 return b.finish()
}
function sortMap(m){return [...m.keys()].sort((a,b)=>a-b)}
function singleBytes(map){
 const ids=sortMap(map),delta=(map.get(ids[0])-ids[0])&65535
 const b=new Bytes()
 if(ids.every(g=>((map.get(g)-g)&65535)===delta))b.words([1,6,delta])
 else b.words([2,6+ids.length*2,ids.length]).words(ids.map(k=>map.get(k)))
 return b.blob(coverage(ids)).finish()
}
function multipleBytes(map){
 const ids=sortMap(map),b=new Bytes();b.u16(1);const cov=b.ref16()
 b.u16(ids.length)
 const refs=ids.map(()=>b.ref16())
 ids.forEach((id,i)=>{const seq=map.get(id)
    invariant(seq.length<=65535,'Glyph expansion too long')
    b.set16(refs[i],b.length);b.u16(seq.length).words(seq)
 })
 b.set16(cov,b.length);return b.blob(coverage(ids)).finish()
}
function consumeBytes(end,keys){
 // Each ligature replaces [end, action] by [end]. No private shaping API.
 const b=new Bytes();b.u16(1);const cov=b.ref16()
 b.words([1,8,keys.length])
 const refs=keys.map(()=>b.ref16())
 keys.forEach((k,i)=>{b.set16(refs[i],b.length-8);b.words([end,2,k])})
 b.set16(cov,b.length);return b.blob(coverage([end])).finish()
}
export class Layout {
 constructor(){
    this.items=[];this.main=[];this.styles=[];this.singles=new Map();this.coverPool=new Map();this.coverRefs=new WeakMap()
 }
 cov(ids) {
    if(!Array.isArray(ids))ids=[ids]
    if(this.coverRefs.has(ids))return this.coverRefs.get(ids)
    const key=ids.join(',')
    if(!this.coverPool.has(key)){
        const ordered=[...new Set(ids)].sort((a,b)=>a-b)
        this.coverPool.set(key,coverage(ordered))
    }
    const result=this.coverPool.get(key);this.coverRefs.set(ids,result);return result
 }
 add(type,parts){
    invariant(parts.length>0,'Empty layout lookup')
    invariant(this.items.length<5300,'Too many lookups. Split the program or reduce data ranges.')
    this.items.push({type,parts});return this.items.length-1
 }
 run(i){this.main.push(i);return i}
 single(map){
    const key=[...map].map(e=>e.join('.')).join(',')
    if(!this.singles.has(key))this.singles.set(key,this.add(1,[singleBytes(map)]))
    return this.singles.get(key)
 }
 multiple(map){return this.add(2,[multipleBytes(map)])}
 consume(end,keys){return this.add(4,[consumeBytes(end,keys)])}
 rule(input,actions,before=[],after=[]){
    invariant(input.length>0&&input.length<=64,'A context needs 1–64 input glyphs')
    invariant(actions.length<=65535,'Too many commands in a single block')
    invariant(Math.max(before.length,after.length)<=64,'Context reaches past 64 glyphs')
    const b=new Bytes(),refs=[]
    b.u16(3)
    for(const group of [[...before].reverse(),input,after]){
       b.u16(group.length)
       for(const ids of group)refs.push([b.ref16(),this.cov(ids)])
    }
    b.u16(actions.length)
    for(const [index,lookup] of actions){
       invariant(index>=0&&index<input.length,'Rule destination outside input')
       invariant(lookup>=0&&lookup<this.items.length,'Invalid child lookup')
       b.words([index,lookup])
    }
    const offsets=new Map()
    for(const [ref,cov] of refs){
       if(!offsets.has(cov)){offsets.set(cov,b.length);b.blob(cov)}
       b.set16(ref,offsets.get(cov))
    }
    return b.finish()
 }
 chain(...args){return this.add(6,[this.rule(...args)])}
 build(tag='rlig',position=false){
    const b=new Bytes()
    b.u32(this.clock?0x10001:0x10000).u16(this.clock?14:10)
    const feat=b.ref16(),list=b.ref16()
    const variation=this.clock?b.ref32():null
    // A single default language for both Latin and unclassified script runs.
    b.u16(2).tag('DFLT').u16(14).tag('latn').u16(14)
    const features=[[tag,this.main],...this.styles]
    b.words([4,0,0,0xffff,features.length,...range(features.length)])
    const featureStart=b.length
    b.set16(feat,featureStart)
    b.u16(features.length)
    const tables=features.map(([key])=>b.tag(key).ref16())
    features.forEach(([,ids],i)=>{
       b.set16(tables[i],b.length-featureStart)
       b.words([0,ids.length]).words(ids)
    })
    const base=b.length
    b.set16(list,base);b.u16(this.items.length)
    const refs=this.items.map(()=>b.ref16())
    const pointers=[],bodies=[]
    // Place short lookups before long ones. All extension headers stay in
    // reach of their lookup, and the body uses a 32-bit offset.
    const order=range(this.items.length).sort((a,c)=>this.items[a].parts.length-this.items[c].parts.length)
    // On long programs, the last extension record may be over 64 KiB
    // from its lookup. Put an initial batch of short extensions between
    // the two header groups. Leave every subtable body on a wide offset.
    const sizes=order.map(i=>this.items[i].parts.length)
    const total=sizes.reduce((n,a)=>n+6+2*a,0)
    const last=sizes.at(-1)||0
    const room=65535-(2+2*order.length+total-6-2*last)
    let gap=0,need=0,partsTotal=0
    for(const size of sizes){
       need=Math.max(need,total+gap+8*(size-1)-65535)
       gap+=6*(size-1)
       partsTotal+=size
    }
    const firstBatch=Math.ceil(need/8)
    if (need)console.log('Offset plan',order.length,partsTotal,total,'advance',firstBatch*8,'of',room)
    invariant(firstBatch*8<=room,'Too many OpenType lookup headers ('+firstBatch*8+' / '+room+')')
    const extension=(start,ref,type,part)=>{
       const ext=b.length
       b.set16(ref,ext-start,'Extension header is out of range')
       b.words([1,type])
       bodies.push({start:ext,ref:b.ref32(),part})
    }
    let advance=firstBatch
    for(const id of order){
        const {type,parts}=this.items[id],start=b.length
        b.set16(refs[id],start-base,'Too many lookup records to address. Simplify the program.')
        b.words([position?9:7,this.items[id].flags||0,parts.length])
        const bins=parts.map(part=>({start,type,part,ref:b.ref16()}))
        for(const row of bins){
           if(advance){extension(start,row.ref,type,row.part);advance--}
           else pointers.push(row)
        }
    }
    for(const {start,ref,type,part} of pointers)extension(start,ref,type,part)
    for(const {start,ref,part} of bodies){
       b.set32(ref,b.length-start);b.blob(part)
    }
    if(this.clock)b.set32(variation,b.length).blob(variationRecords(this))
    return b.finish()
 }
}
// Every moving image is surrounded by invisible position glyphs.
// An X marker changes the second glyph of the pair. Y changes the first.
// This lets the same outline be placed anywhere without a glyph per location.
function positions(axis,sprites,markers) {
 const x=axis==='x',b=new Bytes(),ids=sortMap(markers)
 const n=ids.length
 invariant(n>0 && ids[n-1]-ids[0]+1===n,'Coordinate markers must be contiguous')
 b.u16(2)
 const cov=b.ref16();b.words(x?[0,1]:[2,0])
 const a=b.ref16(),d=b.ref16()
 b.words(x?[n+1,1]:[1,n+1]).u16(0)
 b.words(ids.map(id=>markers.get(id)))
 const zero=b.length;b.words([2,0])
 const cls=b.length;b.words([1,ids[0],n]).words(range(n,1))
 b.set16(a,x?cls:zero);b.set16(d,x?zero:cls)
 b.set16(cov,b.length);b.blob(coverage(x?ids:sprites))
 return b.finish()
}
export function positionTables(sprites,x,y,install=null){
 const l=new Layout()
 for(const [axis,coords] of [['x',x],['y',y]]){
    if(coords.size)l.run(l.add(2,[positions(axis,sprites,coords)]))
 }
 if(install)install(l)
 return l.build('kern',true)
}
