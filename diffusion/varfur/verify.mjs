import fs from 'node:fs'
import {createHash} from 'node:crypto'
import {fileURLToPath} from 'node:url'
import assert from 'node:assert/strict'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const include=fs.readFileSync('include.txt','utf8').trim().split(/\r?\n/)
const hashes=Object.fromEntries(include.filter(k=>k!=='files.json').map(k=>[k,createHash('sha256').update(fs.readFileSync(k)).digest('hex')]))
if(process.argv.includes('--seal'))fs.writeFileSync('files.json',JSON.stringify(hashes,null,2)+'\n')
assert.deepEqual(JSON.parse(fs.readFileSync('files.json')),hashes)
console.log('Verified',Object.keys(hashes).length,'selected file digests')
