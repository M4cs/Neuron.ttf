// Offline reconstruction only. Raw reference strings never enter the sampler.
import fs from 'node:fs'
import {lig} from '../type.mjs'
import {insertWalls,spatial} from './spatial.mjs'
import {proof,make,finish,digits} from './decoder.mjs'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
for(const dir of process.argv.slice(2)){
 if(dir.endsWith('/nearest'))proof(dir,true,true)
 const m=JSON.parse(fs.readFileSync(dir+'/codec.json'))
 if(m.codesDigest){
    const c=make('Native target reconstruction',dir)
    c.layers=true;c.pair=true
    const {f,l,alloc,run,symbols}=c
    const alphabet=alloc(64),prefixes=alloc(Math.ceil(m.codes/64)),tag='.!?+@#%=:;,$&*()'
    const high=alloc(tag.length)
    for(const [i,ch] of [...tag].entries())f.chars.set(ch.charCodeAt(0),high[i])
    for(const [i,ch] of [...digits].entries())f.chars.set(ch.charCodeAt(0),alphabet[i])
    f.chars.set(124,f.end)
    run(lig(l,prefixes.map((token,i)=>[[high[i>>6],alphabet[i&63]],token])))
    run(lig(l,symbols.map((token,i)=>[[prefixes[i>>6],alphabet[i&63]],token])))
    finish(c,'Decode',{digits,packing:3,tag})
 }
 else if(!m.context)proof(dir,false,true)
 else{
    const c=make('Conditional patch samples',dir)
    c.layers=true
    const {f,l,alloc,run,symbols}=c
    const alphabet=alloc(64)
    for(const [i,ch] of [...digits].entries())f.chars.set(ch.charCodeAt(0),alphabet[i])
    f.chars.set(124,f.end)
    run(lig(l,symbols.slice(0,m.latentCodes).map((token,i)=>[[alphabet[i>>6],alphabet[i&63]],token])))
    const wall=insertWalls(c,m.latentCodes)
    const settings=spatial(c,wall,fs.readFileSync('design/fit/b2k2048/decoder.u8'))
    finish(c,'Decode',{...settings,digits})
 }
}
