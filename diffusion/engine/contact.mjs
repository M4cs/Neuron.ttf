// Estimate two scalar attachment offsets per label from the learned
// latent responses. The font receives only class sets and 1-D shifts.
// It still has to evaluate the full projection and posterior at every site.
import {range} from '../../glyph/binary.mjs'
import {reverse} from '../type.mjs'
export function contacts(c,ctx){
 const {m,part,oCodes,region,xy,bins,origin,K}=ctx
 const {w,h}=m
 const clamp=(x,lo,hi)=>Math.max(lo,Math.min(hi,x))
 const feet=[],saddle=[],board=[]
 for(const [j,name] of m.subjects.entries()){
    const counts=new Int32Array(h)
    let sum=0,top=h
    for(let p=0;p<w*h;p++){
       const row=oCodes[j*m.blocks+region[p]]-4
       const index=row*K+xy[p]
       let raw=0
       for(let k=0;k<part.length;k++)raw+=part[k][index]
       // An activation of 6 is a robust interior marker. Subtle
       // highlights and residual noise must not set the seat height.
       if(raw%bins+origin<16)continue
       const y=Math.floor(p/w)
       if(Math.abs(p%w-w/2)<=.055*w)top=Math.min(top,y)
       counts[y]++;sum++
    }
    let y=h-1,n=0
    while(y>0&&(n+=counts[y])<=.01*sum)y--
    feet.push(sum?clamp(Math.round(y+.5-.91*h),-Math.round(.25*h),Math.round(.055*h)):0)
    const seat=name.startsWith('action-')&&top<h
    const shift=target=>seat?clamp(Math.round(top+.5-target*h),-Math.round(.15*h),Math.round(.15*h)):0
    saddle.push(shift(.36));board.push(shift(.42))
 }
 return {feet,saddle,board}
}
export function attach(c,anchors,branch,local,gap,other,hot){
 const {l,txt:{mode,objects},spec:m,vocab:v}=c
 const shifts=[]
 const eligible=mode.filter((_,k)=>v.layouts[k].contact?.[branch])
 for(const [kind,offset] of Object.entries(anchors)){
    const when=mode.filter((_,k)=>v.layouts[k].contact?.[branch]===kind)
    if(!when.length)continue
    for(const delta of new Set(offset)){
       if(!delta)continue
       const labels=objects.filter((_,i)=>offset[i]===delta)
       const target=local.map((_,i)=>i===0?local[0]:local[i+m.w*delta]??local[0])
       shifts.push(reverse(l,hot,target,[],[labels,...other(gap-2),when]))
    }
 }
 if(shifts.length){
    // Reject the entire inactive branch before inspecting individual
    // offsets. This includes all three branches on most solo prompts.
    l.run(l.add(8,[reverse(l,local,hot,[],[...other(gap-1),eligible])]))
    l.run(l.add(8,[...shifts,reverse(l,hot,local)]))
 }
}
