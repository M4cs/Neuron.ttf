// Offline proof. One three-character token per code and no image-specific font payload.
import fs from 'node:fs'
import path from 'node:path'
import {fileURLToPath} from 'node:url'
import {lig} from '../type.mjs'
import {make,finish,digits} from '../latent/decoder.mjs'
const root=path.join(path.dirname(fileURLToPath(import.meta.url)),'out')
for (const name of process.argv.slice(2)) {
  const dir=path.join(root,name)
  const m=JSON.parse(fs.readFileSync(path.join(dir,'codec.json')))
  const c=make('Optic '+name,dir)
  const {f,l,alloc,run,symbols}=c
  // Same two-stage ligatures as latent/detail-proof.mjs. The input is a complete encoded raster.
  const alphabet=alloc(64),prefixes=alloc(Math.ceil(m.codes/64)),tag='.!?'
  if(m.codes>4096*tag.length) throw Error('Unsupported alphabet')
  const high=alloc(tag.length)
  for(const [i,ch] of [...tag].entries()) f.chars.set(ch.charCodeAt(0),high[i])
  for(const [i,ch] of [...digits].entries()) f.chars.set(ch.charCodeAt(0),alphabet[i])
  f.chars.set(124,f.end)
  run(lig(l,prefixes.map((token,i)=>[[high[i>>6],alphabet[i&63]],token])))
  run(lig(l,symbols.map((token,i)=>[[prefixes[i>>6],alphabet[i&63]],token])))
  // The 4x4 book exceeds 65,535 v0 COLR layer records, so it expands to pigment glyphs.
  if(m.block===4) c.compact=true
  else {c.layers=true;c.pair=true}
  finish(c,'Decode',{digits,tag,packing:3,study:'Full encoded image required',projection:m.projection})
}

