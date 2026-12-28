// Compile a foreground-dependent lighting level into the same spatial lookup.
// Shadowed scene values are conditioning indices, before latent sampling.
// The ordinary compact compiler is left untouched. This variant changes
// only the final source assembled for the photographic grammar.
import {registerHooks} from 'node:module'
import fs from 'node:fs'

function shadow(src){
  function once(from,to){
    if(src.split(from).length!==2)throw Error('Unexpected shadow compiler revision at '+from)
    src=src.replace(from,()=>to)
  }
  // A single broadcast is important: a still-live original address is the
  // darkest background tag. Do not let a later regional dispatch see it.
  once('const flat=ring.compactFlat===true||(U>4608&&2*tied===U)','const flat=true')
  once('world.length===M*N','world.length===3*M*N')
  once('clusters.every(v=>v<=R)','clusters.every(v=>v<=R+2)')
  once('const pure=M===1&&clusters.every(v=>v<R)','const pure=false')
  once('const unused=pure?addr:c.symbols.slice(0,N)','const unused=c.symbols.slice(0,2*N)')
  once('unused.length===N&&','unused.length===2*N&&')
  once('v<ids.length?ids[v]:unused[j]',
       'v<R?ids[v]:v===R+2?addr[j]:unused[(v-R)*N+j]')
  // 12,288 symbol IDs hold ordinary and soft site addresses until the
  // world has been resolved. The original addresses hold the deep layer.
  // Both contiguous input ranges fit as private SingleSubst subtables of
  // one existing per-world lookup. No new glyph, lookup, or pass is needed.
  once('const skyRows=range(M).map(i=>table(l,unused[0],Array.from(world.subarray(i*N,i*N+N),v=>priors[v])))',[
    'const skyRows=range(M).map(i=>{',
    '  const plane=t=>Array.from(world.subarray((t*M+i)*N,(t*M+i+1)*N),v=>priors[v])',
    '  table(l,unused[0],[...plane(0),...plane(1)])',
    '  const upper=l.items.pop().parts',
    '  table(l,addr[0],plane(2))',
    '  const lower=l.items.pop().parts',
    '  return l.add(1,[...upper,...lower])',
    '})'
  ].join('\n      '))
  return src
}

const compact=new URL('./wide_compact.mjs',import.meta.url)
registerHooks({
  load(url,ctx,next){
    if(url!==compact.href)return next(url,ctx)
    const body=fs.readFileSync(compact,'utf8').replaceAll('\r\n','\n')
    const needle='  return source\n}'
    if(body.split(needle).length!==2)throw Error('Unexpected compact compiler entry')
    const source=body.replace(needle,()=> '  return ('+shadow.toString()+')(source)\n}')
    return {format:'module',source,shortCircuit:true}
  }
})
await import(compact.href)
