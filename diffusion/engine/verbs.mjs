// English verb families. Keep irregular forms explicit, e.g. stole and
// stole(n) cannot be inferred by simply trimming -ing. Most inflections
// are only used when a noun, exact phrase or higher-priority sense does
// not already occupy the term.
const irregular={
 arise:'arose arisen',awake:'awoke awoken',beat:'beat beaten',bend:'bent',bind:'bound',bite:'bit bitten',blow:'blew blown',
 break:'broke broken',bring:'brought',build:'built',buy:'bought',catch:'caught',choose:'chose chosen',come:'came',
 cut:'cut',deal:'dealt',dig:'dug',dive:'dived dove',do:'did done',draw:'drew drawn',drink:'drank drunk',
 drive:'drove driven',eat:'ate eaten',fall:'fell fallen',feed:'fed',fight:'fought',find:'found',fly:'flew flown',
 freeze:'froze frozen',get:'got gotten',give:'gave given',go:'went gone',grow:'grew grown',hang:'hung',
 have:'had',hear:'heard',hide:'hid hidden',hit:'hit',hold:'held',keep:'kept',kneel:'knelt kneeled',sew:'sewed sewn',weep:'wept',sweep:'swept',sit:'sat',
 lead:'led',leave:'left',lend:'lent',let:'let',lie:'lay lain',light:'lit lighted',lose:'lost',make:'made',
 meet:'met',pay:'paid',put:'put',read:'read',ride:'rode ridden',ring:'rang rung',rise:'rose risen',run:'ran',
 say:'said',see:'saw seen',sell:'sold',send:'sent',set:'set',shake:'shook shaken',shine:'shone shined',
 shoot:'shot',sing:'sang sung',sleep:'slept',slide:'slid',speak:'spoke spoken',spin:'spun',
 spit:'spat',split:'split',spread:'spread',stand:'stood',steal:'stole stolen',stick:'stuck',swim:'swam swum',
 swing:'swung',take:'took taken',teach:'taught',tell:'told',think:'thought',throw:'threw thrown',
 wake:'woke woken',wear:'wore worn',win:'won',write:'wrote written',cast:'cast'
}
const doubles=new Set('get hop skip jog run swim plan clap slam sit pat pet nod hug grab stop dig spin rub drop slip trip hit shop sip win wrap wag stir bat tap put fit knit kid flip drum snap trot chat cut strum knit scrub jam step skim tug beg scan rip drag trim zip grin grin nap chop whip'.split(' '))
export function forms(stem){
 const y=/[^aeiou]y$/.test(stem)
 const doubled=doubles.has(stem)?stem+stem.at(-1):stem
 const plural=stem==='have'?'has':y?stem.slice(0,-1)+'ies':stem+(/(s|ch|sh|x|z|go|do)$/.test(stem)?'es':'s')
 const doing=/ie$/.test(stem)?stem.slice(0,-2)+'ying':
    /[^ey]e$/.test(stem)?stem.slice(0,-1)+'ing':doubled+'ing'
 const past=irregular[stem]?.split(' ')||[y?stem.slice(0,-1)+'ied':doubled+(stem.endsWith('e')?'d':'ed')]
 return [...new Set([stem,plural,doing,...past])]
}
const groups={
 driving:'drive steer',riding:'ride mount',wearing:'wear don sport',holding:'hold clutch grab carry wield grasp grip',
 'inside':'enter',eating:'eat bite chew munch devour lick nibble taste gulp gobble gnaw consume swallow crunch',
 chasing:'chase follow pursue hunt stalk',facing:'meet face greet confront watch observe admire approach',
 piloting:'pilot fly steer',sailing:'sail row paddle navigate',surfing:'surf',skating:'skate skateboard',
 'playing music':'strum pluck',pushing:'push shove roll',jumping:'jump vault leap hop skip spring bounce bound',
 running:'run jog sprint dash gallop rush hurry race zoom trot bolt scurry scramble march accelerate scamper',
 walking:'walk stroll wander roam explore travel march hike saunter strut amble parade creep sneak tiptoe',
 'flying free':'glide soar hover float drift',falling:'fall tumble plummet drop descend slip trip crash',
 swimming:'swim wade float bathe splash',diving:'dive snorkel plunge',sleeping:'sleep nap snooze doze snore rest relax dream',
 dancing:'dance groove twirl spin waltz breakdance twirl',singing:'sing rap perform beatbox yodel hum',
 howling:'howl bark roar bay',climbing:'climb scale ascend',swinging:'swing sway',sliding:'slide',
 'standing guard':'guard protect defend',kicking:'kick punt',throwing:'throw toss hurl pitch fling chuck launch',
 catching:'catch snatch fetch',bouncing:'dribble bounce',balancing:'balance juggle',lifting:'lift raise hoist',
 pulling:'pull drag tug tow haul',hugging:'hug embrace cuddle snuggle squeeze comfort',
 kissing:'kiss smooch nuzzle boop',fighting:'fight battle attack punch box wrestle duel spar challenge',
 giving:'give offer present deliver bring gift hand pass receive accept',smelling:'smell sniff pick',
 reading:'read study learn',drinking:'drink sip slurp',cooking:'cook prepare',painting:'paint draw sketch illustrate doodle',
 writing:'write scribble journal',fishing:'fish reel',photographing:'photograph film record',
 repairing:'repair fix build construct assemble hammer mend manufacture invent tinker design',
 computing:'code type program debug hack compute work',gaming:'game stream',calling:'call dial phone text',
 listening:'listen hear',celebrating:'celebrate cheer laugh giggle grin smile',
 'casting a spell':'cast conjure summon enchant',crying:'cry sob weep sweat',cleaning:'clean mop scrub wash polish',
 showering:'shower',gardening:'garden plant grow harvest tend',saluting:'salute wave',winning:'win triumph',
 sheltering:'shelter',meditating:'meditate pray levitate contemplate',frying:'fry saute',
 skiing:'ski',watering:'water sprinkle',sweeping:'sweep',grilling:'grill barbecue roast',
 experimenting:'experiment research',baking:'bake',stirring:'stir whisk boil simmer brew',stargazing:'stargaze',
 woodworking:'saw carve',weightlifting:'exercise deadlift squat','playing drums':'drum',
 feeding:'feed',petting:'pat stroke groom',interviewing:'interview',teaching:'teach tutor',
 digging:'dig shovel excavate',melting:'melt',unlocking:'unlock open',vacuuming:'vacuum',
 pouring:'pour spill',cycling:'cycle pedal bike',snowboarding:'snowboard',welding:'weld solder',
 'waking up':'wake awaken',spraying:'spray squirt',sewing:'sew knit crochet',boxing:'box spar',
 juggling:'juggle',rising:'rise ascend',shopping:'shop buy',knocking:'knock',camping:'camp',
 'planting':'plant sow','rowing':'row',serving:'serve',bathing:'bathe',fencing:'fence',flying:'fly'
}
const phrases={
 jumping:'jump up|hop up|leaping up|leap into the air|doing a jump|jumping high|jumping really high|jumping for joy|jumping into the air|jumps into the air|leaping into the air|jumped high|jumping out of|springing into the air|hopping around|leaping forward',
 running:'goes for a run|running to|running on|running along|runs across|runs along|runs through|runs in|dashing through|sprinting through|racing through|racing across|racing down|galloping along|gallops across|galloping on|jogging in|jogging on|trotting through|taking a run|speeding along|scampering across|running around|sprinting on|sprinting across|running down a path',
 walking:'walks through|walks across|walks down|walks on|walks in|walks along|walking on|walking along|walking around|wandering in|strolling in|strolling along|marching through|wanders through|skipping along|going for a walk|traveling through|hiking through|hiking across|hiking in|trudging through|going on a hike',
 climbing:'climbs up|climbing over|climbs over|clambering up|going up|scaling a|scales a|climbing the side of|climbs a|hangs onto|hanging on to|climbing to the top of|hiking up a',
 'flying free':'flies|flew|flown|flying around|flying high in|flying through the air|flying in the air|flapping its wings|flapping|soars through|soaring through|soaring in|gliding through|gliding in|hovering in|floating in the air|hovering above the ground|zooming through|taking flight',
 'flying over':'flies over|flown over|flew over|soars over|glides over|hovers above|floats above|floating high above|swooping over|swooping down on|sailing over|zooming over|drifting over|circling above|circling|orbiting',
 falling:'falls off|falls from|falling off|falling out of|tumbling off|jumping off|leaping off|jumping down from|dropping out of|falls out of|falls through|descending from|landing in|landing on',
 swimming:'swims in|swims across|swims through|paddling across|paddles across|paddling through|swimming along|doing laps|floating in water|floating in the sea|bobbing in|going for a swim|swimming around|jumping out of the water|jumping through the waves|jumps out of|leaps out of|swimming underwater',
 diving:'dives into|dived into|diving off|diving down|going scuba diving|underwater diving|plunges into|dunking into',
 chasing:'runs after|ran after|running after a|races after|following behind|hunting for|in pursuit|racing after|reaching out for|hunting down|attacking from behind|trying to catch up to|seeking|running towards|trying to grab',
 leading:'runs away from|runs from|being pursued by|chased by|is chased by|escapes from|evading|dodging|fleeing|outrunning|escaping from a|running ahead of|being followed by',
 pulling:'walks a|walks the|walking his|walking her|tugging on|walking with|dragging a|pulls a|tugs at|tugging at|yanking|hauling a|leading the way for',
 holding:'carrying a|carrying an|carrying the|carrying around|holding onto|holding in its hands|showing me|has a|has an|holding out|grabbing a|clutching a|brandishing a|carrying over one shoulder|holding with both hands|waving around a|armed with|equipped with|plays|plays a|plays the|playing the|using a',
 wearing:'wearing the|putting on a|sports a|rocking a|wears a|with a stylish|wearing an|trying on a|dressed in a|donning a|wearing big|all dressed up in|wearing cool|donning an|decked out in',
 eating:'nibbling|nibbles|nibbles on|eats a|snacking|snacks on|biting into|takes a bite of|taking a bite out of|chomping|chomping on|biting a|chews on|feasting|gobbling up|enjoying a|having a bite of|slurping up|devouring a|licking a|munches on|feeding itself|taking a big bite of|has a bite of',
 drinking:'drinks a|drinks from|sips a|sips from|taking a sip of|takes a sip of|drinking a cup of|having a cup of|sipping a cup of|drinking out of a|having coffee|drinking from a',
 'playing music':'strums|strums a|plays guitar|playing the guitar|playing guitar|playing a guitar|strumming a guitar|jamming|jamming on|playing electric guitar|playing an electric guitar|playing acoustic guitar|playing bass guitar|playing a ukulele|strumming a ukulele|performing a solo|playing a guitar solo|making music|rocking out|shredding on a guitar',
 'playing drums':'plays drums|plays the drums|beating a drum|beating the drums|playing percussion|banging on drums|on drums',
 'playing piano':'plays piano|plays the piano|plays keyboard|plays a piano|plays the keyboard|at a keyboard|practicing piano',
 gaming:'plays video games|plays games|plays a video game|playing a videogame|playing a console|playing on a console|playing on a game console|streaming a game|playing a game on|playing with a controller|using a gamepad|holding a game controller|playing an arcade game',
 computing:'codes|programs|writing software|writing some code|coding at|programming at|working at a computer|typing away|using the internet|typing code|writing computer code|playing on a laptop|working late|doing work|programming in|checking email',
 photographing:'photographs|takes a photo|snaps a photo|takes pictures|taking a picture with|taking a photo with|snapping a photo with|shooting with a camera|taking landscape photos|taking photographs of',
 'casting a spell':'casts a spell|casts spells|casting a spell on|cast a spell|conjures up|casting lightning|does magic|uses magic|summoning magic|wizarding|casting a magical spell|conjuring up',
 'breathing fire':'breathing flames|breathes flames|breathed fire|breathing out flames|spewing flames|spits fire|spews fire|blowing flames|spewing fire|shooting flames|belching fire|flame throwing|fire breathing',
 sleeping:'sleeps in|sleeping peacefully|sleeping in|goes to sleep|asleep in|having a nap|sleeping under the stars|taking a break|lying down|laying down|resting in|lying asleep|fast asleep in|curled up asleep|curled up in|taking a rest',
 'lying on':'lying in|laying on|lying down on|sleeping on a|sleeping on the|curled up on|stretched out on',
 dancing:'dances in|dances with|dancing around|dancing on|doing a spin|having a dance party|performing ballet|dancing at|twirling on one foot|ballet|tapping its feet|disco dancing|busting some moves',
 kissing:'high five|high fives|high fiving|giving a high five to|reaching up to high five|reaching to high five|giving a kiss to|kisses a|kisses the|giving a hug to|fist bumping',
 hugging:'hugging each other|giving a hug|cuddling with|cuddling up to|hugging tightly|snuggling up with|snuggles with|cradling|cuddles with|squeezing a|holding close',
 giving:'hands over|holds out|offers a|offers the|passes a|giving out|showing a|sending|sending a|donating|bringing a|handing a|serves a|serving a|passing a|delivering a',
 surfing:'surfs|surfs a wave|catches a wave|surfing on a wave|riding a wave|catching a wave|surfing on the waves|goes surfing|surfing in|surfing at|riding waves|riding a surfboard|riding on a surfboard',
 skating:'skates on|skateboarding down|skateboarding through|skateboarding in|skateboards through|riding on a skateboard|doing a kickflip|doing an ollie|kick flipping',
 working:'types on|works on|typing into|playing on|working with a laptop|sitting at a|using the keyboard|using the computer at|programming with',
 'under':'hiding underneath|sleeping under|napping under|relaxing under|dancing under|swimming underneath|swimming under|ducking under|walking under|standing under|sitting under|hiding beneath|under a giant|rolling under',
 'inside':'jumping into|leaping into|getting into|rides in|standing inside|laying in|sits in|partially inside|tucked into|standing inside of|perched in|sitting inside of',
 riding:'riding atop a|rides a|rode a|rides on|riding the|sitting on the back of|galloping on a|sitting on a giant|riding bareback on|hitching a ride on|going for a ride on|balancing on top of',
 driving:'driving an|drove a|drives the|riding in a|at the wheel|speeding away in|at the controls of|steering a|racing a|driving around the city in|behind the wheel of a|in the front seat of|riding around in',
 'looking up':'howling to|howled at|howls at|looks up at|gazes up at|waving up at|raising its head to',
 'in love':'blows a kiss|falling for|in love with|surrounded by hearts',
 celebrating:'throwing a party|having a party|partying with|celebrates a birthday|throwing confetti|celebrating its birthday|jumping with joy|jumping up and down with joy|having fun|cheering for|laughing at',
 reading:'studies a|reading from|reading from a|reading a book in|reading an|reading an old|checking out a book|lost in a book',
 balancing:'balancing a ball on its nose|balancing a ball on his nose|balancing a ball on her nose|balancing a ball|carrying a ball on its head|spinning a ball',
 throwing:'chucks|throws a|throws the|hurls a|flings a|tosses a|tosses the|throwing up|shoots a|shoots|shooting a|firing|blasting|flips',
 'jumping over':'clearing|clears|clear|cleared|jumps above|jumped above|jumping high over|jumping right over|leaps above|leaped over|leapt across|hops across|bound over|bounds over|springs over|springing across|soared over|skips over|vault over|vaulted over|bouncing across|leaping across|leaping high over|hopping across|jumping over a giant|hurdles|hurdles over|hurdling over|leaping across the top of'
}
export function inflect(rules,words){
 const byName=Object.fromEntries(rules.map((r,i)=>[r.name,'r'+i]))
 for(const [role,ext] of Object.entries(groups)){
    const key=byName[role]
    if(!key)continue
    for(const root of ext.split(' '))for(const term of forms(root)){
       const current=words[term]
       if(current&&current[1]<2)continue
       words[term]=[key,0]
    }
 }
 for(const [role,line] of Object.entries(phrases)){
    const key=byName[role]
    if(!key)continue
    for(const term of line.split('|'))words[term]=[key,0]
 }
}

export function everyday(role){
 const make=(name,scene,thing,terms,a=[438,469,864],b=[632,623,489],front=false,tilt=0,other=0)=>
    role(name,a,b,scene,terms,thing,front,tilt,other)
 make('cycling','park','action-bicycle','cycling|biking|riding a bike|riding a bicycle|riding on a bicycle|riding on a bike|pedaling|pedalling|pedals|pedal|pedalled|pedaled|cycles|cycles on|goes cycling|going for a bike ride|mountain biking|riding bicycles|cycling through|cycling in|pedaling on|bicycling',[510,333,524],[500,682,815],true)
 make('snowboarding','snow','action-snowboard','snowboarding|snowboards|snowboarding down|snowboarding on|goes snowboarding|snowboarding down a mountain|riding a snowboard|sliding down a snowy hill',[500,398,712],[486,772,951],true,-11,-11)
 make('sledding','snowroad','open-sled','sledding|sledging|tobogganing|riding a sled|going sledding|riding a sleigh|sledding down|on a sled|on a sleigh',[510,411,680],[500,689,1094])
 make('feeding','farm','red-apple','feeding|feeds|feed|fed|giving food to|giving treats to|giving a treat to|feeding a|hand feeding|hand feeds|handing food to|feeding the|offering food to',[322,435,824,-1],[692,645,583],false,7,-4)
 make('petting','park','dog','petting|pets a|pets the|petting a|patting|patting a|stroking|caressing|caring for|grooming|brushing the fur of|massaging|playing fetch with|tending to a sick',[350,417,805,-1],[640,665,601],false,13)
 make('treating','lab','stethoscope','treating|examining a sick|checking on|healing|taking care of a sick|nursing a sick|looking after|giving medicine to|helping|rescuing|checking the heartbeat of',[338,433,841,-1],[694,634,641],false,12)
 make('interviewing','backstage','action-microphone','interviewing|interviews|asking a question|asking questions|reporting|reporting on|presenting the news|hosting a show|recording a podcast',[302,466,785,-1],[714,483,792])
 make('spraying','garden','sweat-droplets','spraying|sprays|spraying water|splashing water on|shooting water|watering with a hose|sprinkling|blowing bubbles|blowing water|spitting water|squirting water at',[696,472,827],[266,567,574],false,-4,56)
 make('planting','garden','seedling','planting a|plants a|planting the|plants the|planting|planting flowers|sowing|sowing seeds|replanting|potting|growing a|planting seeds|growing plants|planting a seed|planting a tree in',[342,523,786,-1],[721,617,641],false,7)
 make('bathing','bathroom','action-bathtub','bathing|taking a bath|taking a bubble bath|having a bath|soaking|having a bubble bath|sitting in the bath|washing itself',[500,374,646],[500,699,1113])
 make('shopping','groceryaisle','shopping-cart','shopping|shopping for|going shopping|grocery shopping|buying groceries|shopping for groceries|pushing a shopping cart|at the supermarket|going to the store',[680,459,811],[360,654,727],false,-6)
 make('camping','firelightcamp','tent','camping|camping out|camping in|pitching a tent|setting up camp|camping by|going camping|camping next to|camping near',[284,519,712,-1],[683,582,800])
 make('sewing','workshop','sewing-needle','sewing|stitching|knitting|crocheting|doing embroidery|embroidering|making clothes|stitching up|mending a shirt',[466,432,798],[584,681,546])
 make('unlocking','treasurevault','locked','unlocking|unlocks|opening|opens|opening a|picking a lock|locking|locking up|turning a key|opening the door|unlocking a door',[336,464,733,-1],[682,536,787],true,0)
 make('knocking','room','door','knocking|knocking at|knocking on|knocks on|waiting at the door|standing in a doorway|opening a door|opening the front door|closing the door',[677,583,689],[370,492,1004],true)
 make('waking up','bedroom','alarm-clock','wakes up|waking up|woke up|getting up|getting out of bed|stretching|waking|wakes|waking someone up|yawning|turning off an alarm',[425,547,799,-1],[730,678,464],false,7)
 make('melting','kitchen','droplet','melting|melts|melted|dripping|drips|leaking|thawing|dripping wax|dripping water',[464,447,795],[668,731,300],true,4)
 make('pouring','kitchen','tumbler-glass','pouring|pours|pour|spilling|spills|tipping over|emptying|filling|filling up|pouring into|pours into',[351,326,651,-1],[640,694,642],false,48)
 make('rising','sky','cloud','rising|rises|rising above|rising up|floating up|drifting up|drifting up past|lifting off|ascending past|ascending into|going up into the air|launching into space|blasting off|taking off into the sky',[371,292,524],[680,627,783],true,9)
 make('handstand','gym','sparkles','doing a handstand|doing handstands|performing a handstand|standing on its head|standing on his head|standing on her head|upside down on its head|doing a headstand|doing a cartwheel|doing a backflip|flipping upside down|backflipping|flipping over|somersaulting',[488,484,851],[750,206,349],true,180)
 make('reaching','garden','glowing-star','reaching|reaching for|reaches for|reaching out to|touching|touches|pointing to|reaching up to|reaching up for|stretching for|trying to reach|picking up|picks up|picking up a|holding out a paw to',[385,590,810,-1],[730,274,393],false,10)
 make('kneeling','shrine','lotus','kneeling|kneels|bowing|bows|bowing to|kneeling before|kneeling down|kneeling in front of|bowing before|praying to',[324,607,637,-1],[691,488,870],false,28)
 make('hiding','forest','deciduous-tree','hiding|hiding behind a|hiding behind the|hides behind|ducking behind|peeking around|peering around|peering from behind|hiding in the bushes',[389,506,702],[589,503,1016])
 make('talking','room','speech-balloon','talking|speaking|chatting|speaks|talks|saying something|asking|shouting|yelling|speaking to|speaking with|chatting to|chatting with|having a conversation with|shouting at|yelling at|talks to|telling a story',[298,489,741,-1],[704,488,748])
 make('writing music','concert','musical-score','composing|composing music|writing music|writing a song|writing songs|conducting|conducting an orchestra|reading sheet music')
 make('playing cards','room','playing-card-black-joker|joker','playing cards|playing poker|playing solitaire|playing blackjack|shuffling cards|dealing cards|performing a card trick')
 make('delivering mail','street','envelope','delivering mail|sending a letter|delivering a letter|sending mail|mailing a letter|sending an email|carrying mail|posting a letter|delivering a package|bringing mail')
 make('hatching','barninterior','egg','hatching|hatches|hatching from|hatching out of|emerging from an egg|breaking out of an egg',[493,364,617],[505,733,586])
 make('catching light','starrysky','glowing-star','catching stars|catching a star|catching a shooting star|holding a star|capturing a star|collecting stars|wishing on a star|wishing upon a star|reaching for the stars',[482,513,859],[692,336,453])
 make('brewing coffee','cafe','hot-beverage','brewing coffee|making coffee|serving coffee|drinking coffee|having a morning coffee|pouring coffee|drinking tea|sipping tea|having tea|sipping coffee|sipping hot chocolate')
 make('cutting','workshop','scissors','cutting|cutting out|snipping|trimming|cutting paper|cutting fabric|cutting hair|getting a haircut|cutting with scissors')
 make('brushing teeth','bathroom','toothbrush','brushing its teeth|brushing teeth|brushing his teeth|brushing her teeth|brushing their teeth|cleaning its teeth|cleaning teeth|brushing with a toothbrush',[516,458,839],[457,635,656])
 make('launching','spaceport','rocket','launching a rocket|launching a spaceship|building a rocket|watching a rocket launch|launching satellites|controlling a rocket|going to space',[297,570,726,-1],[687,456,852])
 make('fencing','castle','crossed-swords','fencing|sword fighting|fighting with swords|swinging a sword|wielding a sword|dueling with swords|swordfighting|fighting with a sword')
 make('boxing','gym','boxing-glove','boxing|kickboxing|practicing boxing|throwing a punch|throwing punches|boxing in a ring|wearing boxing gloves|shadowboxing|sparring',[593,496,874],[292,590,513])
 make('tripping','street','banana','slipping on|tripping over|falling over|tripping on|slipping on a banana peel|slipping on a banana|slipping and falling|tumbling over',[474,439,788],[544,758,381],false,-43)
 make('tilting','meadow','butterfly','leaning over|bending over|investigating a|bending down|looking down at|bending down to look at|stopping to watch',[641,420,823],[259,697,399],false,-20)
 make('performing tricks','stage','sparkles','doing tricks|performing tricks|showing off tricks|putting on a show|performing acrobatics|doing gymnastics|doing flips|doing a somersault',[521,478,817],[246,293,367],true,-38)
 make('covering','rainytown','umbrella','covering|shielding|sheltering|keeping dry|protecting from the rain',[451,300,819],[570,671,593],true)
 make('neckwear','snow','scarf','wearing a scarf|wearing a warm scarf|wrapped in a scarf|sporting a scarf',[503,424,741],[500,689,645])
 make('dressed','room','t-shirt','putting on clothes|wearing a shirt|wearing a t shirt',[500,304,554],[500,691,672])
}
