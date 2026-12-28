import fs from 'node:fs'
import {make,digits,decode} from '../latent/decoder.mjs'
import {range,invariant} from '../../glyph/binary.mjs'
import {lig} from '../type.mjs'
import {compact} from './compact.mjs'
import {layers} from './layers.mjs'

function build(out,kind,W,H,colors=0,codec='../latent/b4k1024'){
 const data=JSON.parse(fs.readFileSync(codec+'/codec.json'))
 data.width=W;data.height=H
 const B=data.block,K=data.codes
 const c=make('ShapeLab '+kind+' '+W+' '+colors,codec,data)
 const {f,l,symbols,alloc,run,decoder}=c
 const alphabet=alloc(64)
 invariant(K<=4096,'The diagnostic string carries 12 bits per code')
 for(const [i,ch] of [...digits].entries())f.chars.set(ch.charCodeAt(0),alphabet[i])
 f.chars.set(124,f.end)
 run(lig(l,symbols.map((token,i)=>[[alphabet[i>>6],alphabet[i&63]],token])))
 const at=l.main.length
 let book=decoder
 if(colors){
  // Synthetic CPAL stress case. Exercise high 16-bit palette addresses while
  // preserving the colors actually selected by the learned decoder.
  const active=data.palette, limit=colors-active.length
  invariant(limit>=0,'Palette too short')
  const seen=new Set(active.map(a=>Buffer.from(a).toString('hex')))
  const spare=[]
  for(let i=0;spare.length<limit;i++){
    const x=(i*15731)&0xffffff
    const rgb=[x>>16,(x>>8)&255,x&255]
    if(!seen.has(Buffer.from(rgb).toString('hex')))spare.push(rgb)
  }
  c.palette=[...spare,...active]
  book=Uint16Array.from(decoder,x=>x+limit)
  c.decoder=book
 }
 const {gpos,info}=kind==='compact'?compact(c):kind==='layers'?layers(c):decode(c)
 const gsub=l.build()
 const binary=f.write(gsub,gpos)
 const stats={kind,width:W,height:H,block:B,codes:K,colors:c.palette.length,
  bytes:binary.length,GSUB:gsub.length,GPOS:gpos.length,glyphs:f.glyphs.length,
  passes:l.main.length,lookups:l.items.length,decodePasses:l.main.length-at,
  positionLookups:info.positionLookups||2,positionPasses:info.positionPasses||2,
  layers:info.layers,masks:info.masks,input:2*W*H/(B*B)+1,output:W*H*(kind==='compact'?1+2/(B*B):kind==='layers'?3/(B*B):3)+1}
 const name=out+'/'+kind+'-'+W+'-'+K+(colors?'-p'+colors:'')
 fs.writeFileSync(name+'.ttf',binary)
 fs.writeFileSync(name+'.json',JSON.stringify({...stats,info,scale:f.scale,digits,codec})+'\n')
 console.log(name,JSON.stringify(stats))
}

const [size='96,144,192,288,384,576,768,1152',modes='compact',colors='0',codec='../latent/b4k1024',out='scale']=process.argv.slice(2)
fs.mkdirSync(out,{recursive:true})
for(const w of size.split(',').map(Number))for(const m of modes.split(','))for(const p of colors.split(',').map(Number)){
 try{build(out,m,w,w*2/3,p,codec)}catch(e){console.log('Failed',w,m,p,e.stack.slice(0,400))}
}
