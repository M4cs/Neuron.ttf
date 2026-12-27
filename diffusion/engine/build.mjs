import fs from 'node:fs'
import {range,sfnt} from '../../glyph/binary.mjs'
import {directory,creditTable} from '../atlas/paint.mjs'
import {Typeface} from '../../glyph/ttf.mjs'
import {Layout} from './layout.mjs'
import {axis} from './replay.mjs'
import {withCheckpoint} from '../checkpoint.mjs'
import {dictionary,condition} from './input.mjs'
import {projection,initialize,render} from './network.mjs'
const started=performance.now()
const dir=process.argv.find(x=>x.startsWith('--dir='))?.slice(6) || 'diffusion/max/out/'
const spec=JSON.parse(fs.readFileSync(dir+'spec.json'))
const vocab=dictionary(spec,dir)
const f=new Typeface(spec.model,spec.w,spec.h),l=new Layout()
const alloc=k=>range(k).map(()=>f.allocate())
const replay=process.argv.includes('--replay')?range(spec.steps+1):process.argv.includes('--quick')?[0,5,10,13,16]:null
const c={dir,spec,vocab,f,l,alloc,replay}
c.txt=condition(c)
console.log('Text',f.glyphs.length,l.items.length)
if(process.argv.includes('--parser')){
    const raw=l.build()
    const bytes=f.write(raw)
    fs.writeFileSync(dir+'Parser.ttf',bytes)
    fs.writeFileSync(dir+'Parser.json',JSON.stringify(c.header))
    fs.writeFileSync(dir+'vocab.json',JSON.stringify(vocab))
    console.log('Parser',bytes.length,'bytes',Object.keys(vocab.words).length,'phrases',vocab.layouts.length,'layouts')
    process.exit(0)
}
c.proj=projection(c)
console.log('Neural projection',f.glyphs.length,l.items.length)
c.field=initialize(c)
console.log('D3PM',f.glyphs.length,l.items.length)
const start=l.main.length
const {gpos,...pixels}=render(c)
const {prefix,stages,states}=c.field
const gsub=axis(l,f,prefix,stages,l.main.slice(start),c.strip)
const tables=directory(f.write(gsub,gpos))
if(c.strip)tables.fvar.writeUInt32BE((spec.steps+1)*65536,28)
tables.GDEF=c.gdef
f.sizes.GDEF=c.gdef.length
const notice=['Fluent-LICENSE.txt','WordNet-LICENSE.txt'].map(file=>fs.readFileSync('diffusion/atlas/data/'+file,'utf8')).join('\n\n')
tables.name=creditTable(tables.name,[[0,f.title+' / Glyph Arcade / Max Bridgland. Uses WordNet 3.0 for word forms. Object training examples derived from Microsoft Fluent Emoji Flat. See License Description.'],[13,notice]])
f.sizes.name=tables.name.length
const bytes=withCheckpoint(f,sfnt(tables),dir)
const stats={bytes:bytes.length,glyphs:f.glyphs.length,lookups:l.items.length,passes:l.main.length,cdfs:c.field.dist,codebook:c.field.counts,
    colors:f.palette.size,layers:f.images.length,tables:f.sizes}
const info={...spec,replay,filmStart:c.film?.[0],projectionGroups:c.proj.splits,anchor:c.proj.anchor,relations:true,duet:true,trio:true,quad:true,states,physical:c.proj.physical,cond:c.proj.cond,...pixels,stats,
    center:c.field.ctx,head:c.txt.head,noise:c.txt.noise[0],position:c.txt.pos[0]}
fs.writeFileSync(dir+'Neuron.json',JSON.stringify(info))
fs.writeFileSync(dir+'vocab.json',JSON.stringify(vocab))
fs.writeFileSync(dir+'Neuron.ttf',bytes)
console.log(stats)
console.log('Compiled in',Math.round(performance.now()-started),'ms')
