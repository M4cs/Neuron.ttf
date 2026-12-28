import {lineFor} from './tape.mjs'
import fs from 'node:fs'
const data=JSON.parse(fs.readFileSync(process.argv[2]+'/build.json'))
const controlled=[
 [0,0,0],[1,0,0],[0,42,0],[0,0,42],[7,999999999,999999999],[4,143,75429],[3,0,999999999],[7,123456789,999999999]
]
const cases=data.prompts.map((prompt,i)=>[prompt,i%8,i%8,i%8])
for(const row of controlled)cases.push([data.first,...row])
for(const [prompt,layout,coarse,fine] of cases){
 const x={prompt,layout,coarse,fine}
 console.log(JSON.stringify({...x,line:lineFor(x)}))
}
