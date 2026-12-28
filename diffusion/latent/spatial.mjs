// Compile a frozen tree of decisions about adjacent low-resolution codes.
// Descendants inherit the neighbor class of their original code. Therefore
// reverse scan order cannot affect another site's votes at any tree depth.
import fs from 'node:fs'
import {createHash} from 'node:crypto'
import {range,invariant} from '../../glyph/binary.mjs'
import {reverse} from '../type.mjs'
import {tileCounter} from '../engine/address.mjs'

export function insertWalls(c,k){
    const {f,l,w,alloc,symbols,run,drop,expand}=c
    const xs=alloc(w),skip=f.allocate()
    expand(symbols.slice(0,k).map(id=>[id,[xs[0],skip,id]]))
    run(tileCounter(l,xs,xs.map(id=>l.single(new Map([[xs[0],id]])))))
    drop([skip,...xs.slice(1)])
    return xs[0]
}
export function spatial(c,wall,reference){
    const {f,l,symbols,run,w,roots,drop,data:m}=c
    const file=fs.readFileSync(roots+'/tree.json')
    const digest=b=>createHash('sha256').update(b).digest('hex')
    invariant(digest(file)===m.context&&digest(reference)===m.source.decoder,'Different context weights')
    const {branches,features,depth}=JSON.parse(file)
    const root=range(m.latentCodes)
    const levels=range(depth).map(()=>new Map())
    for(const [level,src,dst,q,color] of branches){
        invariant(root.length===dst&&src<dst&&level>=0&&level<depth&&q<features.length,'Invalid tree')
        root.push(root[src])
        const layer=levels[level],key=q*16+color
        if(!layer.has(key))layer.set(key,[])
        layer.get(key).push([src,dst])
    }
    const strideIn=m.observationStride||4, sample=m.observations||[0,1,2,3]
    invariant(root.length===m.leaves&&reference.length===m.latentCodes*strideIn,'Wrong code count')
    invariant(sample.length===4&&sample.every(i=>i>=0&&i<strideIn),'Observation outside codebook')
    const all=range(f.glyphs.length)
    const cache=new Map()
    for(const layer of levels){
        const parts=[]
        for(const [key,group] of layer){
            const [dy,dx,p]=features[key>>4]
            const stride=dy*(w+1)+dx
            invariant(stride&&Math.abs(stride)<=64,'Invalid stride')
            const gap=Array(Math.abs(stride)-1).fill(all)
            const token=p*16+(key%16)
            if(!cache.has(token))cache.set(token,symbols.slice(0,m.leaves).filter((_,i)=>reference[root[i]*strideIn+sample[p]]===key%16))
            const voters=cache.get(token)
            group.sort((a,b)=>a[0]-b[0])
            const src=group.map(([k])=>symbols[k]),dst=group.map(([,k])=>symbols[k])
            parts.push(reverse(l,src,dst,stride<0?[voters,...gap]:[],stride>0?[...gap,voters]:[]))
        }
        run(l.add(8,parts))
    }
    drop([wall])
    return {context:m.context,contextPasses:levels.length,latentCodes:m.latentCodes}
}
