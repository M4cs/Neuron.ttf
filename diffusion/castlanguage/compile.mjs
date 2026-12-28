// Build through the original compiler. A process-local loader inserts
// isolated frontend hooks into the composer in memory, with exact guards.
// The frozen compiler, model and published lab stay untouched.
import fs from 'node:fs'
import path from 'node:path'
import {registerHooks} from 'node:module'
import {fileURLToPath} from 'node:url'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const source=s=>new URL(s,import.meta.url)
const here=fileURLToPath(source('.'))
const tag=process.argv[2]||'sense'
assert(/^[A-Za-z0-9_-]+$/.test(tag))
const out=path.join(here,tag)
const frozen=JSON.parse(fs.readFileSync(source('freeze.json')))
for(const p of ['../latent/composer.mjs','../latent/build.mjs']){
 const digest=createHash('sha256').update(fs.readFileSync(source('frozen/'+path.basename(p)))).digest('hex')
 assert.equal(digest,frozen[p],'The shared compiler changed. Inspect hook sites first.')
}
assert.equal(createHash('sha256').update(fs.readFileSync(source('../latent/detail/cast/Latent.ttf'))).digest('hex'),frozen['../latent/detail/cast/Latent.ttf'])
for(const file of ['codec.json','decoder.u8']){
 fs.copyFileSync(source('../latent/detail/cast/'+file),path.join(out,file))
}
fs.copyFileSync(source('WordNet-LICENSE.txt'),path.join(out,'WordNet-LICENSE.txt'))
const replace=(s,a,b)=>{
 assert.equal(s.split(a).length,2,'Unique compiler hook required at '+a)
 return s.replace(a,b)
}
const composer=source('../latent/composer.mjs')
registerHooks({load(url,context,next){
 if(url===source('../latent/build.mjs').href){
    const body=replace(fs.readFileSync(source('frozen/build.mjs'),'utf8'),'const dir=projection||source','const dir='+JSON.stringify(out))
    return {format:'module',source:body,shortCircuit:true}
 }
 if(url!==composer.href)return next(url,context)
 const imp='import {recognize,protectStart,activate} from '+JSON.stringify(source('frontend.mjs').href)+'\n'
 let body=fs.readFileSync(source('frozen/composer.mjs'),'utf8')
 body=replace(body,' expand(solo.map',' recognize(c,{glyph,bar,subjects,heads,solo,actions,chunks,dictionary})\n expand(solo.map')
 body=replace(body,' const actionRows=', ' protectStart(c,heads)\n const actionRows=')
 body=replace(body,' run(lig(l,codes.flatMap((a,i)=>codes.map((b,j)=>',
    ' const live=activate(c,codes,b0)\n run(lig(l,live.flatMap((a,i)=>live.map((b,j)=>')
 return {format:'module',source:imp+body,shortCircuit:true}
}})
process.argv=[process.execPath,fileURLToPath(source('../latent/build.mjs')),
    'detail/cast','detail/cast','--trace','--layers','--pair']
await import(source('../latent/build.mjs'))
assert(fs.existsSync(path.join(out,'frontend.json')),'The lexical compiler hook did not run.')
