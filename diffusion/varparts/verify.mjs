import fs from 'node:fs'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
const path=k=>new URL(k,import.meta.url)
const list=k=>fs.readFileSync(path(k),'utf8').trim().split(/\r?\n/)
const own=list('whitelist.txt'),includes=list('dependencies.txt')
assert.deepEqual(own,list('include.txt'))
assert(new Set(own).size===own.length)
const hashes={}
for(const k of [...own,...includes]){
 if(k==='files.json')continue
 const bytes=fs.readFileSync(path(k))
 const v=(/\.(png|npz)$/.test(k))?bytes:Buffer.from(bytes.toString('utf8').replace(/\r\n/g,'\n'))
 hashes[k]=createHash('sha256').update(v).digest('hex')
}
if(process.argv.includes('--record')&&!fs.existsSync(path('files.json')))fs.writeFileSync(path('files.json'),JSON.stringify(hashes,null,2)+'\n',{flag:'wx'})
assert.deepEqual(hashes,JSON.parse(fs.readFileSync(path('files.json'))))
console.log('Verified',own.length,'listed files and',includes.length,'sibling inputs.')
