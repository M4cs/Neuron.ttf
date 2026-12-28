// Native palette tensor visualizations from model outputs.
import fs from 'node:fs'
import assert from 'node:assert/strict'
import {panel} from '../caststudy/sheet.mjs'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
fs.mkdirSync('pilot',{recursive:true})
const folder=process.argv.includes('--all')?'out/':'pilot/'
const names=fs.readFileSync(folder+'rows.jsonl','utf8').trim().split('\n').map(JSON.parse)
const states=fs.readFileSync(folder+'foreground.u8')
const ids=fs.readFileSync(folder+'codes.u16'),centers=fs.readFileSync(folder+'centers.u8')
const n=names.length
function target(i,via){
 const img=Buffer.alloc(6144)
 for(let j=0;j<6144;j++){
   const y=Math.floor(j/96),x=j%96
   const key=ids.readUInt16LE((i*1536+Math.floor(y/2)*48+Math.floor(x/2))*2)
   const v=via?centers[16*key+8*(y&1)+2*(x&1)]:states[i*6144+j]
   img[j]=v===16?8:v
 }
 return {img}
}
const compare=panel(6,5,2,4)
const words=['fox','frog','toad','robot','penguin','bicycle','motorcycle','rocket','guitar','mushroom','dragon','crown','cow','tree','whale']
for(const [j,key] of words.entries()){
 const i=names.findIndex(v=>v.spellings.includes(key)||v.name===key)
 assert(i>=0,key)
 compare.add(j*2,target(i,false));compare.add(j*2+1,target(i,true))
}
compare.save(folder==='pilot/'?'first':'expanded')
