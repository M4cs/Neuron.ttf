import {phraseIndex,selection,selectSeed} from './syntax.mjs'
import assert from 'node:assert/strict'
import fs from 'node:fs'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const read=file=>JSON.parse(fs.readFileSync(file,'utf8'))
const meta=read(process.argv[2]||'../latent/detail/unified/Latent.json')
const grammar=phraseIndex(meta.composition)
const held=read('../latent/detail/unibank/split.json').excluded.map(q=>q.join('/'))
let accepted=0, combinations=0, unseen=0, maxLength=0
for(const [prefix,slot] of grammar.prefixes){
  const r=grammar.parse(prefix)
  assert.equal(r.key,slot.i+'/'+slot.at)
  assert.equal(r.prefix,prefix)
  accepted++
  for(const [suffix,index] of grammar.suffixes){
    const text=prefix+' '+suffix
    const match=grammar.parse(text)
    assert.equal(match.key,slot.i+'/'+index,text)
    assert.equal(match.prefix,prefix)
    assert.equal(match.suffix,suffix)
    maxLength=Math.max(maxLength,text.length)
    accepted++
  }
}
for(const subject of grammar.subjects)for(const place of grammar.settings){
  const {actor,action,color}=subject, {setting,light,view}=place
  const values={actor,action,color,setting,light,view}
  const text=grammar.compose(values,null)
  const match=grammar.parse(text)
  assert.equal(match.subject,subject)
  assert.equal(match.place,place)
  assert.equal(grammar.compose(values,match),text)
  assert(!text.startsWith('a owl'))
  combinations++
  if(held.includes([actor,action,setting].join('/')))unseen++
}
for(const prompt of meta.prompts)assert(grammar.parse(prompt),prompt)
for(const seed of [0,1,9,10,19,20,29,30,31,32,67,5238,999999999]){
  for(let pose=0;pose<10;pose++)for(let landscape=0;landscape<3;landscape++){
   const n=selectSeed(seed,{pose,landscape})
   assert(n>=0&&n<=999999999)
   assert.deepEqual(selection(n),{pose,landscape})
  }
}
for(const bad of ['a silver toad reading','a purple robot playing the piano','a fox  fishing',' an owl reading','a robot swimming','A|AAA.']){
  assert.equal(grammar.parse(bad),null,bad)
}
assert.equal(accepted,17503200)
assert.equal(combinations,9568)
assert.equal(unseen,286)
assert(maxLength<=160)
console.log({accepted,combinations,unseen,maxLength})
