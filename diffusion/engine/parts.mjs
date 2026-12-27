// Exact additive lowering of a trained integer projection. Each group
// contributes a signed partial dot product, never a final activation,
// palette index, or output image. GSUB adds, clamps and gates the results.
import {range,invariant} from '../../glyph/binary.mjs'
import {table,dispatch,lig,reverse} from '../type.mjs'

// Sum four independent 12-bit signed accumulators in one exact JS
// integer. A positive guard in each lane prevents carries and borrows.
// Validate the proof bound against the actual weights before packing.
export function lower(rows,weights,bias,bits,bins,origin,K,D,splits) {
 const kernel=new Int8Array(weights.buffer,weights.byteOffset,weights.length)
 const radix=4096,mid=radix/2,R2=radix*radix,R3=R2*radix,M=K/4
 const limit=new Int32Array(K)
 for(let d=0;d<D;d++)for(let k=0;k<K;k++)limit[k]+=Math.abs(kernel[d*K+k])
 if(K%16||limit.some(v=>v>=mid))return scalar(rows,weights,bias,bits,bins,origin,K,D,splits)
 const columns=new Float64Array(M*D),start=mid*(1+radix+R2+R3)
 for(let j=0;j<columns.length;j++){
    let i=j*4
    columns[j]=kernel[i]+radix*kernel[i+1]+R2*kernel[i+2]+R3*kernel[i+3]
 }
 const result=[],sums=new Float64Array(M),offset=new Int32Array(K)
 const batch=5,pitch=1<<batch
 for(let group=0;group<splits;group++){
    const data=new Uint8Array(rows.length*K)
    result.push(data)
    for(let k=0;k<K;k++)offset[k]=(group===0?bias.readInt16LE(2*k)-origin:0)-mid
    // Cache every sum in small blocks of channels. The input selects
    // the block entry with its own bits, including a short final block.
    const n=Math.ceil((D-group)/(splits*batch))
    const combos=new Float64Array(n*pitch*M)
    for(let g=0;g<n;g++){
       for(let j=1;j<pitch;j++){
          const d=group+(g*batch+31-Math.clz32(j&-j))*splits
          if(d>=D)continue
          const a=(g*pitch+j)*M,b=(g*pitch+(j&(j-1)))*M,w=d*M
          for(let k=0;k<M;k++)combos[a+k]=combos[b+k]+columns[w+k]
       }
    }
    for(let ix=0;ix<rows.length;ix++){
       const at=rows[ix]*(D/8)
       sums.fill(start)
       for(let g=0;g<n;g++){
          let q=0,d=group+g*batch*splits
          for(let j=0;j<batch&&d<D;j++,d+=splits)q|=((bits[at+(d>>3)]>>(d&7))&1)<<j
          if(!q)continue
          const a=(g*pitch+q)*M
          for(let k=0;k<M;k+=4){
             sums[k]+=combos[a+k]
             sums[k+1]+=combos[a+k+1]
             sums[k+2]+=combos[a+k+2]
             sums[k+3]+=combos[a+k+3]
          }
       }
       for(let j=0;j<M;j++){
          const x=sums[j],k=4*j,i=ix*K+k,lo=x>>>0,hi=Math.floor(x/R2)
          data[i]=((((lo&4095)+offset[k])%bins)+bins)%bins
          data[i+1]=(((((lo>>>12)&4095)+offset[k+1])%bins)+bins)%bins
          data[i+2]=((((hi&4095)+offset[k+2])%bins)+bins)%bins
          data[i+3]=((((hi>>>12)+offset[k+3])%bins)+bins)%bins
       }
    }
 }
 return result
}


// General path for future models with a different tile size or range.
export function scalar(rows,weights,bias,bits,bins,origin,K,D,splits) {
 const kernel=new Int8Array(weights.buffer,weights.byteOffset,weights.length)
 const values=range(splits).map(()=>new Uint8Array(rows.length*K))
 const sums=new Int32Array(K)
 for(let group=0;group<splits;group++){
    const data=values[group]
    for(let ix=0;ix<rows.length;ix++){
       if(group===0)for(let k=0;k<K;k++)sums[k]=bias.readInt16LE(2*k)-origin
       else sums.fill(0)
       const at=rows[ix]*(D/8)
       for(let d=group;d<D;d+=splits){
          if((bits[at+(d>>3)]&(1<<(d%8)))===0)continue
          let a=d*K
          for(let k=0;k<K;k++)sums[k]+=kernel[a++]
       }
       for(let k=0;k<K;k++)data[ix*K+k]=((sums[k]%bins)+bins)%bins
    }
 }
 return values
}
export function projectGroups(c,a){
 const {m,ids,rows,weights,bias,bits,bins,origin,K,D,acc,zones,erase,firstSignal,secondSignal,thirdSignal,fourthSignal,bg,sceneWidth}=a
 const {l,f,txt:{scenes,mode,front,back}}=c
 const splits=Number(process.argv.find(x=>x.startsWith('--split='))?.slice(8)??2)
 invariant(splits>=2&&splits<=5,'Use two to five projection groups')
 const cells=acc.slice(0,K),residues=acc.slice(K,K+bins)
 const paper=f.allocate()
 const drop=arr=>l.run(l.multiple(new Map(arr.map(g=>[g,[]]))))
 // Label paper before changing semantic IDs to physical row addresses.
 if(sceneWidth===10)l.run(l.multiple(new Map([[scenes[0],[scenes[0],paper]]])))
 a.resolve()
 drop(zones)
 // Each [tap, embedding] gets a temporary copy of the embedding ID
 // per disjoint group of channels. Keep IDs used as ink or seed intact.
 const groups=[]
 for(let j=0;j<ids.length;j+=3750){
    l.multiple(new Map(ids.slice(j,j+3750).map(id=>[id,Array(splits).fill(id)])))
    groups.push(...l.items.pop().parts)
 }
 const repeat=l.add(2,groups)
 l.run(l.chain([cells,ids],[[1,repeat]]))
 const part=a.part
 for(const [j,slice] of part.entries()){
    const action=range(K).map(k=>{
       const entries=new Uint16Array(ids.length)
       for(let i=0;i<ids.length;i++)entries[i]=residues[slice[i*K+k]]
       if(entries.length<32752)return table(l,ids[0],entries)
       const pieces=[]
       for(let k=0;k<ids.length;k+=30000){
          table(l,ids[k],entries.subarray(k,k+30000))
          pieces.push(...l.items.pop().parts)
       }
       return l.add(1,pieces)
    })
    l.run(dispatch(l,cells[0],action,j+1))
 }
 drop(cells)
 const combine=lig(l,residues.flatMap((g,i)=>residues.map((h,j)=>[[g,h],residues[(i+j)%bins]])))
 l.run(combine)
 for(let k=2;k<splits;k*=2)l.run(l.add(4,l.items[combine].parts))
 const clip=residues.map((g,i)=>Math.max(0,Math.min(31,Math.floor((i+origin+2)/3))))
 l.run(l.add(8,[
    ...(sceneWidth===10?[reverse(l,residues,clip.map(x=>bg[x>=20?9:8]),[],[paper])]:[]),
    reverse(l,residues,clip.map(x=>bg[x>>2]),[],[mode]),
    reverse(l,residues,clip.map(x=>fourthSignal[x]),[],[back]),
    reverse(l,residues,clip.map(x=>thirdSignal[x]),[],[front,fourthSignal]),
    reverse(l,residues,clip.map(x=>secondSignal[x]),[],[front,thirdSignal]),
    reverse(l,residues,clip.map(x=>firstSignal[x]),[],[front])
 ]))
 if(sceneWidth===10)drop([paper])
 return splits
}
