// Independently check the prompt front end while fitting the spatial model.
// No pixel, composition or diffusion evidence tables are required here.
import {compose} from './composer.mjs'
import {make,emitFont} from './decoder.mjs'
import {fileURLToPath} from 'node:url'
import fs from 'node:fs'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const dir='cast',bank='detail/castbank'
const composition=JSON.parse(fs.readFileSync(dir+'/grammar.json'))
const m=JSON.parse(fs.readFileSync(bank+'/codec.json'))
const book=Buffer.concat([fs.readFileSync(bank+'/decoder.u8'),Buffer.alloc(16,16)])
const c=make('Cast selector check',dir,{...m,codes:m.codes+1,palette:[...m.palette,[53,46,74]]},book)
const {f,l,alloc}=c
const chars='abcdefghijklmnopqrstuvwxyz',alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ234567'
const codes=alloc(32),bar=f.allocate()
const words=alloc(26),glyph=k=>k===' '?f.space:words[chars.indexOf(k)]
for(const ch of chars)f.chars.set(ch.charCodeAt(0),glyph(ch))
for(const [i,ch] of [...alphabet].entries())f.chars.set(ch.charCodeAt(0),codes[i])
f.chars.set(124,bar);f.chars.set(46,f.end)
const A=composition.subjects.length*16,W=composition.actions.length*4*16
compose(c,{composition,A,W,w:48,h:32,R:3392},null,{glyph,codes,bar,pending:alloc(256),T:8,Q:32})
fs.writeFileSync(dir+'/Selector.ttf',emitFont(c,l.build()))
fs.writeFileSync(dir+'/Selector.json',JSON.stringify(c.selector)+'\n')
console.log('Text-only selector',c.selector)
