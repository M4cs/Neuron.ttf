// Native absorbing-state reverse diffusion. The compiler accepts only a
// codec, a learned positional prior and learned categorical transitions.
// No source picture, encoded image or per-prompt tape enters this file.
import fs from 'node:fs'
import {createHash} from 'node:crypto'
import {fileURLToPath} from 'node:url'
import {tileCounter} from '../engine/address.mjs'
import {scatter,typedSingles} from '../engine/columns.mjs'
import {spatial} from './spatial.mjs'
import {compose} from './composer.mjs'
import {factorPosterior} from './columnpack.mjs'
import {Bytes,range,invariant} from '../../glyph/binary.mjs'
import {table,lig,reverse,dispatch,axis} from '../type.mjs'
import {make,finish,emitFont} from './decoder.mjs'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const [bank,source,...args]=process.argv.slice(2)
const projection=args.find(s=>s.startsWith('--projection='))?.slice(13)
const dir=projection||source
if(projection)invariant(projection!==source&&projection!==bank,'Use a separate projection folder')
const hash=buf=>createHash('sha256').update(buf).digest('hex')
const read=name=>JSON.parse(fs.readFileSync(name))
const u16=file=>{const f=fs.readFileSync(file);return new Uint16Array(f.buffer,f.byteOffset,f.length/2)}
const original=read(bank+'/codec.json'),prior=read(source+'/prior.json'),sampler=read(source+'/sampler.json')
const m=projection?read(projection+'/codec.json'):original
const independent=args.includes('--independent')
const {w,h,R,K,root,prompts,classes}=prior,{steps:T,bins:Q}=sampler
const N=w*h, G=prior.globalCounts?.length||0
const C=independent?1:81
const distribution=u16(source+(independent?'/independent.u16':'/transition.u16'))
const stride2=(prior.ring?.tiles?.side??1)**2
const clusters=prior.composition?[]:u16(source+(prior.ring?.tiles?'/tiled.u16':'/clusters.u16'))
const dictionary=(dir,m)=>fs.readFileSync(dir+(m.inkBits===16?'/decoder.u16':'/decoder.u8'))
const latentBook=dictionary(bank,original)
invariant(prior.decoder===hash(latentBook)&&K===original.codes,'Different quantizer')
const codebook=projection?dictionary(projection,m):latentBook
if(projection){
    invariant(m.source.decoder===prior.decoder&&m.latentCodes===K&&(m.codes===K||m.context&&m.codes>K||m.vocabulary&&m.codes<=K),'Wrong latent vocabulary')
    invariant(m.projection===hash(codebook)&&m.source.ledger===original.inputRows,'Projection mismatch')
    invariant(JSON.stringify(m.palette)===JSON.stringify(original.palette),'Different palette')
}
invariant(w*m.block===m.width&&h*m.block===m.height&&clusters.length*stride2===N*G,'Different training grid')
invariant(Q===32&&T<=32&&distribution.length===Q*C*R,'Bad posterior array')
const high=m.inkBits===16
invariant(m.palette.length<(high?65535:256),'Palette index representation exceeded')
const decoder=high?Uint16Array.from({length:codebook.length/2+m.block*m.block},(_,i)=>2*i<codebook.length?codebook.readUInt16LE(2*i):m.palette.length)
    :Buffer.concat([codebook,Buffer.alloc(m.block*m.block,m.palette.length)])
invariant(decoder.every(v=>v<=m.palette.length),'Invalid palette index')
const c=make(independent?'Neuron Latent Prior':m.edition?m.edition+' '+m.width:'Neuron Latent',dir,{...m,codes:m.codes+1,palette:[...m.palette,[53,46,74]]},decoder)
const {f,l,alloc,run,expand,drop,symbols}=c
// Dense grids use a smaller output dictionary. Reserve the other selector
// registers here because scatter() indexes one contiguous range of IDs.
if(prior.dense)c.pagedScratch=[...symbols,...alloc(prior.A+prior.W-symbols.length)]
c.layers=args.includes('--layers')
c.pair=args.includes('--pair')
c.compact=args.includes('--compact')
const inputs=m.vocabulary?[...symbols,...alloc(K+1-symbols.length)]:symbols
const labels=inputs.slice(0,K),mask=inputs.at(-1)
if(m.vocabulary?.names?.length)c.outputGroup={names:m.vocabulary.names,ids:alloc(m.vocabulary.names.length)}
const chars='abcdefghijklmnopqrstuvwxyz',alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ234567'
const map=(src,dst)=>l.single(new Map(src.map((q,i)=>[q,dst[i]])))
const codes=alloc(32),bar=f.allocate()
const words=alloc(26),glyph=k=>k===' '?f.space:words[chars.indexOf(k)]
for(const ch of chars)f.chars.set(ch.charCodeAt(0),glyph(ch))
for(const [i,ch] of [...alphabet].entries())f.chars.set(ch.charCodeAt(0),codes[i])
f.chars.set(124,bar);f.chars.set(46,f.end)
const pending=alloc(T*Q)
function simple(){
const latent=alloc(G),start=alloc(G)
const heads=alloc(prompts.length)
const variants=[]
const at=prior.structural?f.allocate():null
// Collapse a frequent four-letter sequence to keep long labels below
// the 64-glyph context bound. Apply the same substitution to the lexicon.
if(at)run(lig(l,[[[...'ing '].map(glyph),at]]))
const formGlyphs=s=>at?[...s.replaceAll('ing ','#')].map(ch=>ch==='#'?at:glyph(ch)):[...s].map(glyph)
for(const [i,text] of prompts.entries()){
    invariant(/^[a-z ]+$/.test(text),'Use lower-case labels')
    const accepted=[text,...Object.keys(prior.aliases||{}).filter(k=>prior.aliases[k]===text)]
    const forms=new Set(accepted.flatMap(form=>[form,form.replace(/^a /,''),form.replace(/^a /,'the ')]))
    for(const form of forms){
        invariant(formGlyphs(form).length<64,'Context too long '+form)
        variants.push([[formGlyphs(form),bar].flat(),heads[i]])
    }
}
run(lig(l,variants))
// One noise digit draws the global latent given a text class.
run(lig(l,heads.flatMap((g,i)=>codes.map((d,j)=>[[g,d],latent[root[i][j]]]))))
// Remaining pairs are [uniform reveal time, independent CDF quantile].
run(lig(l,codes.flatMap((a,i)=>codes.map((b,j)=>[[a,b],pending[Math.floor(i*T/32)*Q+j]]))))
const [copy,wall]=alloc(2),addr=alloc(N),priors=alloc(R)
const x=alloc(w),y=alloc(h),steps=ids=>ids.map(g=>l.single(new Map([[ids[0],g]])))
expand(pending.map(g=>[g,[x[0],y[0],g]]))
run(tileCounter(l,x,steps(x)))
run(tileCounter(l,y,steps(y),x[0]))
run(lig(l,addr.map((id,i)=>[[x[i%w],y[Math.floor(i/w)]],id])))
expand(addr.map(id=>[id,[copy,id]]),2600)
const broadcast=latent.map(g=>table(l,copy,[g]))
run(dispatch(l,latent[0],broadcast,1))
run(l.chain([latent],[[0,dispatch(l,latent[0],broadcast,3)]]))
const atRows=addr.filter((_,i)=>i%w===0)
run(l.add(8,[reverse(l,latent,start,[],[atRows])]))
const cells=latent.map((g,i)=>table(l,addr[0],Array.from(clusters.subarray(i*N,i*N+N),j=>priors[j])))
run(dispatch(l,latent[0],cells));run(dispatch(l,start[0],cells))
drop(latent)
expand(start.map(g=>[g,[priors[0],wall]]))
return {priors,wall}
}
const {priors,wall}=prior.ring?(await import('./photography.mjs')).film(c,prior,{glyph,codes,bar,pending,T,Q,clusters,read:file=>u16(source+'/'+file)}):prior.composition?compose(c,prior,file=>u16(source+'/'+file),{glyph,codes,bar,pending,T,Q}):simple()
c.gdef=new Bytes().u32(0x10000).words([12,0,0,0,2,1,priors[0],priors.at(-1),1]).finish()
// The run is now [distribution class, pending state] per site, with
// one empty site between scanlines. A prior sees no fresh sample from
// its own step. Active values remain in the mask alphabet until the
// four neighbor observations have been made everywhere.
// The 32 tape symbols may quantize to fewer distinct posterior levels.
// Several disjoint ranges then share one child lookup. A reverse rule
// chooses the expert bank using the condition immediately to its left.
const levels=sampler.levels||Q, width=levels*C
const span=prior.expertBank||R, banks=Math.ceil(R/span)
invariant(Q%levels===0&&banks>=1,'Invalid bank width')
const pool=alloc(width*banks),active=pool.slice(0,width)
const folded=prior.folded&&!independent?factorPosterior(c,{priors,labels,active,pool,span,levels,width,distribution,C,Q}):null
const any=range(f.glyphs.length)
const directions=[-2,2,-(w+1),w+1]
const contexts=[]
if(!independent)for(const [j,stride] of directions.entries()){
    const part=[]
    for(const category of [1,2]){
        const voters=labels.filter((g,k)=>classes[k]===category)
        const amount=levels*3**j
        const src=active.slice(0,amount),dst=active.slice(amount*category,amount*(category+1))
        const gap=Array(Math.abs(stride)-1).fill(any)
        part.push(reverse(l,src,dst,stride<0?[voters,...gap]:[],stride>0?[...gap,voters]:[]))
    }
    contexts.push(part)
}
const operators=new Map()
function posteriorTables(){
    const rows=range(span).map(()=>[])
    for(let i=0;i<R;i++){
        const values=[],first=pool[Math.floor(i/span)*width],step=Q/levels
        for(let j=i*Q*C;j<(i+1)*Q*C;j+=step){
            const id=distribution[j]
            for(let a=1;a<step;a++)invariant(distribution[j+a]===id,'Quantile mismatch')
            values.push(labels[id])
        }
        rows[i%span].push([first,values])
    }
    const children=typedSingles(l,rows)
    return range(R).map(i=>children[i%span])
}
const tables=folded?folded.tables:prior.composition?posteriorTables():priors.map((p,i)=>{
    const block=distribution.subarray(i*Q*C,(i+1)*Q*C)
    const key=hash(Buffer.from(block.buffer,block.byteOffset,block.byteLength))
    if(!operators.has(key))operators.set(key,table(l,active[0],Array.from(block,k=>labels[k])))
    return operators.get(key)
})
const prefix=l.main.slice(),stages=[]
for(let step=0;step<T;step++){
    const here=l.main.length
    const first=folded?folded.first:active
    run(table(l,pending[step*Q],range(Q).map(j=>first[Math.floor(j*levels/Q)])))
    if(folded)folded.rank()
    for(const [k,rules] of contexts.entries()){
       const pass=run(l.add(8,rules))
       if(k>=2)l.items[pass].flags=2
    }
    if(folded)folded.pack()
    else if(banks>1)run(l.add(8,range(banks-1,1).map(i=>
        reverse(l,active,pool.slice(i*width,(i+1)*width),[priors.slice(i*span,(i+1)*span)]))))
    run(scatter(l,priors[0],tables,1))
    stages.push(l.main.slice(here))
}
const suffix=l.main.length
drop(m.context?priors:[...priors,wall])
run(map(pending,pending.map(()=>mask)))
const name=independent?'Independent':'Latent'
const beforeDecode=l.main.length
const spatialInfo=m.context?spatial(c,wall,latentBook):{}
if(m.vocabulary){
    const buf=fs.readFileSync(dir+'/map.u16')
    invariant(hash(buf)===m.vocabulary.map,'Different routing')
    const route=u16(dir+'/map.u16'),n=c.outputGroup?.ids.length||1
    invariant(route.length===n*K&&route.every(k=>k<m.codes),'Invalid output code map')
    const values=i=>[...Array.from(route.slice(i*K,(i+1)*K),k=>symbols[k]),symbols.at(-1)]
    if(c.outputGroup){
        const {ids}=c.outputGroup
        const copy=f.allocate()
        // Final projection only. The exact same latent transitions have
        // already run. Read the actor ID from the in-font text parser.
        expand(inputs.map(g=>[g,[copy,g]]),3400)
        const donate=ids.map(g=>table(l,copy,[g]))
        run(scatter(l,ids[0],donate,1))
        run(l.chain([ids],[[0,scatter(l,ids[0],donate,2)]]))
        run(scatter(l,ids[0],ids.map((g,i)=>table(l,inputs[0],values(i))),1))
        drop(ids)
    }else run(table(l,inputs[0],values(0)))
    Object.assign(spatialInfo,{vocabulary:m.vocabulary,inputs})
}
const extra={...spatialInfo,...(high?{inkBits:16}:{}),...(prior.ring?{prefix:prior.ring.S+2,ring:prior.ring}:{}),alphabet,prompts,...(prior.structural?{structural:true,aliases:prior.aliases}:{}),mask,T,Q,K,N,R,G,w,h,independent,sharedTransitions:prior.composition?tables.length:operators.size,...(prior.composition?{composition:prior.composition}:{})}
finish(c,name,extra,{prefix,stages,suffix})
if(args.includes('--trace')){
    l.main=l.main.slice(0,beforeDecode)
    if(m.context)drop([wall])
    if(c.outputGroup)drop(c.outputGroup.ids)
    const gsub=axis(l,f,prefix,stages,l.main.slice(suffix))
    fs.writeFileSync(dir+'/'+name+'Trace.ttf',emitFont(c,gsub))
    if(c.selector&&!independent){
        l.main=l.main.slice(0,c.selector.passes)
        l.items=l.items.slice(0,c.selector.items)
        fs.writeFileSync(dir+'/Selector.ttf',emitFont(c,l.build()))
        fs.writeFileSync(dir+'/Selector.json',JSON.stringify(c.selector)+'\n')
    }
}
