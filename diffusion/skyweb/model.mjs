import fs from 'node:fs'
import path from 'node:path'
import {fileURLToPath} from 'node:url'
import {execFileSync} from 'node:child_process'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
import {lineFor} from './tape.mjs'

const root=fileURLToPath(new URL('.',import.meta.url))
process.chdir(root)
export const args=Object.fromEntries(process.argv.slice(2).map(arg=>{
 const [key,...parts]=arg.split('=')
 assert(['--model','--out','--start','--home','--lab','--prepared','--name'].includes(key),'Unknown argument '+key)
 return [key.slice(2),parts.length?parts.join('='):true]
}))
export const model=args.model||'sky-loop'
assert(/^[a-zA-Z0-9_-]+$/.test(model))
export const out=path.resolve(args.out||(model==='sky-loop'?'baseline':model==='sky-v'?'variational':model))
assert(out.startsWith(root)&&path.relative(root,out),'Output directory must be inside skyweb')
export const site=path.join(out,'site')
export const read=file=>fs.readFileSync(file,'utf8').replace(/^\uFEFF/,'').replaceAll('\r\n','\n')
export const json=file=>JSON.parse(read(file))
export const write=(file,data)=>fs.writeFileSync(path.join(out,file),data)
export const digest=data=>createHash('sha256').update(data).digest('hex')
const folder='../latent/detail/'+model
const meta=json(folder+'/Sky.json'),layouts=json(folder+'/coarse/layout.json')
for(const [key,v] of Object.entries({parents:384,children:1536,width:192,height:128,paired:true,block:4,steps:16,
  alphabet:'ABCDEFGHIJKLMNOPQRSTUVWXYZ234567'}))assert.equal(meta[key],v,key)
assert.equal(meta.label.length,4097)
assert.equal(meta.symbols.length,12289)
const prompts=meta.prompts,phrases=layouts.names
assert.equal(prompts.length,phrases.length)
assert.equal(prompts.length,new Set(prompts).size)
const axes=[0,1,2].map(j=>Array.from(new Set(phrases.map(row=>row[j]))))
assert.equal(axes.reduce((n,q)=>n*q.length,1),prompts.length)
assert.equal(new Set(phrases.map(q=>q.join('\t'))).size,prompts.length)
for(const s of prompts)assert(/^[a-z ]+$/.test(s))
export const name=args.name||(model==='sky-v'?'Sky V':'Sky')
assert(/^[A-Za-z0-9 -]+$/.test(name))
const first=args.start||'flying by the cherry pond at sunset'
assert(prompts.includes(first),'Supply a canonical --start prompt')
export const initial={prompt:first,layout:0,coarse:0,fine:0}
export const line=lineFor(initial)
if(!args.prepared)execFileSync(process.env.PYTHON||'python',['pack.py',folder,out],{stdio:'inherit'})
const transport=json(path.join(out,'transport.json'))
assert.equal(transport.bytes,meta.bytes)
assert.equal(digest(fs.readFileSync(folder+'/Sky.ttf')),transport.source)
assert.equal(digest(fs.readFileSync(path.join(site,'Neuron-Sky.ttf'))),transport.source)
assert.equal(digest(fs.readFileSync(path.join(site,'Neuron-Sky.woff2'))),transport.woff2)
export const data={name,model,first,prompts,phrases,axes,lineDigest:digest(line),transport}
write('build.json',JSON.stringify(data,null,2)+'\n')
