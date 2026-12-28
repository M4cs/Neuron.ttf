// Lossless factoring of empirical quantile decisions. A conditional table
// carries one column per distinct function of the 81 neighbor contexts. A
// column invariant across contexts requires a single stored value. The
// run remains masked until ALL sites have gathered the current context.
import {range,invariant} from '../../glyph/binary.mjs'
import {typedSingles,scatter} from '../engine/columns.mjs'
import {reverse} from '../type.mjs'

export function factorPosterior(c,{priors,labels,active,pool,span,levels,width,distribution,C,Q}){
 const {l,alloc,run}=c
 const banks=pool.length/width, R=priors.length
 invariant(C===81&&Q%levels===0,'Unsupported posterior')
 const digits=alloc(banks*levels),fixed=alloc(levels)
 const contexts=range(C)
 const group=range(banks).map(()=>range(levels+1).map(()=>[]))
 const rows=range(span).map(()=>[])
 const bySize=range(levels+1).map(()=>0)
 let entries=0
 for(let i=0;i<R;i++){
   const cols=[],address=[],uniform=[]
   const bank=Math.floor(i/span)
   for(let q=0;q<levels;q++){
     const v=contexts.map(t=>{
       const start=(i*C+t)*Q+q*(Q/levels)
       for(let j=1;j<Q/levels;j++)invariant(distribution[start+j]===distribution[start],'Quantile bin mismatch')
       return labels[distribution[start]]
     })
     if(v.every(k=>k===v[0])){
       let j=uniform.indexOf(v[0])
       if(j<0)j=uniform.push(v[0])-1
       address.push(fixed[j])
     }else{
       let j=cols.findIndex(col=>col.every((k,t)=>k===v[t]))
       if(j<0)j=cols.push(v)-1
       address.push(active[j])
     }
   }
   const n=cols.length
   group[bank][n].push(priors[i]);bySize[n]++
   const values=[]
   for(let t=0;t<C;t++)for(let k=0;k<n;k++)values.push(cols[k][t])
   values.push(...uniform)
   // The two inputs have different types. This lookup can be reused on
   // both sides of the four context passes, even at a width of zero.
   rows[i%span].push([digits[bank*levels],address],[pool[bank*width],values])
   entries+=values.length+levels
 }
 const children=typedSingles(l,rows),tables=range(R).map(i=>children[i%span])
 const first=digits.slice(0,levels)
 const pre=range(banks-1,1).map(i=>reverse(l,first,digits.slice(levels*i,levels*(i+1)),[priors.slice(i*span,(i+1)*span)]))
 const pack=[]
 for(let i=0;i<banks;i++)for(let n=0;n<=levels;n++){
   if(!group[i][n].length||(!i&&n===levels))continue
   const src=[],dest=[]
   for(let t=0;t<C;t++)for(let j=0;j<n;j++){
      src.push(active[t*levels+j])
      dest.push(pool[i*width+t*n+j])
   }
   for(let j=0;j<levels-n;j++){
      src.push(fixed[j])
      dest.push(pool[i*width+C*n+j])
   }
   // Use a single reverse pass. Input is strictly ordered. Prior sets
   // partition the sites, so none can be remapped twice in one stage.
   pack.push(reverse(l,src,dest,[group[i][n]]))
 }
 console.log('Factored posterior',JSON.stringify({bySize,entries,previous:R*C*levels,ratio:entries/(R*C*levels)}))
 return {tables,first,
  rank(){
   if(pre.length)run(l.add(8,pre))
   run(scatter(l,priors[0],tables,1))
  },
  pack(){if(pack.length)run(l.add(8,pack))}
 }
}
