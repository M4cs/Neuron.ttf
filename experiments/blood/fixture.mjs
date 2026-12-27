// Run from the repository root with "node experiments/blood/fixture.mjs".
// Uses a deterministic slice of the Ultra model, without any rendered data.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import {createHash} from 'node:crypto'
import {pathToFileURL} from 'node:url'
import path from 'node:path'
const dest=new URL('.',import.meta.url)
const base=process.argv[2]?pathToFileURL(path.resolve(process.argv[2])+path.sep):new URL('../../diffusion/',dest)
const {lower,scalar}=await import(new URL('engine/parts.mjs',base))
const source=new URL((process.argv[3]||'hd')+'/out/',base)
const get=n=>fs.readFileSync(new URL(n,source))
const input=get('learned.bin'),weights=get('matrix.i8'),bias=get('bias.i16')
const dict=new Map()
for(let i=0;dict.size<4096&&i<input.length;i+=238){
    const row=input.subarray(i,i+238)
    dict.set(row.toString('base64'),row)
}
assert.equal(dict.size,4096)
const bits=Buffer.concat([...dict.values()])
const rows=Array.from({length:4096},(_,i)=>i)
const hash=value=>createHash('sha256').update(value).digest('hex')
function store(file,buf,sha){
    assert.equal(hash(buf),sha)
    fs.writeFileSync(new URL(file,dest),buf)
}
store('input.bin',Buffer.concat([bits,weights,bias]),'7e0355a8ef0cd51c0a240f896c3968ce1486d7da24a02bf367c740b306e1d69a')
const fixture=[rows,weights,bias,bits,124,-17,256,1904,3]
const original=Buffer.concat(scalar(...fixture))
store('expected.bin',original,'90cc33ce12e3b4ec3d2d09600955ced71e3b78738fe9d24c30a972312008660b')
const times={scalar:[],lower:[]}
assert(original.equals(Buffer.concat(lower(...fixture))))
for(let j=0;j<5;j++){
    for(const fn of j%2?[lower,scalar]:[scalar,lower]){
        const start=performance.now()
        const result=fn(...fixture)
        const stop=performance.now()
        assert(original.equals(Buffer.concat(result)))
        times[fn.name].push(Number((stop-start).toFixed(3)))
    }
}
for(const [key,ms] of Object.entries(times)){
    console.log(key,ms,'median',ms.slice().sort((a,b)=>a-b)[2],'ms')
}
const report={node:process.version,units:'ms',warmups:1,rows:rows.length,sha256:hash(original),times}
fs.writeFileSync(new URL('javascript.json',dest),JSON.stringify(report,null,2)+'\n')
