// Read four neighboring parent-derived fine experts. Every row is
// [wall, prior, pending, prior, pending, ...] until display projection.
// This step never reads a child target or raster and never sees the prompt.
import {range,invariant} from '../../glyph/binary.mjs'
import {reverse,table} from '../type.mjs'
import {scatter,typedSingles} from '../family/columns.mjs'

export function forecast(c,opts){
    const {f,l,alloc,run}=c
    const {q,priors,pending,active,atlas,groups,mode,labels,preview,decision,median}=opts
    const length=8*q
    invariant((mode?q===1:q===16)&&active.length===81*q&&pending.length===128,'Forecast dimensions')
    invariant(atlas.length===4&&atlas.every(v=>v.length===priors.length+1&&v.at(-1)===0&&v.slice(0,-1).every(g=>g>=1&&g<=4)),'Bad touching sides')
    invariant(groups.length===2&&groups.every(v=>v.length===25&&v.every(g=>g>=0&&g<9)),'Bad axis reduction')
    invariant(decision.length===priors.length*81*q&&median.length===priors.length,'Incomplete decisions')
    const first=alloc(5*length),second=alloc(45*length),state=alloc(81*length)
    const any=range(f.glyphs.length)
    // The mode uses the reveal order only. Samples also retain the 16-way quantile.
    run(table(l,pending[0],pending.map((_,i)=>first[Math.floor(i/16)*q+i%q])))
    function axis(j,left,right,src,out,weight,combine){
        const voters=(k,t)=>priors.filter((_,i)=>atlas[k][i]===t)
        const back=Array(left-1).fill(any)
        const ahead=Array(right-1).fill(any)
        run(l.add(8,range(4).map(i=>reverse(l,src.slice(0,weight),src.slice((i+1)*weight,(i+2)*weight),[voters(2*j,i+1),...back]))))
        const result=t=>src.map((_,i)=>out[combine(i%weight,groups[j][Math.floor(i/weight)+5*t])])
        run(l.add(8,range(4).map(i=>reverse(l,src,result(i+1),[],[...ahead,voters(2*j+1,i+1)]))))
        // Only out-of-bounds or unknown second neighbors still carry the source prefix.
        run(table(l,src[0],result(0)))
    }
    // Count every glyph, including the retained expert. One wall per 97 glyphs.
    axis(0,3,1,first,second,length,(i,x)=>i+x*length)
    axis(1,98,96,second,state,length*9,(i,y)=>{
        const d=i%length,x=Math.floor(i/length)
        return Math.floor(d/q)*81*q+(x+9*y)*q+d%q
    })
    const children=typedSingles(l,priors.map((_,i)=>[
        [active[0],Array.from(decision.subarray(81*q*i,81*q*(i+1)),v=>labels[v])],
        [preview,[labels[median[i]]]]
    ]))
    const stages=[],ready=l.main.length
    // Give each release its own dispatch. Shapers sort and deduplicate lookup IDs.
    for(let t=0;t<8;t++){
        const at=l.main.length
        run(table(l,state[t*81*q],active))
        run(scatter(l,priors[0],children,1))
        stages.push(l.main.slice(at))
    }
    return {stages,children,state,ready}
}
