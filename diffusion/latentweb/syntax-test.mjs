import {phraseIndex,heldCombination} from './syntax.mjs'
import assert from 'node:assert/strict'
import fs from 'node:fs'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const source=JSON.parse(fs.readFileSync(process.argv[2]||'../latent/design/grammar.json'))
const grammar=phraseIndex(source.composition||source)
const m=source.composition?source:JSON.parse(fs.readFileSync(process.argv[3]||'../latent/design/fit/joint/Latent.json'))
let n=0,t=0
for(const [phrase,slot]of grammar.prefixes){
  const r=grammar.parse(phrase)
  assert.equal(r.key,slot.i+'/'+slot.at)
  assert.equal(r.prefix,phrase)
  n++
  for(const [suffix,index] of grammar.suffixes){
    const full=phrase+' '+suffix
    const seen=grammar.parse(full)
    assert.equal(seen.key,slot.i+'/'+index,full)
    assert.equal(seen.prefix,phrase)
    assert.equal(seen.suffix,suffix)
    n++
  }
}
for(const s of grammar.subjects)for(const p of grammar.settings){
  const {actor,action,color}=s,{setting,light}=p
  const text=grammar.compose({actor,action,color,setting,light},null)
  const seen=grammar.parse(text)
  assert.equal(seen.subject,s);assert.equal(seen.place,p)
  assert.equal(grammar.compose({actor,action,color,setting,light},seen),text)
  t++
}
for(const input of [...m.prompts,...Object.keys(m.aliases||{})]){
  const seen=grammar.parse(input)
  assert(seen,input)
}
for(const bad of ['A robot fishing','lost fox','a robot with feathers','a fox  fishing',' a robot flying','a fox fishing here!','A|AAA.'])assert.equal(grammar.parse(bad),null,bad)
const held=m.prompts.filter(text=>heldCombination(grammar.parse(text)))
console.log(n,'input forms,',t,'actor/action/color/place/light choices. Featured held-out combinations',held)
