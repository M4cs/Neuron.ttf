// Exercise the complete v0 palette. Synthetic capacity test, not a trained codec.
import fs from 'node:fs'
import {make,digits} from '../latent/decoder.mjs'
import {range,invariant} from '../../glyph/binary.mjs'
import {lig} from '../type.mjs'
import {layers} from './layers.mjs'
fs.mkdirSync('rainbow',{recursive:true})
const W=256,H=256,K=4096,B=4
const palette=range(65535).map(i=>[Math.round(255*(i>>11)/31),Math.round(255*((i>>5)&63)/63),Math.round(255*(i&31)/31)])
// Two identical cells in the first patch share a single rectangular mask.
// Every CPAL entry appears at least once. 0xffff is not a palette address.
const book=Uint16Array.from(range(W*H),(_,i)=>Math.max(0,i-1))
const spec={width:W,height:H,codes:K,palette,block:B}
const c=make('VQ Palette Probe','rainbow',spec,book)
const {f,l,symbols,alloc,run}=c
const alphabet=alloc(64)
for(const [i,ch] of [...digits].entries())f.chars.set(ch.charCodeAt(0),alphabet[i])
f.chars.set(124,f.end)
run(lig(l,symbols.map((token,i)=>[[alphabet[i>>6],alphabet[i&63]],token])))
const {gpos,info}=layers(c)
const gsub=l.build()
const binary=f.write(gsub,gpos)
invariant(info.layers===65535&&info.paletteEntries===65535,'Insufficient palette test')
const stats={kind:'layers',width:W,height:H,block:B,codes:K,colors:palette.length,synthetic:true,
  bytes:binary.length,GSUB:gsub.length,GPOS:gpos.length,glyphs:f.glyphs.length,passes:l.main.length,
  lookups:l.items.length,positionLookups:info.positionLookups,layers:info.layers,masks:info.masks,
  input:2*K+1,output:3*K+1}
fs.writeFileSync('rainbow/full.ttf',binary)
fs.writeFileSync('rainbow/codec.json',JSON.stringify(spec)+'\n')
fs.writeFileSync('rainbow/full.json',JSON.stringify({...stats,info,scale:f.scale,digits,codec:'rainbow'})+'\n')
fs.writeFileSync('rainbow/decoder.u16',Buffer.from(book.buffer))
console.log(stats)
