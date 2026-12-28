// One synchronous confidence-gated conditional mode pass after all eight draws.
// A positive-offset ReverseChain lookup sees the neighbor that has already
// been visited. Retain each site's outgoing tags under the temporary prefix
// until the opposite (negative-offset) lookup completes that axis.
import {Bytes,range,invariant} from '../../glyph/binary.mjs'
import {reverse,table} from '../type.mjs'
import {scatter,typedSingles} from '../family/columns.mjs'

export function refine(c,{tags,groups,D,radix,active,priors,labels,w,rule,threshold}){
    const {f,l,run,alloc,expand,drop}=c
    invariant(D===9 && radix===5 && rule.length===priors.length*81,'Review dimensions')
    const keep=threshold>0
    const hold=keep ? alloc(labels.length) : []
    const out=alloc(81),none=f.allocate()
    if(keep){
        c.gdef=new Bytes().u32(0x10000).words([12,0,0,0,2,2,priors[0],priors.at(-1),1,
                                                   hold[0],hold.at(-1),1]).finish()
    }
    const h=active.slice(0,256*5),v=active.slice(256*5,256*5+144*5)
    const edges=labels.map((_,i)=>h[tags.reduce((n,row,j)=>n+4**j*(row[i]-1),0)])
    if(keep)expand(labels.map((g,i)=>[g,[edges[i],hold[i]]]),2600)
    else run(table(l,labels[0],edges))
    // In horizontal passes all glyphs count. In vertical passes IgnoreBaseGlyphs
    // skips both the expert and any retained token. Row walls remain visible.
    const any=range(f.glyphs.length)
    function pair(src,dist,stride,combine){
        const weight=src.length/5
        const gap=Array(dist-1).fill(any)
        const voters=(tag,m)=>src.filter((_,j)=>Math.floor((j%weight)/m)%4===tag)
        const see=parts=>{
            const i=run(l.add(8,parts))
            if(dist===w+1)l.items[i].flags=2
        }
        see(range(4).map(i=>reverse(l,src.slice(0,weight),src.slice(weight*(i+1),weight*(i+2)),
                                     [],[...gap,voters(i,4*stride)])))
        const result=a=>src.map((_,j)=>combine(j%weight,a+5*Math.floor(j/weight)))
        see(range(4).map(i=>reverse(l,src,result(i+1),[voters(i,stride),...gap],[])))
        // At the left and top boundaries the missing neighbor is code zero.
        run(table(l,src[0],result(0)))
    }
    pair(h,keep?3:2,1,(own,context)=>v[groups[0][context]+9*Math.floor(own/16)])
    pair(v,w+1,9,(own,context)=>out[own%9+9*groups[1][context]])
    const rows=priors.map((_,i)=>[[out[0],Array.from(rule.subarray(81*i,81*i+81),k=>k===labels.length?none:labels[k])]])
    const decisions=typedSingles(l,rows)
    // Keep the decision glyph immediately after its expert. A distance-two
    // scatter would split its class table and can skip the first site of a row.
    run(scatter(l,priors[0],decisions,1))
    if(keep){
        // Restore the old code exactly when no candidate was sufficiently certain.
        run(l.add(8,[reverse(l,hold,labels,[[none]],[])]))
        drop([...hold,none])
    }
}
