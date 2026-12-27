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
sys.path.insert(1, str(HERE.parent / os.getenv("LAB_ENGINE", "engine")))
from parse import Parser

model = next((v for v in sys.argv[1:] if not v.startswith("-")), "max")
folder = (
    HERE / os.environ["LAB_MODEL_OUT"]
    if "LAB_MODEL_OUT" in os.environ
    else HERE.parent / model / "out"
)
parser = Parser(folder)
quad = bool(parser.header.get("quad"))
source = r"""
import fs from 'node:fs'
import {pathToFileURL} from 'node:url'
const {lexicon,packFallback}=await import(pathToFileURL(process.argv[1]))
const v=JSON.parse(fs.readFileSync(process.argv[2]))
const quad=process.argv.includes('--quad')
const d=lexicon(packFallback(v),true,true,true,quad)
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
const rolePhrase=(name)=>d.index.get('r'+v.relations.findIndex(r=>r.name===name))?.phrase
if(quad){
 for(const q of [
   'a blue toad wearing a gold crown holding a sword driving a red car',
   'a cat wearing a crown beside a dog wearing a hat',
   'a fox and a dog and an owl and a cat',
   'two pink rabbits and two blue cats',
   'three toads driving a car',
   'a red fox holding a blue cat chasing a green owl behind a pink rabbit in the forest at night',
   'a cow jumping over the moon',
   'a cow jumping over a yellow moon',
   'a dog behind two mountains',
   'a fox jumping over two bridges',
   'a cow jumping over three castles',
   'a pig flying two cats',
   'a pig flying',
   'a robot coding',
   'a dog jumping in a park',
   'a fox looking up at the moon in a forest',
   'a cat running and a dog running',
   'two cats chasing two dogs'
 ])text.add(q)
 for(const row of v.quads||[]){
   const verbs=[row.first,row.second,row.third].map(rolePhrase)
   if(verbs.some(v=>!v))continue
   text.add('a red dog '+verbs[0]+' a blue cat '+verbs[1]+' a pink owl '+verbs[2]+' a green toad')
 }
}
for(const name of v.paired||[]){
 const verb=rolePhrase(name)
 if(!verb)continue
 for(const color of ['','blue ','blue green ']){
   text.add('two '+verb+' '+color+'penguins')
   text.add('two '+color+'penguins '+verb)
   text.add('two '+color+'penguins '+verb+' in a park')
   text.add('three '+verb+' '+color+'penguins')
   text.add('a fox and two '+verb+' '+color+'cats in the park')
 }
}
for(const row of v.insertions||[]){
 const verb=rolePhrase(row.role)
 if(!verb)continue
 const named=['duck','red-apple','penguin','car',row.prop,...row.omit,...(row.only||[]).filter((_,i)=>i%29===0)]
 for(const name of new Set(named)){
   const noun=d.index.get('o'+v.objects.indexOf(name))?.phrase
   if(!noun)continue
   for(const color of ['','green ','green pink ']){
     text.add('a fox '+verb+' a '+color+noun+' at night')
     text.add('a fox '+verb+' a '+color+noun+' and a robot')
   }
 }
}
for(const row of v.insertions||[])for(const nested of row.nested||[]){
 const a=rolePhrase(row.role),b=rolePhrase(nested)
 if(!a||!b)continue
 text.add('a fox '+a+' a cow '+b+' a dog')
 text.add('a fox '+a+' a red cow '+b+' a blue robot at night')
 text.add('a fox '+a+' a red cow '+b+' two dogs')
}
for(const q of ['a fox painting a cow jumping over the moon','a fox photographing a rabbit with a hat','a fox photographing a red rabbit in a blue hat','a fox painting a girl feeding a duck','a duck painting a red car on a bridge'])text.add(q)
text.add('a bird dreaming of a blue toad driving a red car')
for(const name of v.mutual||[]){
 const action=rolePhrase(name)
 if(!action)continue
 for(const color of ['','red ','red blue '])for(const suffix of ['',' sunset',' in a forest',' forest',' wide shot',' a robot']){
   text.add('a dog and a '+color+'fox '+action+suffix)
   text.add('a dog beside a '+color+'fox '+action+suffix)
 }
}
for(const outer of v.innerLeading||[]){
 const a=rolePhrase(outer)
 if(!a)continue
 for(const inner of v.leading||[]){
   const b=rolePhrase(inner)
   if(!b)continue
   for (const color of ['','blue ','blue red ']){
     text.add('a fox '+a+' a '+b+' '+color+'dog')
     text.add('a fox '+a+' a '+b+' '+color+'dog over a cat')
   }
 }
}
for(const q of ['a fox painting a jumping cow over the moon','a bird dreaming of a driving blue toad in a red car','a fox and a dog dancing in a forest','a fox and a green dog hugging','a blue owl and a red bird kissing','a fox photographing a dancing blue rabbit'])text.add(q)
if(v.withPartner){
 for(const name of v.withPartner.roles){
   const verb=rolePhrase(name)
   if(!verb)continue
   for(const noun of ['dog','blue fox','woman','robot','book','pencil']){
     text.add('a cat '+verb+' with a '+noun)
     text.add('a cat '+verb+' with a '+noun+' playing drums')
   }
 }
}
if(v.insertAfter)for(const row of v.insertAfter){
 const before=rolePhrase(row.role)
 if(!before)continue
 for(const obj of [...row.objects.slice(0,3),'car','robot']){
   const accessory=d.index.get('o'+v.objects.indexOf(obj))?.phrase
   if(!accessory)continue
   for(const {role} of v.insertions||[]){
     const action=rolePhrase(role)
     if(!action)continue
     text.add('a girl '+before+' a '+accessory+' '+action+' a duck')
     text.add('a girl '+before+' a red '+accessory+' '+action+' a blue dog')
     text.add('a girl '+before+' a red '+accessory+' '+action+' a blue dog and a fox')
     if(v.insertBefore){
       text.add('a fox '+action+' a rabbit '+before+' a '+accessory)
       text.add('a fox '+action+' a red rabbit '+before+' a blue '+accessory+' in the park')
     }
   }
 }
}
for(const q of ['two dogs jumping in the park','two pink pigs flying in the sky','three blue pigs flying in the sky','a fox playing guitar with a dog playing drums','a girl in a hat feeding a rabbit','a girl in a blue hat feeding a yellow rabbit'])text.add(q)
for(const q of ['two kissing penguins','two kissing blue penguins','a child feeding a duck','a fox painting a red apple','a fox painting a green apple in a forest','a child feeding a blue duck in the park'])text.add(q)
for(const name of v.leading||[]){
 const verb=rolePhrase(name)
 if(!verb)continue
 for(const color of ['','green ','green pink ','green pink blue ']){
   text.add('a '+verb+' '+color+'dog in a forest')
   text.add('a blue cat with a '+verb+' '+color+'bird')
   if(v.cameras?.some(c=>c.tiles?.length===2))for(const count of ['two','three']){
     text.add(count+' '+verb+' '+color+'dogs')
     for(const tail of ['',' sunset',' forest',' wide shot',' 3456',' a duck',' in the forest']){
       text.add(count+' '+color+'dogs '+verb+tail)
     }
   }
 }
}
for(const {first,second} of v.joins||[]){
 const a=rolePhrase(first),b=rolePhrase(second)
 if(!a||!b)continue
 text.add('a '+a+' blue cow '+b+' the moon')
 text.add('a red dog '+a+' '+b+' a blue toad')
}
for(const q of ['a jumping blue rabbit','a jumping cow over the moon','a painting of a blue toad','a drawing of a running red dog'])text.add(q)
for(const {after,object} of v.accessoryLinks||[]){
 const verb=rolePhrase(after)
 const noun=d.index.get('o'+v.objects.indexOf(object))?.phrase
 if(!verb||!noun)continue
 for(const joint of [' and ',' beside ',' with ']){
    text.add('a fox '+verb+' a crown'+joint+noun+' driving a car')
    text.add('a fox wearing a crown '+verb+' a blue hat'+joint+noun)
 }
}
text.add('a fox wearing a crown and sunglasses driving a red car')
for(const {role} of v.intransitive||[]){
 const verb=rolePhrase(role)
 if(!verb)continue
 for(const rest of ['',' at night',' in a forest',' with a green fox',' a red car',' and a fox',' on the left'])text.add('a blue cat '+verb+rest)
}
for(const {scene,verbs} of v.targets||[]){
 const where=d.index.get('s'+v.scenes.indexOf(scene))?.phrase
 if(!where)continue
 for(const v of verbs){
    const verb=rolePhrase(v)
    if(!verb)continue
    for(const color of ['the ','a blue '])text.add('a cow '+verb+' '+color+where)
 }
}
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
if(!process.argv.includes('--actions'))for(const a of first)for(const b of first)text.add('a blue fox '+a+' a red robot '+b+' a green owl')
if(process.argv.includes('--all')){
 for(const word of Object.keys(v.words))text.add(word)
 for(const word of Object.keys(v.fallback||{}))text.add(word)
}
// Include unknown words around a recognized multi-token noun, repeated
// nouns and contextual action markers. A fallback must never cross a
// recognized word or be consumed out of reading order.
let sampled=0
if(!process.argv.includes('--actions'))for(const word of Object.keys(v.fallback||{})){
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
 const mode=s.o4?(layout?.index??v.defaultQuad):s.o3?(layout?.index??v.defaultTriple):s.o2?v.relations.findIndex(r=>r.name===role):0
 const expected=[Math.floor(key/100),key%100,id(s.c),id(s.o),id(s.c2),id(s.o2),id(s.c3),id(s.o3),...(quad?[id(s.c4),id(s.o4)]:[]),bank,scene,mode]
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
        *(["--quad"] if quad else []),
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
    for j in (3, 5, 7, 9) if quad else (3, 5, 7):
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
