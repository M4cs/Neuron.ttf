// Native two-scale latent diffusion utilities. Each tape symbol carries
// noise only. The entire address space is allocated by the shaper.
import fs from 'node:fs'
import {Bytes,range,invariant} from '../../glyph/binary.mjs'
import {lig,reverse,table} from '../type.mjs'
import {scatter,typedSingles} from '../engine/columns.mjs'
import {tileCounter} from '../engine/address.mjs'
export const read=file=>JSON.parse(fs.readFileSync(file))
export const u16=file=>{const f=fs.readFileSync(file);return new Uint16Array(f.buffer,f.byteOffset,f.length/2)}
export const alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ234567'
export function metadata(dir){
 const m=read(dir+'/prior.json'),s=read(dir+'/sampler.json')
 invariant(s.steps===8&&s.bins===32&&s.levels===16,'Invalid temporal schedule')
 const tr=u16(dir+'/transition.u16')
 invariant(tr.length===m.R*81*32&&tr.every((v,i)=>tr[i^1]===v&&v<m.K),'Wrong transitions')
 return {...m,tr,dir}
}
export function baseGlyphs(c,groups){
 const gs=groups.slice().sort((a,b)=>a[0]-b[0])
 const b=new Bytes().u32(0x10000).words([12,0,0,0,2,gs.length])
 let end=-1
 for(const list of gs){
    invariant(list[0]>end&&list.length===list.at(-1)-list[0]+1,'Overlapping GDEF ranges')
    end=list.at(-1)
    b.words([list[0],end,1])
 }
 c.gdef=b.finish()
}
export function walls(c,priors,w){
 const {l,alloc,expand,drop,run}=c
 const x=alloc(w)
 expand(priors.map(g=>[g,[x[0],g]]),3200)
 // tileCounter consumes [column, prior, pending]. It inserts one
 // separator between rows, outside the GDEF ignore set.
 run(tileCounter(l,x,x.map(id=>l.single(new Map([[x[0],id]])))))
 drop(x.slice(1))
 return x[0]
}
export function roll(c,m,labels,priors,pending,active,options={}){
 const {f,l,alloc,run}=c
 const stages=[]
 const q=16,n=q*81
 const tr=m.tr
 const any=range(f.glyphs.length)
 const passes=[]
 for(const [j,stride] of [-1,1,-(m.w+1),m.w+1].entries()){
    const gap=Array(Math.abs(stride)-1).fill(any)
    const rules=[]
    for(const k of [1,2]){
        const read=labels.slice(0,m.K).filter((_,i)=>m.classes[i]===k)
        const count=q*3**j
        rules.push(reverse(l,active.slice(0,count),active.slice(k*count,(k+1)*count),stride<0?[read,...gap]:[],stride>0?[...gap,read]:[]))
    }
    passes.push(rules)
 }
 const extra=options.preview
 const children=typedSingles(l,priors.map((_,i)=>{
    const row=[[active[0],range(n).map(j=>labels[tr[2*(i*n+j)]])]]
    if(extra)row.push([extra,[labels[tr[2*(i*n+q/2)]]]])
    return row
 }))
 // All choices in a bin see only neighbors from earlier bins.
 for(let t=0;t<8;t++){
    const at=l.main.length
    run(table(l,pending[t*q],active.slice(0,q)))
    for(const rules of passes){
        const ix=run(l.add(8,rules))
        l.items[ix].flags=2
    }
    run(scatter(l,priors[0],children,1))
    stages.push(l.main.slice(at))
 }
 return {stages,children}
}
export function play(l,f,programs){
 // Curve keys select a prefix and its corresponding display projection.
 const n=programs.length-1
 f.playhead=n
 l.main=programs[n]
 const raw=l.build()
 const v=new Bytes().words([1,0]).u32(n)
 const refs=range(n).map(()=>[v.ref32(),v.ref32()])
 const start=i=>Math.max(-16384,Math.round((i-.5-n)*16384/n))
 for(let i=0;i<n;i++){
    const [condition,sub]=refs[i]
    v.set32(condition,v.length)
    v.u16(1).u32(6).words([1,0,start(i),start(i+1)-1])
    v.set32(sub,v.length)
    v.words([1,0,1,0]).u32(12)
    v.words([0,programs[i].length,...programs[i]])
 }
 const u16=i=>256*raw[i]+raw[i+1]
 return new Bytes().u32(0x10001).words([u16(4)+4,u16(6)+4,u16(8)+4]).u32(raw.length+4)
    .blob(raw.slice(10)).blob(v.finish()).finish()
}
