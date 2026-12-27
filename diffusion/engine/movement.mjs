// The second interaction vocabulary. Tools are learned in isolation.
// No full actor + scene images are stored by these rules.
import fs from 'node:fs'
const study=JSON.parse(fs.readFileSync(new URL('./movement.json',import.meta.url)))
const commands={
 bus:'driving a bus|driving the bus|taking the bus|on a bus|in a bus|riding the bus|driving a school bus|driving the school bus|taking a bus|riding a bus|catching the bus',
 taxi:'driving a taxi|taking a taxi|driving a cab|riding a taxi|in a taxi|on a taxi|riding in a taxi|taking a cab',
 blackboard:'teaching|teaches|teach|teaching a class|teaching math|teaching maths|solving equations|doing algebra|writing on a board|writing on the board|writing on a blackboard|writes on a blackboard|writing on the blackboard|writing on a chalkboard|standing at a blackboard|giving a lesson|explaining math|solving a math problem|teaching a lesson',
 juggling:'juggle|juggles|juggling|juggling balls|juggling three balls|juggling 3 balls|juggling colorful balls|juggling in|juggling at the circus',
 wings:'with wings|with angel wings|spreading its wings|wearing wings|with white wings|flapping wings|flying with wings|with a pair of wings|growing wings|flapping its wings|flying like an angel|flying through the sky',
 sink:'washing dishes|washes dishes|doing the dishes|doing dishes|washing up|washing the dishes|washes the dishes|scrubbing dishes|scrubbing the dishes|cleaning dishes|washing its hands|washing hands|washing their hands|washing his hands|washing her hands|washing a plate|standing at a sink',
 vacuum:'vacuuming|vacuums|vacuuming the floor|vacuuming the carpet|using a vacuum|using a vacuum cleaner|cleaning with a vacuum|hoovering',
 hurdle:'jumping a fence|jumping a hurdle|clearing a fence|clears a fence|leaping a hurdle|jumping hurdles|leaping a fence|hurdling|running hurdles|jumping fences|show jumping',
 snowball:'throwing a snowball|throws a snowball|throwing snowballs|tossing a snowball|playing in the snow|snowball fight|having a snowball fight|throwing a snow ball|throwing snow',
 'balance-beam':'on a balance beam|walking on a beam|balancing on a beam|balancing on a balance beam|standing on a beam|balancing on a ledge|doing gymnastics on a beam|walking the beam',
 branch:'hanging from a branch|hanging from a tree branch|hanging from the tree|swinging from a branch|swinging from a tree|holding onto a branch|hanging from a tree|hanging on a branch|hanging from a tree limb',
 rope:'climbing a rope|climbing the rope|climbing up a rope|rope climbing|hanging from a rope|on a rope|swinging on a vine|climbing vines|climbing a vine|abseiling|rappelling',
 splash:'splashing|splashing in a puddle|jumping in a puddle|jumping into a puddle|jumping in puddles|splashing in puddles|splashing in the water|splashing in water|splashing about|making a splash|making waves|jumping into the water|jumping out of the water|leaping out of the water|breaching|jumps out of|leaps out of|jumping out of the ocean|jumping into the pool|puddle jumping',
 pancakes:'flips a pancake|flipping a pancake|flipping pancakes|flipping a pan|making pancakes|cooking pancakes|frying pancakes|tossing a pancake|stacking pancakes|flips pancakes',
 shovel:'digging|digs|digging up|digging a hole|digs a hole|using a shovel|digging in the ground|digging in|digging with|planting a seed|digging in the dirt|digging for treasure|shoveling|shovelling|excavating',
 stick:'holding a stick|carrying a stick|carrying a stick in its mouth|carrying a stick in his mouth|carrying a stick in her mouth|carries a stick in its mouth|holds a stick in its mouth|with a stick in its mouth|playing fetch|fetching a stick|fetches a stick|playing fetch with a stick|holding a stick in its mouth|biting a stick',
 'surf-wave':'riding a wave|surfing a wave|catching a wave|catches a wave|riding waves|surfing the waves|inside a wave|riding the waves|surfing on a wave|catching waves|riding a huge wave|in a wave|riding a giant wave|surfing a big wave',
 paws:'showing its paws|with paws up|paws up|raising its paws|reaching out|reaching towards me|waving its paws|waving both paws|putting its paws up|raising both hands|with its arms up|begging for food',
 'prep-counter':'cooking|cooks|preparing food|making food|cooking dinner|preparing a meal|cooking a meal|making lunch|preparing lunch|preparing dinner|cutting vegetables|chopping vegetables|chopping onions|making a salad|cooking vegetables|slicing vegetables|making dinner|chopping carrots|chopping food|preparing breakfast',
 'campfire-spit':'roasting|roasts|roasting meat|roasting a chicken|roasting marshmallows|cooking on a campfire|cooking over a fire|cooking over a campfire|cooking outdoors|roasting over a fire|roasting food|roasting a marshmallow',
 unicycle:'unicycling|riding a unicycle|on a unicycle|riding on a unicycle|balancing on a unicycle|pedaling a unicycle',
 'swim-ring':'floating in a pool|floating in the pool|in an inner tube|in a pool float|floating on a tube|wearing a life ring|relaxing in the pool|going tubing|floating in a ring|in a swimming ring|floating in a tube|floating on the water|in a life buoy',
 'microphone-stand':'singing on stage|singing on a stage|singing a song on stage|doing stand up comedy|giving a speech|performing on stage|singing in a band|standing at a microphone|standing at a mic|performing live|on the microphone|giving a concert|singing at a concert|singing at the microphone',
 clapperboard:'directing|directs|directing a film|directing a movie|filming a movie|making a film|making a movie|shooting a movie|filmmaking|on a movie set|making movies|filming a scene',
 'thought-bubble':'daydreaming|imagining things|lost in thought|deep in thought|thinking|thinking hard|pondering|wondering|has an idea|thinking deeply|confused|with a thought bubble|dreaming at night',
 'disco-ball':'dancing under a disco ball|dances under a disco ball|under a disco ball|disco dancing|doing the disco|disco party|partying at a disco|dancing at a disco|dancing at the disco|having a dance party|dancing under the lights',
 'tennis-net':'at the tennis net|playing volleyball|playing beach volleyball|playing at the net|at the net|playing tennis at the net',
 'tandem-bicycle':'riding a tandem|riding a tandem bicycle|riding a tandem bike|on a tandem bicycle|on a tandem bike|riding together on a bicycle',
 rowboat:'rowing|rows|rowing a boat|rowing a rowboat|rowing a canoe|paddling a canoe|rowing across|rowing on|on a rowboat|in a rowboat|rowing across a lake|rowing down a river|rowing in a boat|rowing on a lake',
 laundry:'doing laundry|doing the laundry|holding a basket of laundry|holding a basket full of laundry|carrying laundry|washing clothes|washing the clothes|sorting laundry|folding laundry|carrying a laundry basket|folding clothes',
 kickflip:'doing a kickflip|kickflipping|doing a kick flip|doing an ollie|doing tricks on a skateboard|kick flipping|performing a kickflip|pulling a kickflip|doing a skateboard trick|doing a skateboard jump',
 tightrope:'on a tightrope|on a tight rope|walks a tightrope|walking a tightrope|walking on a tightrope|walking on a tight rope|walking across a tightrope|tightrope walking|walking a high wire|balancing on a wire|balancing on a tightrope',
 chessboard:'playing chess|plays chess|playing a game of chess|moving a chess piece|playing checkers|playing a board game|at a chessboard|playing chess with',
 'mixing-bowl':'mixing batter|making batter|mixing ingredients|mixing cake batter|mixing in a bowl|stirring batter|stirring a bowl|pouring milk into a bowl|whisking eggs|mixing dough|kneading dough|baking bread',
 clothesline:'hanging laundry|hanging clothes|hanging up clothes|hanging the washing|hanging the laundry|drying clothes|hanging socks|drying laundry|hanging up laundry|putting clothes out to dry|hanging a sock',
 welding:'welding|welds|welding metal|welding steel|working with a welding torch|soldering|soldering a circuit|making sparks|metalworking',
 'saw-plank':'cutting wood|sawing wood|sawing a plank|cutting a plank|sawing lumber|using a hand saw|cutting lumber|sawing a piece of wood|cutting a board|sawing a wooden board|cutting a plank in half with a saw',
 'serving-tray':'serving|serving food|serving a meal|serving dinner|carrying a tray|waiting tables|holding a tray|serving lunch|carrying a tray of food|bringing food|carrying a plate|serving drinks|serving a pizza',
 'bow-ribbon':'with a bow|wearing a bow|wearing a ribbon|wearing a hair bow|wearing a bow tie|with a ribbon|with a bow tie|sporting a bow tie|with a bow on its head',
 'high-five':'high five|high fiving|high fives|giving a high five to|high fived|giving a high five|reaching up to high five|high five with|doing a high five|high fiving a|giving someone a high five',
 'fire-breath':'breathing fire|breathes fire|breathed fire|shooting fire|exhaling flames|spewing fire|spitting fire|breathing out fire|spewing flames|breathing flames|breathing out flames|spits fire|breathes flames|shooting flames|fire breathing|blowing fire',
 spellburst:'casting a spell|casts a spell|cast a spell|casts spells|casting spells|casting magic|casting a fireball|casting lightning|casting a magic spell|casting a spell on|throwing a fireball|summoning a spell|throwing lightning|summoning magic|shooting magic|casting a lightning bolt',
 'magic-hat':'performing a magic trick|doing a magic trick|using a magic hat|pulling something out of a hat|performing magic tricks|doing a trick with a hat|doing a hat trick|holding a magic hat|practicing a magic trick|practising a magic trick|practicing magic|practising magic|practices a magic trick|practises a magic trick|practices magic|practises magic|practicing magic tricks|doing magic tricks|doing magic|doing a card trick|performing a hat trick|showing a magic trick',
 umbrella:'holding an umbrella|carrying an umbrella|in the rain with an umbrella|using an umbrella|with an umbrella|under an umbrella|sheltering under an umbrella|opening an umbrella|holding up an umbrella|staying dry|sheltering from the rain|holding a parasol',
 'selfie-stick':'taking a selfie|takes a selfie|took a selfie|taking selfies|using a selfie stick|posing for a selfie|shooting a selfie|taking a selfie with|taking a photo of itself|taking a picture of itself',
 'pouring-tea':'pouring tea|making tea|serving tea|making a pot of tea|pouring a cup of tea|having a tea party|pouring coffee into a cup|serving a cup of tea',
 'lifting-crane':'operating a crane|driving a crane|in a crane|working on a crane|operating a construction crane|driving a crane truck|using a crane',
 'open-window':'looking out|looking out the window|looking through a window|looks out of a window|looking out of the window|looking out a window|looking out of a window|leaning out a window|leaning out of a window|hanging out a window|sitting by a window|peeking out a window|peeking through a window|at a window|opening a window|waving from the window|waving out of a window',
}
export function movementRules(spec,rules,words,add){
 const active=study.filter(row=>spec.subjects.includes(row.name))
 for(const row of active){
    const {name,role,scene,a,b,firstInFront}=row
    const phrases=commands[name.slice(7)].split('|')
    const existing=rules.find(r=>r.name===role)
    const rule={name:role,a,b,firstInFront,phrases,implicit:name,setting:scene,angles:[0,0]}
    if(name==='action-wings')rule.a=[500,557,747,1]
    if(existing)Object.assign(existing,{...rule,phrases:[...existing.phrases,...phrases]})
    else rules.push(rule)
 }
 const connectors=[
    ['sharing','sharing|shares|sharing a|sharing some|sharing the|splitting|splits|dividing|splitting a|splitting the|sharing food with|sharing with','pizza'],
    ['passing','passing|passes|passing a|passes a|handing|hands|handing a|giving over|handing over|passing the|handing the','soccer-ball'],
    ['recipient','to|to a|to an|to the|to her|to his|to its|to their|over to|over to a|for his|for her',null],
    ['passenger','with a passenger|with passenger|and a passenger|with its passenger|accompanied by|with its friend|with a friend',null],
    ['on canvas','depicted on canvas',null],['photo subject','as the subject',null],
    ['ingredient','as an ingredient',null],['thought','in a thought bubble',null]
 ]
 for(const [name,text,item] of connectors)add(name,[295,475,767,-1],[706,508,706],'park',text,item)
 return active
}

export function movementAliases(active,rules,words){
 const id=name=>'r'+rules.findIndex(r=>r.name===name)
 const set=(name,terms)=>{for(const term of terms.split('|'))words[term]=[id(name),0]}
 for(const row of active)set(row.role,commands[row.name.slice(7)])
 for(const role of ['sharing','passing','recipient','passenger'])set(role,rules.find(r=>r.name===role).phrases.join('|'))
 set('beside','and|and a|and an|and the|together with')
 set('repairing','to fix|to repair|to build|to clean')
 set('solo','in the back seat|in the passenger seat|riding shotgun|on the back seat|in its mouth|in his mouth|in her mouth|with its trunk')
 set('splashing','jumping in the water|jumping in water|jumping into the water|jumping into water|jumping into a lake|jumping into a pool')
 set('jumping','jumping through|leaping through|jumping thru|jumping into the air')
 set('playing tennis','playing tennis against|playing tennis with|plays tennis against|plays tennis with|playing a tennis match against')
 set('peek','out of|peeking out of|popping out of')
 set('playing music','on bass|on guitar|on the guitar|on lead guitar|on the bass')
 set('playing drums','on drums|on the drums')
 set('playing piano','on piano|on keyboards|on the keyboard')
 set('gaming','plays video games|plays a video game|gaming with')
 set('gardening','planting seeds|working in a garden')
 set('writing','writing with a|writing with an')
 set('passing','tosses over to|passes to')
 set('throwing','throws a ball|throws the ball')
 set('giving','serves|serves a|delivers a')
 set('facing','facing each other|face to face with')
 if(active.length)set('piloting','flying|flies|flew')
}
export function movementOverrides(active,add){
 if(active.length)add('peek','top-hat|wizard-hat','peek',null,'action-magic-hat')
 const base={
    bus:'driving|riding|inside|on|piloting',taxi:'driving|riding|inside|on|piloting',
    blackboard:'writing|working',juggling:'balancing',wings:'wearing',
    sink:'cleaning',vacuum:'cleaning|holding',hurdle:'jumping over|jumping',snowball:'throwing',
    'balance-beam':'on|balancing|walking',branch:'hanging|swinging',rope:'climbing|hanging',splash:'jumping|inside|swimming',
    pancakes:'throwing',shovel:'gardening|holding',stick:'holding|catching', 'surf-wave':'surfing',
    'campfire-spit':'cooking',unicycle:'riding|cycling|on|sitting','swim-ring':'inside|swimming|holding',
    'microphone-stand':'singing',clapperboard:'holding|photographing','thought-bubble':'holding',
    'disco-ball':'under|dancing','tandem-bicycle':'cycling|riding|on',rowboat:'sailing|inside|riding',
    'tennis-net':'on',laundry:'cleaning|holding',kickflip:'skating',tightrope:'walking|balancing|on',
    chessboard:'holding|gaming',clothesline:'hanging',welding:'repairing','serving-tray':'holding|giving',
    'bow-ribbon':'wearing|holding|inside','high-five':'saluting','fire-breath':'breathing fire',
    spellburst:'casting a spell','magic-hat':'performing tricks',umbrella:'holding|under|sheltering',
    'selfie-stick':'holding','pouring-tea':'pouring','lifting-crane':'driving|working','open-window':'peek|inside'
 }
 const useTargets=new Set(['bus','taxi','snowball','branch','rope','shovel','pancakes','clapperboard','disco-ball','rowboat','chessboard','bow-ribbon','fire-breath','umbrella','open-window'])
 for(const {name,role,targets,scene} of active){
    const key=name.slice(7)
    if(!base[key])continue
    const nouns=useTargets.has(key)?[name,...targets]:[name]
    add(base[key],nouns.join('|'),role,scene,name)
 }
}
