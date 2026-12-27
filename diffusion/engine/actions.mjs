// The slots below are normalized coordinates in the learned activation grid.
// Each action can take a visible target or infer a typical prop when none
// was typed. A default tool never replaces an explicit noun.
import {movementRules} from './movement.mjs'
import {everyday} from './verbs.mjs'
import {studio} from './studio.mjs'
import {reverse} from '../type.mjs'
export function actionRules(spec,rules,words) {
 const S=new Set(spec.subjects)
 const role=(name,a,b,setting,terms,item,front=false,angle=0,other=0)=>{
    const id=rules.length
    const poses=[a,b].map(p=>p&&[...p.slice(0,3),p[3]??1])
    const defaults=item?.split('|')||[]
    const implicit=defaults.find(x=>S.has(x))
    if(item&&!implicit)throw Error('Unknown prop for '+name+': '+item)
    rules.push({name,a:poses[0],b:poses[1],setting,firstInFront:front,phrases:terms.split('|'),angles:[angle,other],implicit})
    return id
 }
 const props=(name,terms,scene,item,left,right,a=0,b=0)=>role(name,left,right,scene,terms,item,false,a,b)
 const actor=[462,447,829],held=[622,675,422]
 const device=[489,373,715],desk=[493,719,715]
 role('jumping over',[458,321,645],[567,739,502],'meadow',
    'jumping over|jumps over|jump over|jumped over|jumping across|jumps across|jumping above|jumping past|vaulting over|vaults over|leaping over|leaps over|leapt over|leap over|leaping across|hopping over|hops over|hopped over|hop over|springing over|bounding over|clearing|soaring over|bouncing over|skipping over|hurdling',null,true,10)
 role('jumping',[489,351,657],[530,814,341],'meadow',
    'jump|jumps|jumping|jumped|jumping up|jumping up and down|jumping in the air|jumping for joy|leaps|leaping|leap|hops|hopping|hop|bouncing up|springing|bounding|skips|skipping|doing a trick','dashing-away',true,14)
 role('running',[413,517,790],[775,608,378,-1],'meadow',
    'run|runs|running|ran|sprint|sprinting|sprints|jogging|jogs|jog|dashing|dashes|running fast|running away|racing along|running through|running in|running across|runs through|running down|galloping|gallops|gallop|galloping through|galloping across|speeding|zooming|charging|charging through|bolting|scurrying|on the run|trotting|trots','dashing-away',true,-3)
 role('walking',[361,567,752],[763,753,272],'park',
    'walk|walks|walking|walking in|walking across|walking through|walking down|strolling|strolls|strolling through|wandering|wandering through|marching|taking a walk|exploring|traveling|travelling|taking a stroll','footprints|paw-prints',true,-5,18)
 role('flying free',[480,376,727],[601,783,576],'sky',
    'soars|soaring|gliding|glides|hovering|hovers|flying through|flying in|flying high|taking off|flying away|spreading its wings|in flight|airborne|drifting through|floating|floats|floating through|floating above the clouds','cloud',true,11)
 role('falling',[476,535,788],[684,184,352],'sky',
    'fall|falls|falling|falling from|tumbling|dropping from|free falling|falling through|plummeting|diving from|skydiving|descending|crashing down','cloud',true,-46)
 role('swimming',[506,403,695],[535,757,792],'ocean',
    'swim|swims|swimming|swimming in|swimming through|swimming across|swimming with|splashing|splashing around|splashing in|playing in water|playing in the water|bathing in the sea|wading|floating on water|paddling in','water-wave',false,-6)
 role('diving',[447,315,651],[517,774,710],'ocean',
    'dive|dives|diving|diving into|diving in|diving under|plunging|plunging into|jumping into the water|cannonballing|snorkeling|snorkelling|scuba diving|dipping into','water-wave',false,-40)
 role('sleeping',[475,610,796],[720,206,321],'bedroom',
    'sleep|sleeps|sleeping|slept|asleep|fast asleep|napping|takes a nap|taking a nap|taking a snooze|snoozing|resting|relaxing|snoring|snoring loudly|dozing|dozing off|falling asleep|curled up|passed out|dreaming','zzz',true,-16)
 role('dreaming of',[335,627,676],[747,292,470],'bedroom',
    'dreaming of|dreaming about|dreams of|dreams about|thinking of|thinking about|imagining|remembering|imagines|wishing for|longing for|daydreaming of|daydreaming about','thought-balloon',false,-12)
 role('dancing',[430,530,859],[752,220,376],'concert',
    'dance|dances|dancing|danced|dancing with|dancing in|dancing to|doing a dance|having a dance|boogieing|grooving|grooves|doing ballet|ballet dancing|breakdancing|doing a backflip|busting a move|twirling|spinning|twerking|doing the tango|waltzing|partying|raving','musical-notes',true,18)
 role('singing',[449,475,852],[630,672,465],'stage',
    'sing|sings|singing|singing into|singing with|singing a song|performing|rapping|rapping into|karaoke|doing karaoke|performing karaoke|beatboxing|speaking into|announcing|giving a speech|giving a concert|on the mic','handheld-microphone|microphone')
 role('looking up',[331,611,663,-1],[747,295,487],'forest',
    'howling at|howls at|howl at|barking at|looking up at|gazing at|gazing up at|staring up at|pointing at|watching the sky|worshipping|wishing upon|reaching up for|roaring at|singing to|observing|looking towards|looking toward','full-moon',true,-12)
 role('howling',[364,611,692,-1],[744,288,483],'forest',
    'howling|howls|howl|barking|roaring|calling out|baying|calling to the moon|howling at night','full-moon',true,-15)
 role('climbing',[322,465,609,-1],[665,504,1022],'mountains',
    'climbing|climbing up|climbing on|climbs|climb|scaling|scales|hiking up|hiking|mountaineering|rock climbing|ascending|scrambling up|climbing a tall','mountain|snow-capped-mountain',true,-15)
 role('swinging',[503,464,636],[475,516,1040],'park',
    'swinging|swinging on|swinging from|swings on|swinging back and forth|on a swing|swinging in','action-swing|climbing-vine',true,11)
 role('sliding',[461,421,704],[536,749,884],'snow',
    'sliding|sliding on|sliding down|skiing|skis down|skiing down|going skiing|skating downhill|gliding down','skis',true,-14)
 role('hanging',[492,669,610],[502,222,578],'jungle',
    'hanging from|dangling from|suspended from|hanging on to|clinging to|swinging under',null,true,-9)
 role('standing guard',[513,480,918],[222,613,562],'castle',
    'guarding|watching over|protecting|defending|standing guard|on guard|standing next to|standing by|standing with|standing before','sword',true)
 role('kicking',[677,504,806],[229,656,388],'stadium',
    'kick|kicks|kicking|kicked|booting|punting|kicking around|kicking a|juggling a ball|playing soccer|playing football|scoring a goal|taking a penalty','soccer-ball',false,12)
 role('throwing',[682,551,773],[228,244,338],'park',
    'throw|throwing|throws|threw|throwing a|throwing away|flinging|tossing|tosses|tossing a|pitching|pitching a|hurling|launching|shooting|chucking|playing catch with|passing','baseball',false,-10)
 role('catching',[408,628,744,-1],[726,243,365],'park',
    'catch|catches|catching|caught|about to catch|reaching up to catch|grabbing|fetching|snatching|trying to catch|playing fetch with','flying-disc|baseball',false,-12)
 role('bouncing',[642,484,813],[268,749,378],'stadium',
    'dribbling|dribbles|bouncing|bounces|bouncing a|dunking|dunks|playing basketball|shooting hoops|shooting baskets','basketball',false,-8)
 role('balancing',[504,651,685],[496,219,374],'stage',
    'balancing|balancing a|balancing on its head|balancing on his head|balancing on her head|holding above its head|carrying on top|juggling|juggles|spinning a|catching on its head','soccer-ball')
 role('lifting',[506,684,631],[501,258,583],'stadium',
    'lifting|lifts|raising|raises|lifting up|holding up|holding above|carrying above|holding overhead|lifting overhead|bench pressing|weightlifting|lifting weights','dumbbell|sports-medal')
 role('pulling',[287,469,787],[730,637,591],'road',
    'pull|pulls|pulling|pulling a|dragging|towing|hauling|dragging along|leading|walking a|walking the|leading a','sled',true,12)
 role('hugging',[390,459,873,-1],[670,574,618],'room',
    'hug|hugs|hugging|hugging a|hugging the|cuddling|cuddles|embracing|snuggling with|cuddled up with|holding onto|squeezing|comforting|playing with','teddy-bear|red-heart',false,8,-10)
 role('kissing',[324,470,721,-1],[679,467,718],'garden',
    'kiss|kisses|kissing|kissing a|smooching|nuzzling|booping|saying hello to|greeting','kiss-mark',false,-8,8)
 role('fighting',[304,466,782,-1],[706,550,708],'dungeon',
    'fight|fighting|fights|fighting a|battling|battles|battling against|dueling|duelling|boxing|punching|punches|sparring with|fencing with|attacking|charging at|colliding with|wrestling|wrestling with','boxing-glove',true,-11,11)
 role('giving',[323,492,851,-1],[722,608,505],'garden',
    'giving|gives|presenting|offering|offers|handing over|handing out|showing|showing off|displaying|bringing|delivering|gifting|exchanging|receiving|accepting','wrapped-gift')
 role('leading',[310,487,714],[729,607,628],'meadow',
    'being chased by|running from|running away from|fleeing from|escaping from|escaping|walking away from|in front of a chasing',null,true,-9)
 role('smelling',[659,441,812],[304,630,490],'garden',
    'smelling|smells|sniffing|sniffs|smelling a|sniffing a|stopping to smell|picking|picking a|nibbling on','rose',false,10)
 props('reading','reading|reading a|reading the|reads|read|studying|studying a|learning from|looking at a book|looking through|flipping through|buried in|flipping the pages of|holding open','library','action-open-book|open-book',device,[495,696,648])
 props('drinking','drinks|drink|drinking|drinking from|sipping|sips|sipping from|having a drink|slurping|sucking on|gulping|toasting with|drinking out of','cafe','action-drink|cup-with-straw',actor,[618,666,413])
 props('cooking','cooking|cooks|cook|cooking with|cooking up|preparing|making dinner|making breakfast|making lunch|baking|bakes|baking a|frying|frying an|stirring|grilling|barbecuing|roasting|whipping up|tossing a pancake','kitchen','action-frying-pan|shallow-pan-of-food',device,[488,742,619])
 props('painting','painting|paints|paint|painting a picture|painting a portrait|painting on|drawing|draws|drawing a picture|sketching|sketches|illustrating|coloring|colouring|creating art|making art','workshop','action-easel|artist-palette',[308,526,786,-1],[734,573,674],-5)
 props('writing','writing|writes|writing a|writing with|scribbling|drawing with|signing|sketching with|taking notes|doing homework','officedesk','pencil',actor,held,0,-5)
 props('fishing','fishing|goes fishing|going fishing|fishing with|casting a line|casting a fishing line|angling|fly fishing|reeling in|fishing for','lake','action-fishing-rod|fishing-pole',[315,530,718,-1],[670,516,850])
 props('photographing','taking a picture|taking pictures|taking photos|taking a photo|taking a photograph|photographing|photographing with|filming|recording|taking a selfie|shooting a photo|using the camera|pointing a camera|taking selfies|snapping a photo','city','action-camera|camera',actor,[510,616,551])
 props('repairing','repairing|repairs|fixing|fixes|tinkering with|building|builds|constructing|sawing|hammering|building a|assembling|making|working with|welding','workshop','action-workbench|hammer-and-wrench|hammer',device,desk)
 props('computing','coding|typing|programming|working|hacking|writing code|using a laptop|using the computer|working from home|debugging|browsing the internet|playing on a computer|at a computer|at a laptop','officedesk','action-laptop|laptop',device,desk)
 props('gaming','gaming|playing games|playing a game|playing video games|playing videogames|playing a video game|using a controller|playing on a console|streaming','arcadehall','game-controller|video-game',actor,[520,711,565])
 props('calling','phoning|calling|talking on|making a call|making a phone call|talking on the phone|on the phone|texting|looking at a phone|using a phone|scrolling','room','mobile-phone',[452,513,877],[737,468,436],0,-6)
 props('listening','listening|listening to|listening to music|wearing headphones|listening with|hearing','room','headphone', [489,528,820],[501,442,952])
 props('celebrating','celebrating|celebrates|cheering|laughing|laughs|giggling|celebrating with|winning|enjoying a party|at a party|happy birthday|celebrating a birthday','carnival','party-popper|confetti-ball',[469,540,867],[745,251,380],7)
 props('casting a spell','casting|casting a spell|casting spells|doing magic|performing magic|making magic|casting magic|summoning|summons|conjuring|conjures|enchanting|waving a wand','potionlab','magic-wand',[348,538,804,-1],[715,443,690],-3)
 props('breathing fire','breathing fire|breathes fire|spitting fire|shooting fire|breathing out fire|exhaling flames|blowing fire','dragonslair','fire',[677,475,815],[232,520,538],0,-90)
 props('crying','crying|weeping|sobbing|sweating|shedding tears|crying tears|laughing so hard','rainytown','sweat-droplets',[497,490,880],[686,593,325])
 props('in love','in love|falling in love|loving|blowing kisses|feeling love|flirting|blushing|blowing a kiss|loves|adoring|holding a heart','garden','two-hearts|red-heart',[423,579,788],[694,223,423],5)
 props('searching','searching|searching for|investigating|examining|looking through a magnifying glass|inspecting|looking for|discovering|finding|detecting|hunting for','lab','magnifying-glass-tilted-left',[364,495,783,-1],[719,489,626],-6)
 props('cleaning','cleaning|cleaning up|washing|sweeping|sweeps|mopping|sweeping the floor|brushing|scrubbing','room','broom',[362,513,825,-1],[659,533,738])
 props('showering','showering|taking a shower|having a shower|bathing|washing up|standing in the rain|getting wet','bathroom','shower|cloud-with-rain',[444,630,737],[578,257,503])
 props('gardening','gardening|planting|watering|growing|watering a|watering the|tending to|tending|harvesting|tending a garden|picking flowers','garden','seedling|sunflower',[330,539,782,-1],[740,600,581],-7)
 props('saluting','waving|waves|waving at|waving to|waving a|saluting|salutes|saying hello|saying hi|saying goodbye','park','waving-hand',[412,531,830],[767,334,393])
 props('winning','holding a trophy|winning a race|winning a trophy|victorious|winning a medal|celebrating victory|finishing first','stadium','trophy',[420,550,807],[703,381,540])
 props('sheltering','sheltering under|underneath a big|hiding under|holding an umbrella|staying dry|in the pouring rain','rainytown','umbrella-with-rain-drops|umbrella',[486,667,654],[503,357,811])
 props('playing tennis','playing tennis|serving a ball|hitting a tennis ball|playing badminton','stadium','action-tennis-racket|tennis',[413,497,821],[689,567,538])
 props('playing baseball','playing baseball|swinging a bat|batting|hitting a home run|playing cricket','stadium','action-baseball-bat|baseball-bat',[399,486,817],[687,514,626])
 props('playing piano','playing piano|playing the piano|playing a piano|playing the keyboard|playing keyboards|playing keyboard','concert','action-keyboard|musical-keyboard',device,[507,727,821])
 props('playing drums','playing drums|playing the drums|drumming|drumming on','stage','action-drum-kit|drum',[489,394,739],[511,704,757])
 props('meditating','meditating|meditates|praying|contemplating|levitating|doing yoga|practicing yoga|in meditation','shrine','sparkles',[499,516,828],[758,266,349])
 if(S.has('action-kayak'))role('kayaking',[534,331,565],[500,640,1387],'lake','kayaking|kayaks down|kayaking in|kayaking through|paddling a kayak|paddles a kayak|paddling down the river','action-kayak')
 role('spinning a plate',[380,475,775],[731,273,449],'stage','spinning a plate|spinning a dish|balancing a plate|balancing plates','fork-and-knife-with-plate')
 role('tying a bow',[290,491,695,-1],[658,608,471],'garden','tying|tying a bow|tying a ribbon|fastening|ties a bow|ties a ribbon|fastens','action-bow-ribbon|ribbon')
 role('on the move',[634,405,663],[371,691,636],'road','rolling off|rolling down|rolling over|rolling away from|falling off|falling out of|falls off|falls out of','dashing-away',true,-16)
 role('lowering',[641,460,942],[360,682,542],'city','lowering|lifting down|lowering down|hoisting|hoists|lowers|winching|lifting up','package')
 everyday(role)
 const tools=studio(spec,rules)
 const motion=movementRules(spec,rules,words,role)
 const adjust=(name,scene,thing)=>{
    const action=rules.find(k=>k.name===name)
    if(spec.scenes.includes(scene))action.setting=scene
    if(S.has(thing))action.implicit=thing
 }
 adjust('playing music','concert','action-guitar');adjust('lying on','bedroom','bed')
 adjust('howling','moonwood');adjust('looking up','moonwood');adjust('dancing','dancefloor')
 adjust('meditating','zenpond');adjust('cooking','kitchen','action-frying-pan')
 adjust('casting a spell','potionlab','action-magic-wand');adjust('cleaning','room','action-sweeping-broom')
 adjust('gardening','garden','action-watering-can');adjust('drinking','cafe','action-drink')
 const aliases=(label,phrases)=>{
    const i=spec.subjects.indexOf(label)
    if(i>0)for(const term of phrases.split('|'))words[term]=['o'+(i-1),0]
 }
 aliases('full-moon','full moon|a full moon|the full moon|moon orb')
 aliases('crescent-moon','crescent moon|the crescent moon|a crescent moon|crescent')
 aliases('open-book','book|books|an open book|open book|novel|comic book|storybook')
 aliases('soccer-ball','ball|soccer ball|football|foot ball')
 aliases('takeaway-cup','coffee|a cup of coffee|coffee cup')
 aliases('telescope','telescope')
 const choose=(...xs)=>xs.find(x=>S.has(x))
 const addDefault=(role,thing)=>{
    const row=rules.find(r=>r.name===role)
    if(row&&thing)row.implicit=thing
 }
 for(const [role,thing] of Object.entries({eating:'pizza',driving:'convertible',riding:'action-horse',piloting:'cloud',skating:'action-skateboard',surfing:'action-surfboard',sailing:'open-motorboat',gliding:'action-hang-glider',working:'action-laptop',ballooning:'action-hot-air-balloon'}))
    addDefault(role,choose(thing))
 const extra=(name,keys)=>rules.find(r=>r.name===name).phrases.push(...keys.split('|'))
 extra('skating','skateboarding|skateboards|riding a skateboard|skating|skates|roller skating|skating through|kickflipping')
 extra('surfing','surfs|surfing the waves|riding the waves|surfing waves')
 extra('eating','munching|munching on|enjoys|chewing|snacking on|feasting on|gobbling|devours|swallowing|licks')
 extra('chasing','stalking|chased|chases after|chasing a|trying to catch up with|sprinting after|in pursuit of|pursues|hunting down|running behind')
 extra('wearing','wearing a|putting on|trying on|dressed as|disguised as')
 extra('holding','carries|showing|holding a|holding an|clutching|brandishing|gripping a|swinging a|grabs|grasping a|waving around')
 extra('flying over','flying past|gliding past|cruising above|soaring across|flying toward|sailing above')
 const direction=['over','flying over','jumping over','looking up','dreaming of','painting','photographing','facing','under','behind','in front','chasing','hanging','falling']
 const targets=[]
 for(const [scene,object,setting] of [
    ['moon',choose('crescent-moon','full-moon'),'space'],['bridge',choose('bridge-at-night','bridge'),'city'],
    ['castle',choose('castle','european-castle'),'meadow'],['mountains',choose('mountain','snow-capped-mountain'),'sky'],
    ['volcano',choose('volcano'),'sky'],['pyramids',choose('great-pyramid'),'desert']
 ])if(object&&spec.scenes.includes(scene))targets.push({scene,object,setting,verbs:direction})
 if(S.has('action-wings'))addDefault('piloting','action-wings')
 if(S.has('person'))addDefault('passenger','person')
 return {tools,motion,targets,intransitive:rules.filter(k=>k.implicit).map(r=>({role:r.name,object:r.implicit,setting:r.setting}))}
}
// Target disambiguation happens before slot counting and color binding.
// In particular a reachable celestial body is distinct from a lunar setting.
export function resolveActions(c,t,gap) {
 const {l,f,vocab:v,spec}=c
 const at=name=>t.r[v.relations.findIndex(r=>r.name===name)]
 const noun=key=>t.o[spec.subjects.indexOf(key)-1]
 const maps=[]
 for(const {scene,object,verbs} of v.targets) {
    const a=[t.s[spec.scenes.indexOf(scene)-1]],b=[noun(object)]
    const labels=verbs.map(at)
    maps.push(reverse(l,a,b,[labels]),reverse(l,a,b,[labels,t.c]))
 }
 if(maps.length)l.run(l.add(8,maps))
 // Supply a prop only when the action follows a subject and has no
 // noun of its own. The prop is another learned class in the same run.
 const tags=[],markers=[],rows=[]
 for(const {role,object} of v.intransitive) {
    const mark=f.allocate(),r=at(role)
    tags.push(r);markers.push(mark);rows.push([mark,[r,noun(object)]])
 }
 if(tags.length){
    const end=[gap,...t.r,...t.l,...t.s,...t.h,...t.f]
    l.run(l.add(8,[reverse(l,tags,markers,[t.o],[end])]))
    l.run(l.multiple(new Map(rows)))
 }
}
