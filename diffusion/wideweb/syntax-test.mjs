import {phraseIndex} from './syntax.mjs'
import assert from 'node:assert/strict'
import fs from 'node:fs'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const read=file=>JSON.parse(fs.readFileSync(file,'utf8'))
const grammar=phraseIndex(read('../latent/cast/grammar.json'))
const held=read('../caststudy/plan.json').held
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
  const {actor,action,color}=subject, {setting,light}=place
  const values={actor,action,color,setting,light}
  const text=grammar.compose(values,null)
  const match=grammar.parse(text)
  assert.equal(match.subject,subject)
  assert.equal(match.place,place)
  assert.equal(grammar.compose(values,match),text)
  assert(!text.startsWith('a owl'))
  combinations++
  if(held[actor]===action)unseen++
}
for(const sample of read('../latent/cast/cases.json')){
  const {subject,place}=grammar.parse(sample.prompt)
  assert.equal(subject,grammar.subjects[sample.subject])
  assert.equal(place,grammar.settings[sample.world%16])
  assert.equal(held[subject.actor]===subject.action,sample.heldAction)
}
for(const bad of ['a silver toad reading','a purple robot playing the piano','a fox  fishing',' an owl reading','a robot swimming','A|AAA.']){
  assert.equal(grammar.parse(bad),null,bad)
}
assert.equal(accepted,1995000)
assert.equal(combinations,2880)
assert.equal(unseen,480)
assert(maxLength<=160)
console.log({accepted,combinations,unseen,maxLength})
