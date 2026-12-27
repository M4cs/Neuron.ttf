// Multi-word readings take precedence over accidental noun matches.
// Give these phrases meaning for any choice of subject, tense and color.
import {forms} from './verbs.mjs'
export function idioms(spec,rules,words,noun,add){
 const set=(name,terms)=>{
    const i=rules.findIndex(r=>r.name===name)
    if(i<0)throw Error('Unknown phrase role '+name)
    for(const t of terms.split('|'))if(t)words[t]=['r'+i,0]
 }
 const scene=(name,terms)=>{
    const i=spec.scenes.indexOf(name)
    if(i>0)for(const t of terms.split('|'))if(t)words[t]=['s'+(i-1),0]
 }
 const verbs=(name,stems,preps)=>{
    for(const s of stems.split(' '))for(const p of preps.split('|')){
       set(name,forms(s).map(f=>(f+' '+p).trim()).join('|'))
    }
 }
 verbs('under','pass travel go drive glide sail drift cruise','under|beneath|underneath')
 verbs('flying over','pass glide fly soar float hover','above|over')
 verbs('dancing','waltz twirl tango dance sway','with|together with')
 verbs('stargazing','peer gaze look stare','through a telescope|through the telescope|into a telescope')
 verbs('kissing','kiss','one another|each other')
 verbs('hugging','hug cuddle embrace','one another|each other')
 set('solo','on his nose|on her nose|on its nose|on their noses|on the tip of its nose|on one foot|in mid air|mid air|on its head|in his hand|in her hand|in its paw|in its paws')
 set('solo','smiling|smile|smiles|smiled|grinning|grins|grinned|grin|with a smile|with a big smile|with a grin|with a wide grin')
 set('solo','pencil sketch of|a pencil sketch of|pencil drawing of|ink drawing of|charcoal sketch of|hand drawn sketch of|pen and ink drawing of|black and white sketch of|black and white pencil sketch of|black and white drawing of|black and white photo of|retro postcard of|postcard of|a view of|my drawing of|a scene of')
 // Leave a named passenger available as an actor with their own outfit.
 for(const term of ['with a passenger','with passenger','and a passenger','with its passenger'])delete words[term]
 set('beside','next to each other|together with|side by side with')
 set('facing','racing a|racing an|racing the')
 set('chasing','racing against|races against|going after|chasing after|trying to catch')
 set('jumping over','jumping clean over|hopping right over|leaping right over|leaping high over|jumping right over|flying through the air over')
 set('flying free','escaping from|shooting through space|floating through space|flying high overhead')
 set('preparing food','preparing dinner|making lunch|fixing dinner|preparing a meal|cooking up')
 set('holding','dangling from its paws|holding out|walking around with')
 set('hanging','hanging|hangs|hang|hanging up|hangs up|hung up|hanging a|hanging some|pinning up')
 set('on','onto|down onto|up onto')
 set('tying a bow','tying|ties|tying a|tying the|fastens a')
 set('preparing food','making food|preparing lunch|cooking dinner|preparing a snack')
 set('giving','showing|showing off|offering up|offering|giving out|passing along|bringing over|handing out')
 set('pulling','leading by the hand|walking with|taking for a walk|tugging on|tugging at')
 set('sleeping','curled up|curled up asleep|curled up sleeping|sleeping peacefully|sleeping soundly')
 set('repairing','fixes up|repairing the engine of|mending|tinkering with|tinkers with|assembled|assembles|restoring|puts together')
 noun('person-beard','bearded man|man with a beard|man with a white beard|old man with a white beard|man with a long beard|bearded fellow')
 noun('person','friend|friends|buddy|buddies|rival|rivals|mailman|postman|letter carrier|mail carrier|postal worker|delivery person|ballplayer')
 noun('old-man','elderly gentleman|grandfather|grandpa|old man')
 noun('sunflower','daisy|daisies|sunflowers',2)
 noun('tulip','tulip|tulips')
 noun('wastebasket','trash bin|trash can|garbage can|dustbin|waste bin|waste paper basket|rubbish bin|bin')
 noun('game-die','cube|cubes|toy block|building block',2)
 noun('red-circle','sphere|orb|spheres|circle',2)
 noun('bicycle','bike|bikes|bike cycle|pushbike|bmx')
 noun('unicorn','little unicorn|unicorns')
 noun('light-bulb','glowing light bulb|lightbulb')
 noun('action-lifting-crane','freight crane|a construction crane|a crane|the crane')
 noun('action-lifting-crane','lifting crane|construction site crane|industrial crane|tower crane')
 noun('action-bow-ribbon','decorative bow|a bow ribbon|hair ribbon|tied bow')
 noun('action-kayak','river kayak')
 noun('action-umbrella','rain umbrella|rain parasol')
 noun('action-drum-kit','drum set|kit of drums')
 noun('action-storybook','picture book')
 noun('action-blank-laptop','notebook computer')
 add('tying a bow','bow-and-arrow|ribbon|action-bow-ribbon|bow-tie','tying a bow','garden','action-bow-ribbon')
 add('on','action-clothesline','hanging laundry','garden')
 add('inside|on|kayaking','kayak','kayaking','lake','action-kayak')
 add('riding|kayaking','action-kayak','kayaking','lake','action-kayak')
 scene('library','bookshop|a bookshop|book store|bookstore|in a bookstore|book shop|reading room')
 scene('bazaar','at the market|at a market|in a marketplace')
 scene('lab','in a hospital|at a hospital|at the hospital|at a clinic|in a clinic|in the hospital')
 scene('carnival','circus|circus ring|at a circus|at the circus|in the circus|in a circus')
 scene('lake','rapid river|rapids|river rapids|mountain stream|on a river')
 scene('spaceport','at a space station|in a space station|space station')
 scene('neondistrict','cyberpunk city|neon city|a neon alley|streets of a cyberpunk city')
 scene('poolside','above the pool|at the pool|at a pool|over a pool|by the pool')
 scene('workshop','in a garage|at the garage|in the garage')
 scene('moonwood','in a forest at night|in the moonlit forest')
 add('sharing','umbrella|open-umbrella|umbrella-with-rain-drops|action-umbrella','sheltering','rainytown','action-umbrella')
}
