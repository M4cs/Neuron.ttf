// 384 coarse draws -> 1,536 fine draws -> 24,576 colors.
// Compile only learned latent decisions, the text grammar and the decoder.
// No landscape files, exemplar encodings or geometry annotations are read.
import {forecast} from './forecast.mjs'
import fs from 'node:fs'
import {fileURLToPath} from 'node:url'
import {Bytes,range,invariant} from '../../glyph/binary.mjs'
import {lig,reverse,table} from '../type.mjs'
import {scatter,typedSingles} from '../family/columns.mjs'
import {tileCounter} from '../family/address.mjs'
import {make,emitFont} from '../latent/decoder.mjs'
import {layers} from '../latent/layers.mjs'
import {read,u16,metadata,baseGlyphs,walls,roll,play,alphabet} from '../latent/skybase.mjs'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const bank=process.argv[2],dir=process.argv[3],kind=process.argv[4],diagnostic=process.argv.includes('--trace')
invariant(['look','lookMode'].includes(kind),'Unknown Sky model')
const mode=kind==='lookMode', q=mode?1:16
const coarse=metadata(bank+'/coarse'),fine=read(bank+'/fine/prior.json')
const layout=u16(bank+'/coarse/layout.u16'),children=u16(bank+'/fine/expand.u16')
const {names}=read(bank+'/coarse/layout.json')
const {atlas,groups}=read(bank+'/fine/context.json')
const decision=u16(bank+'/fine/'+kind+'.u16'),median=u16(bank+'/fine/median.u16')
const m=read(bank+'/codec.json'),book=fs.readFileSync(bank+'/decoder.u8')
const L=layout.length/384
invariant(names.length*8===L&&m.codes===fine.K&&coarse.K*4===children.length&&coarse.K===4096,'Invalid sky bank')
const c=make(mode?'Neuron Sky Edge Mode':'Neuron Sky Edge Sample',dir,{...m,codes:fine.K+1,palette:[...m.palette,[53,46,74]]},Buffer.concat([book,Buffer.alloc(16,16)]))
c.layers=true;c.pair=true
const {run,l,f,alloc,expand,drop,symbols}=c
const alphabetIDs=alloc(32),words=alloc(26),bar=f.allocate()
for(const [i,ch] of [...alphabet].entries())f.chars.set(ch.charCodeAt(0),alphabetIDs[i])
for(const [i,g] of words.entries())f.chars.set(i+97,g)
f.chars.set(124,bar);f.chars.set(46,f.end)
const prompts=names.map(([a,s,v])=>a+' by the '+s+' '+(v==='daylight'?'in daylight':v==='moonlight'?'in moonlight':'at '+v))
const heads=alloc(names.length),slots=alloc(L)
run(lig(l,prompts.map((phrase,i)=>[[...[...phrase].map(ch=>ch===' '?f.space:words[ch.charCodeAt(0)-97]),bar],heads[i]])))
run(lig(l,heads.flatMap((g,i)=>alphabetIDs.map((v,j)=>[[g,v],slots[8*i+j%8]]))))
const raw=alloc(128),parentNoise=alloc(128),childNoise=alloc(128)
run(lig(l,alphabetIDs.flatMap((g,i)=>alphabetIDs.map((v,j)=>[[g,v],raw[(i>>2)*16+(j>>1)]]))))
// A raster pair of fine rows occupies 120 pairs. The first row interleaves
// 24 groups [parent, TL, TR]. The second contains 24 groups [BL, BR].
// No delimiters, coordinates or mode decisions are supplied in the string.
const x=alloc(120),y=alloc(16)
const steps=ids=>ids.map(g=>l.single(new Map([[ids[0],g]])))
expand(raw.map(g=>[g,[x[0],y[0],g]]))
run(tileCounter(l,x,steps(x)))
run(tileCounter(l,y,steps(y),x[0]))
const addr=alloc(384),phase=alloc(4),copy=f.allocate()
run(lig(l,range(1920).map(i=>{
 const j=i%120,k=Math.floor(i/120)
 const target=j<72?(j%3===0?addr[24*k+j/3]:phase[j%3-1]):phase[2+j%2]
 return [[x[j],y[k]],target]
})))
const coarsePrior=alloc(coarse.R),finePrior=alloc(fine.R)
const label=alloc(coarse.K+1),lower=alloc(coarse.K+1)
const coarseActive=alloc(16*81),fineActive=alloc(q*81),preview=f.allocate()
baseGlyphs(c,[raw,phase,coarsePrior,finePrior])
// Broadcast to all addresses, then remove the redundant donors. Only
// parent sites retain a condition from the prompt.
expand([...addr,...phase].map(g=>[g,[copy,g]]))
const calls=typedSingles(l,slots.map((g,i)=>[[copy,[g]],[addr[0],Array.from(layout.subarray(384*i,384*i+384),k=>coarsePrior[k])]]))
run(scatter(l,slots[0],calls,1))
run(l.chain([slots],[[0,scatter(l,slots[0],calls,3)]]))
run(scatter(l,slots[0],calls,1))
drop(slots)
run(l.add(8,[reverse(l,raw,parentNoise,[coarsePrior])]))
// Insert one separator before the first parent of each line. A dedicated
// marker denotes a parent. Column numbers are inferred before the pass.
const pcol=alloc(24),gap=f.allocate()
expand(coarsePrior.map(g=>[g,[pcol[0],gap,g]]),3000)
// Skip the two child markers, their noise and the parent prior via GDEF.
const counter=tileCounter(l,pcol,steps(pcol))
l.items[counter].flags=2
const sub=l.items.findLastIndex((item,id)=>id<counter&&item.type===5)
l.items[sub].flags=2
run(counter)
drop([gap,...pcol.slice(1)])
const pre=l.main.slice()
const parent=roll(c,coarse,label,coarsePrior,parentNoise,coarseActive)
const mid=l.main.length
drop([...coarsePrior,pcol[0]])
run(table(l,parentNoise[0],parentNoise.map(()=>label.at(-1))))
const parentEnd=l.main.length
// The second fine row needs a second copy of its parent's code. A reverse
// bit-test performs this parallel gather with a fixed 24-site stride. The
// original labels never change during the gather, so scan order is inert.
expand([[phase[2],[lower[0],phase[2]]]])
const any=range(f.glyphs.length)
for(let j=0;j<13;j++){
 const d=2**j
 const voters=label.filter((g,i)=>i&d)
 const len=Math.min(d,lower.length-d)
 const ix=run(l.add(8,[reverse(l,lower.slice(0,len),lower.slice(d,d+len),[voters,...Array(23).fill(any)])]))
 l.items[ix].flags=2
}
run(table(l,lower[0],label))
const missing=f.allocate()
const selectors=alloc(4)
run(table(l,phase[0],selectors))
const split=typedSingles(l,label.map((g,i)=>[[selectors[0],i===coarse.K?phase.map(()=>missing):range(4).map(j=>finePrior[children[4*i+j]])]]))
run(scatter(l,label[0],split,1))
run(scatter(l,label[0],split,3))
drop(label)
run(table(l,raw[0],childNoise))
// Missing coarse parents occur only during the first eight display keys.
// They are kept outside the ordinary fine alphabet.
const wall=walls(c,[...finePrior,missing],48)
const bottom=forecast(c,{q,priors:finePrior,pending:childNoise,active:fineActive,atlas,groups,mode,labels:symbols,preview,decision,median})
const bridge=l.main.slice(mid,bottom.ready)
const end=l.main.length
run(table(l,bottom.state[0],bottom.state.map(()=>preview)))
run(scatter(l,finePrior[0],bottom.children,1))
drop([...finePrior,missing,wall])
run(table(l,preview,[symbols.at(-1)]))
const display=l.main.slice(end)
const {gpos,info}=layers(c)
const decode=l.main.slice(end+display.length)
const program=i=>[...pre,...parent.stages.slice(0,Math.min(i,8)).flat(),...bridge,...bottom.stages.slice(0,Math.max(0,i-8)).flat()]
const gsub=play(l,f,range(17).map(i=>[...program(i),...display,...decode]))
const binary=emitFont(c,gsub,gpos)
fs.writeFileSync(dir+'/Sky.ttf',binary)
const stats={bytes:binary.length,GSUB:gsub.length,GPOS:gpos.length,glyphs:f.glyphs.length,passes:l.main.length,lookups:l.items.length}
console.log('Sky',stats)
const meta={...stats,...info,width:192,height:128,block:4,palette:c.palette,symbols,prompts,label,alphabet,steps:16,parents:384,children:1536}
fs.writeFileSync(dir+'/Sky.json',JSON.stringify(meta)+'\n')
if(diagnostic){
 const dump=(name,lists)=>fs.writeFileSync(dir+'/'+name+'.ttf',emitFont(c,play(l,f,lists)))
 const at=l.main.length
 drop([...phase,...raw])
 const done=l.main.slice(at)
 const trim=l.main.slice(mid,parentEnd)
 dump('Parents',range(9).map(i=>[...pre,...parent.stages.slice(0,i).flat(),...trim,...done]))
 const next=l.main.length
 drop([...finePrior,missing,wall])
 run(table(l,bottom.state[0],bottom.state.map(()=>symbols.at(-1))))
 const tail=l.main.slice(next)
 dump('Children',range(9).map(i=>[...program(i+8),...tail]))
}
