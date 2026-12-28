// Original eight-bin latent sampler beneath the new native controller.
import fs from 'node:fs'
import {createHash} from 'node:crypto'
import {Bytes,range,invariant} from '../../glyph/binary.mjs'
import {table,reverse,axis} from '../type.mjs'
import {scatter,typedSingles} from '../engine/columns.mjs'
import {make,finish,emitFont} from '../latent/decoder.mjs'
import {compose} from './composer.mjs'
const [bank,src,out]=process.argv.slice(2)
const hash=b=>createHash('sha256').update(b).digest('hex')
const read=f=>JSON.parse(fs.readFileSync(f))
const u16=f=>{const b=fs.readFileSync(f);return new Uint16Array(b.buffer,b.byteOffset,b.length/2)}
const m=read(bank+'/codec.json'),prior=read(src+'/prior.json'),plan=read(out+'/plan.json')
const {w,h,R,K,classes,prompts}=prior,{steps:T,bins:Q}=read(src+'/sampler.json')
const codebook=fs.readFileSync(bank+'/decoder.u8')
const draws=u16(src+'/transition.u16')
invariant(hash(codebook)===prior.decoder&&m.codes===K&&draws.length===R*81*Q,'Mismatched sampler')
const decoder=Buffer.concat([codebook,Buffer.alloc(4,m.palette.length)])
const c=make('Neuron Plan',out,{...m,codes:K+1,palette:[...m.palette,[53,46,74]]},decoder)
c.layers=true
const {f,l,alloc,run,drop,symbols}=c
const labels=symbols.slice(0,K),mask=symbols[K]
const chars='abcdefghijklmnopqrstuvwxyz',alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ234567'
const codes=alloc(Q),bar=f.allocate(),words=alloc(26)
const glyph=ch=>ch===' '?f.space:words[chars.indexOf(ch)]
for(const ch of chars)f.chars.set(ch.charCodeAt(0),glyph(ch))
for(const [i,ch] of [...alphabet].entries())f.chars.set(ch.charCodeAt(0),codes[i])
f.chars.set(124,bar);f.chars.set(46,f.end)
const pending=alloc(T*Q)
const {priors,wall}=compose(c,prior,file=>u16((file==='heads.u16'?out:src)+'/'+file),
                            {glyph,codes,bar,pending,T,Q},plan,alphabet)
c.gdef=new Bytes().u32(0x10000).words([12,0,0,0,2,1,priors[0],priors.at(-1),1]).finish()
const active=alloc(Q*81),any=range(f.glyphs.length)
const rules=[-2,2,-(w+1),w+1].map((stride,j)=>[1,2].map(category=>{
    const voters=labels.filter((g,k)=>classes[k]===category)
    const n=Q*3**j
    const gap=Array(Math.abs(stride)-1).fill(any)
    return reverse(l,active.slice(0,n),active.slice(n*category,n*(category+1)),
                   stride<0?[voters,...gap]:[],stride>0?[...gap,voters]:[])
}))
const tables=typedSingles(l,priors.map((_,i)=>[
 [active[0],Array.from(draws.subarray(i*Q*81,(i+1)*Q*81),k=>labels[k])]
]))
const prefix=l.main.slice(),stages=[]
for(let step=0;step<T;step++){
    const begin=l.main.length
    run(table(l,pending[step*Q],active.slice(0,Q)))
    for(const [j,parts] of rules.entries()){
        const pass=run(l.add(8,parts))
        if(j>=2)l.items[pass].flags=2
    }
    run(scatter(l,priors[0],tables,1))
    stages.push(l.main.slice(begin))
}
const suffix=l.main.length
drop([...priors,wall])
run(l.single(new Map(pending.map(k=>[k,mask]))))
const trace=l.main.slice()
const extra={alphabet,prompts,structural:true,mask,T,Q,K,N:w*h,R,w,h,composition:prior.composition,
             planner:'AFHM',quantiles:6,headers:c.selector.headers}
finish(c,'Plan',extra,{prefix,stages,suffix})
l.main=trace
fs.writeFileSync(out+'/PlanTrace.ttf',emitFont(c,axis(l,f,prefix,stages,l.main.slice(suffix))))
l.main=l.main.slice(0,c.selector.passes)
l.items=c.selector.items
fs.writeFileSync(out+'/Selector.ttf',emitFont(c,l.build()))
