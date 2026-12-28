// Compile the frozen caption selector, learned directional pair summaries,
// finite reverse tables and the original COLR payload. No scene data enters here.
import fs from 'node:fs'
import {refine} from './review.mjs'
import {createHash} from 'node:crypto'
import {Bytes, range, invariant} from '../../glyph/binary.mjs'
import {compose} from '../latent/composer.mjs'
import {make,finish,emitFont} from '../latent/decoder.mjs'
import {scatter,typedSingles} from '../family/columns.mjs'
import {reverse,table,axis} from '../type.mjs'

const [bank,src,out]=process.argv.slice(2)
const digest=b=>createHash('sha256').update(b).digest('hex')
const read=f=>JSON.parse(fs.readFileSync(f))
const u16=f=>{const x=fs.readFileSync(f);return new Uint16Array(x.buffer,x.byteOffset,x.length/2)}
const m=read(bank+'/codec.json'),prior=read(src+'/prior.json')
const {tags,groups,radix,D,remap,experts:E,temperature,transition,bins:Q,steps:T,model,review,threshold}=read(out+'/pairs.json')
const {K,R,w,h,prompts}=prior
const raw=fs.readFileSync(out+'/transition.u16')
const draws=new Uint16Array(raw.buffer,raw.byteOffset,raw.length/2)
const source=fs.readFileSync(bank+'/decoder.u8')
invariant(digest(source)===prior.decoder && m.codes===K && prior.composition,'Frozen input mismatch')
invariant(Q===32&&T===8&&temperature===0.45,'Different entropy budget')
invariant(digest(raw)===transition&&draws.length===E*D*D*Q,'Corrupt reverse decisions')
invariant(E<=R && remap.length===R && Math.max(...remap)<E,'Unknown expert ID')
invariant(groups.length===2&&groups.every(g=>g.length===radix**2&&g[0]===0&&Math.max(...g)===D-1),'Invalid pair dictionary')
invariant(tags.length===4&&tags.every(a=>a.length===K+1&&a[K]===0&&Math.max(...a)===radix-1),'Unknown edge class')
const decoder=Buffer.concat([source,Buffer.alloc(m.block*m.block,m.palette.length)])
const c=make('Neuron Cast '+model,out,{...m,codes:m.codes+1,palette:[...m.palette,[53,46,74]]},decoder)
const {f,l,symbols,alloc,run,drop}=c
c.layers=true;c.pair=true
const labels=symbols.slice(0,K),mask=symbols[K]
const alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ234567',lower='abcdefghijklmnopqrstuvwxyz'
const codes=alloc(Q),bar=f.allocate(),letters=alloc(26)
const glyph=ch=>ch===' '?f.space:letters[lower.indexOf(ch)]
for(const ch of lower) f.chars.set(ch.charCodeAt(0),glyph(ch))
for(const [i,ch] of [...alphabet].entries()) f.chars.set(ch.charCodeAt(0),codes[i])
f.chars.set(124,bar);f.chars.set(46,f.end)
const pending=alloc(T*Q)
const {priors,wall}=compose(c,prior,file=>u16(src+'/'+file),{glyph,codes,bar,pending,T,Q})
c.gdef=new Bytes().u32(0x10000).words([12,0,0,0,2,1,priors[0],priors.at(-1),1]).finish()

// Reuse one work alphabet. First compress left/right. Then accumulate
// raw top/bottom while retaining only the compressed horizontal code.
const active=alloc(Q*D*radix**2)
const any=range(f.glyphs.length)
const stride=[-2,2,-(w+1),w+1]
const weight=[1,radix,D,D*radix]
const rules=stride.map((distance,j)=>{
    const n=Q*weight[j]
    const gap=Array(Math.abs(distance)-1).fill(any)
    return range(radix-1,1).map(tag=>{
        const voters=labels.filter((_,z)=>tags[j][z]===tag)
        invariant(voters.length>0,'Empty class')
        return reverse(l,active.slice(0,n),active.slice(n*tag,n*(tag+1)),
                       distance<0?[voters,...gap]:[],distance>0?[...gap,voters]:[])
    })
})
const rows=range(E).map(e=>[[active[0],Array.from(draws.subarray(e*D*D*Q,(e+1)*D*D*Q),k=>labels[k])]])
const ops=typedSingles(l,rows)
const tables=remap.map(v=>ops[v])
const prefix=l.main.slice(),stages=[]
for(let step=0;step<T;step++){
    const begin=l.main.length
    run(table(l,pending[step*Q],active.slice(0,Q)))
    for(const [j,parts] of rules.entries()){
        const pass=run(l.add(8,parts))
        if(j>=2) l.items[pass].flags=2
        if(j%2===1){
            const width=j===1?Q:Q*D
            const compressed=range(width*radix**2).map(i=>active[width*groups[j>>1][Math.floor(i/width)]+i%width])
            run(table(l,active[0],compressed))
        }
    }
    // All same-bin observations are now frozen. Only this pass reveals sites.
    run(scatter(l,priors[0],tables,1))
    stages.push(l.main.slice(begin))
}
if(review){
    const begin=l.main.length
    invariant(digest(fs.readFileSync(out+'/review.u16'))===review,'Review digest')
    const rule=u16(out+'/review.u16')
    refine(c,{tags,groups,D,radix,active,priors,labels,w,rule,threshold})
    stages.push(l.main.slice(begin))
}
const suffix=l.main.length
drop([...priors,wall])
run(l.single(new Map(pending.map(g=>[g,mask]))))
const trace=l.main.slice()
const extra={alphabet,prompts,mask,T,Q,K,N:w*h,R,w,h,structural:true,composition:prior.composition,
             model,review,threshold,final:stages.length,radix,pairs:D,experts:E,transition}
finish(c,'Latent',extra,{prefix,stages,suffix})
l.main=trace
const gsub=axis(l,f,prefix,stages,l.main.slice(suffix))
fs.writeFileSync(out+'/LatentTrace.ttf',emitFont(c,gsub))
