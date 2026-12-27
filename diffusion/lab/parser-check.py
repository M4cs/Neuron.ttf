"""Compare the editor's displayed terms to the real text-only GSUB parser.
First compile Parser.ttf with the compiler's --parser option.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(1, str(HERE.parents[1] / "engine"))
sys.path.insert(1, str(HERE.parent / "engine"))
from parse import Parser

model = next((v for v in sys.argv[1:] if not v.startswith("-")), "xl")
folder = (
    HERE / os.environ["LAB_MODEL_OUT"]
    if "LAB_MODEL_OUT" in os.environ
    else HERE.parent / model / "out"
)
parser = Parser(folder)
source = r"""
import fs from 'node:fs'
import {pathToFileURL} from 'node:url'
const {lexicon,packFallback}=await import(pathToFileURL(process.argv[1]))
const v=JSON.parse(fs.readFileSync(process.argv[2]))
const d=lexicon(packFallback(v),true,true,true)
const text=new Set([
 "I'd like to see a blue toad driving a red car.",
 "It's a fox that's wearing sunglasses on the beach.",
 "Let's make a picture of a banana on the moon.",
 "A dog's face in front of a starry night sky.",
 "I’d love a cozy cabin at night.",
 "Can you draw a cat, but don't draw a dog?",
 "A green robot that's eating a cheeseburger.",
 "Please render a 3D rose in 4K.",
 "They're riding a bus in a cityscape.",
 'a blue toad driving a car','a blue toad in a truck in the forest',
 'three red foxes','two pink bunnies on the road','a cat in blue',
 'a blue toad wearing a gold crown driving a red car','a fox and a blue robot',
 'a blue dog and a cat wearing a crown','cat and dog riding a truck',
 'a pilot on a horse flying a jet','a pilot flying a jet riding a horse',
 'a robot behind a cat wearing glasses at sunset',
 'a cat in a car wearing sunglasses in the forest',
 'a red fox holding a blue cat chasing a green parrot in the forest at night',
 'three blue frogs driving a car','two red foxes and a blue robot',
 'a cat and two pink rabbits','a cat and a dog in blue','a dog and a cat and a fox in pink',
 'sunset','two unknown words cat','a cat holding a crown','a dog with glasses',
 'a red cat wearing a crown driving a yellow truck at night','a cat in a boat',
 'a panda inside a plane','a robot playing a guitar', 'a blue toad driving a car and a fox',
 'a cat in a convertible and a dog on a board','a cat in a forest next to a robot'
])
if(v.cameras?.length)for(const [i,camera] of v.cameras.entries()){
 const lens=d.index.get('f'+i)?.phrase
 if(!lens)continue
 text.add(lens+', a blue toad wearing a gold crown driving a red car')
 text.add('three cats in a forest, '+lens)
 text.add(lens+' fixed shot a blue dog')
 text.add('a dargon '+lens+' holding a balloon at night')
}
if(v.languages){
 for(const term of ['1080p','16x9','747','abc12','1980s','32x32','4K']){
    text.add(term+' a blue toad driving a red car')
 }
 for(const sample of [
  'langes un sapo azul conduciendo un coche rojo',
  'langfr un crapaud bleu qui conduit une voiture rouge',
  'langit un rospo blu alla guida di una macchina rossa',
  'langpt um sapo azul dirigindo um carro vermelho',
  'langde eine blaue Kröte fährt ein rotes Auto',
  'langde eine weiße Katze und ein schwarzer Hund',
  'langes dos pájaros azules','langfr deux oiseaux bleus',
  'langpt dois pássaros azuis','langit due uccelli blu',
  'langde zwei blaue Vögel','langes gato blanco y perro negro',
  'langfr un chat blanc et un chien noir','langit un gatto bianco e un cane nero',
  'langpt um gato branco e um cachorro preto'
 ]){
    text.add(sample)
    text.add(sample.slice(7))
    if(v.cameras?.length)text.add(sample+', fixed shot')
 }
 if(process.argv.includes('--all')||process.argv.includes('--languages')){
    for(const [marker,lang] of Object.entries(v.languages.markers)){
       for(const [phrase,[key]] of Object.entries(v.languages.locales[lang])){
          const q=key[0]==='r'?'robot '+phrase+' tiger':key[0]==='q'?phrase+' robot':key[0]==='c'?'robot '+phrase:phrase
          text.add(marker+' '+q)
       }
    }
    for(const phrase of Object.keys(v.languages.shared))text.add(phrase)
 }
}
for(const row of v.overrides){
 const id=v.relations.findIndex(r=>r.name===row.when)
 const verb=d.index.get('r'+id)?.phrase,obj=d.index.get('o'+v.objects.indexOf(row.object))?.phrase
 if(!verb||!obj)continue
 for(const start of ['a blue cat ','a red fox wearing a gold crown ']){
   text.add(start+verb+' a green '+obj)
 }
}
const first=v.relations.map((r,i)=>d.index.get('r'+i)?.phrase).filter(Boolean)
for(const a of first)for(const b of first)text.add('a blue fox '+a+' a red robot '+b+' a green owl')
if(process.argv.includes('--all')){
 for(const word of Object.keys(v.words))text.add(word)
 for(const word of Object.keys(v.fallback||{}))text.add(word)
}
// Include unknown words around a recognized multi-token noun, repeated
// nouns and contextual action markers. A fallback must never cross a
// recognized word or be consumed out of reading order.
let sampled=0
for(const word of Object.keys(v.fallback||{})){
 if((sampled++)%199)continue
 text.add('a blue '+word+' holding a red robot at night')
 text.add(word+' a golden retriever behind two '+word)
 text.add('a cat wearing a green '+word+' in a convertible')
}
let i=0
for(const words of text){
 const q=words+' '+String((++i*457)%10000).padStart(4,'0')
 const {slots:s,layout}=d.scan(q)
 const id=entry=>entry?(entry.resolvedIndex??entry.i)+1:0
 const key=s.seed?.i??5218
 const scene=id(s.s)
 const bank=s.l?1+v.scenes.length+s.l.i:scene
 const role=s.r?.resolved||s.r?.name||'beside'
 const mode=s.o3?(layout?.index??v.defaultTriple):s.o2?v.relations.findIndex(r=>r.name===role):0
 const expected=[Math.floor(key/100),key%100,id(s.c),id(s.o),id(s.c2),id(s.o2),id(s.c3),id(s.o3),bank,scene,mode]
 if(v.cameras?.length)expected.push(id(s.f))
 console.log(JSON.stringify([q,expected]))
}
"""
rows = subprocess.check_output(
    [
        "node",
        "--input-type=module",
        "-e",
        source,
        HERE / "lexicon.mjs",
        folder / "vocab.json",
        *sys.argv[2:],
    ]
).splitlines()
failed = []
for i, row in enumerate(rows):
    words, want = json.loads(row)
    try:
        got = parser.parse(words)
    except (AssertionError, IndexError, KeyError, ValueError) as exc:
        failed.append((words, exc))
        continue
    for j in (3, 5, 7):
        if not got[j] and not want[j]:
            got[j - 1] = want[j - 1] = 0
    if got != want:
        failed.append((words, want, got))
        if len(failed) < 15:
            print("DIFFER", words, want, got, flush=True)
    if i % 5000 == 0:
        print("Checked", i, "of", len(rows), flush=True)
print("Parser records", len(rows), "failed", len(failed), flush=True)
assert not failed, failed[:3]
