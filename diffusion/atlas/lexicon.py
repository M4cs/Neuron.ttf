"""Resolve English synonyms and concrete noun subtypes to renderer concepts.
All WordNet work happens at build time, all phrase recognition inside GSUB.
"""
from pathlib import Path
from zipfile import ZipFile
from collections import defaultdict, Counter
import json,re
base=Path(__file__).resolve().parent
data=base/'data'
out=base/'out'
scenes=json.loads((out/'spec.json').read_text())['subjects']
lights='sunset night sunrise aurora eclipse twilight day neon cosmic underwater fire winter violet overcast'.split()
weathers='rain snow storm fog stars hearts rainbow leaves bubbles sparks petals fireworks'.split()
colors='red orange yellow green blue purple pink black white cyan brown gold'.split()
categories=json.loads((data/'package'/'metadata.json').read_text())['categories']
keys=json.loads((data/'package'/'icons.json').read_text())['icons']
people='''man-astronaut woman-astronaut man-mage woman-mage man-dancing woman-dancing man-pilot woman-pilot woman-singer man-singer man-walking woman-walking man-running woman-running man-scientist woman-scientist man-elf woman-elf man-judge woman-judge man-fairy woman-fairy man-teacher woman-teacher man-surfing woman-surfing woman-merpeople man-merpeople woman-superhero man-superhero man-artist woman-artist woman-farmer man-farmer man-cook woman-cook man-student woman-student woman-vampire man-vampire man-mechanic woman-mechanic'''.split()
symbols='''infinity atom-symbol biohazard radioactivity peace-symbol yin-yang heart-decoration star-of-david trident-emblem fleur-de-lis red-circle blue-circle black-circle white-large-square black-large-square sparkles hundred-points music sharp flower diamond-with-a-dot'''.split()
emotions='''alien alien-monster bomb broken-heart cat-with-tears-of-joy clown-face collision cowboy-hat-face crying-cat crying-face dizzy dog-face exploding-head ghost goblin grinning-face growing-heart hear-no-evil-monkey heart-on-fire heart-with-arrow heart-with-ribbon hole hugging-face kiss-mark love-letter melting-face nerd-face ogre pile-of-poo red-heart robot see-no-evil-monkey skull skull-and-crossbones sleeping-face smiling-face smiling-face-with-halo smiling-face-with-heart-eyes smiling-face-with-sunglasses smiling-face-with-horns sparkling-heart speak-no-evil-monkey speech-balloon star-struck thinking-face thought-balloon two-hearts upside-down-face winking-face zzz'''.split()
omit='e-mail eleven-oclock middle-finger sun-behind-small-cloud office-building-disabled'.split()
objects=[]
def eligible(k,v):
    if v in omit or v not in keys or re.search(r'\d|oclock|thirty|(?:-dark|-medium|-light)$|facing-right',v):return False
    if k=='Flags':return v in ['pirate-flag','chequered-flag','rainbow-flag','black-flag','white-flag']
    if k=='People & Body' and v.startswith(('man-','woman-')):return v in people
    if k=='Smileys & Emotion':return v in emotions
    if k=='Symbols':return v in symbols
    return True
preferences={
'forest':'badger bear black-bear boar deer chipmunk fox wolf owl hedgehog mushroom brown-mushroom moose raccoon skunk paw-prints squirrel evergreen-tree fallen-leaf maple-leaf spider spider-web rabbit-face guide-dog cave',
'garden':'bee honeybee rose tulip blossom butterfly bouquet hibiscus seedling sunflower cherry-blossom rose lotus lady-beetle snail four-leaf-clover white-flower flower',
'savanna':'lion tiger tiger-face leopard elephant rhinoceros giraffe cheetah hyena hippopotamus zebra ostrich',
'jungle':'parrot monkey monkey-face gorilla orangutan sloth lizard snake orangutan crocodile monkey-face peacock palm-tree leopard lemur sauropod t-rex',
'lake':'frog duck swan beaver otter flamingo goose lotus fishing-pole canoe',
'farm':'chicken rooster cow cow-face ox sheep ewe ram donkey pig pig-face horse horse-face goat turkey sheaf-of-rice tractor water-buffalo farmer bison goose baby-chick',
'mountains':'eagle goat llama mountain climbing person-climbing bicycle tent goat snowboarder backpack hiking-boot dragon phoenix-bird',
'castle':'crown scroll shield prince princess guard person-mage man-mage woman-mage dragon dragon-face magic-wand unicorn crossed-swords dagger person-elf person-genie fairy person-fairy person-with-crown bow-and-arrow',
'desert':'camel cactus scorpion two-hump-camel',
'underwater':'fish octopus crab squid shrimp shark jellyfish lobster blowfish tropical-fish coral oyster diving-mask turtle',
'ocean':'whale dolphin seal shark spouting-whale speedboat sailboat speedboat ship anchor water-wave passenger-ship ferry motor-boat pirate-flag',
'beach':'spiral-shell coconut umbrella-on-ground surfing person-surfing beach-with-umbrella person-swimming tropical-drink',
'space':'astronaut satellite rocket flying-saucer alien alien-monster robot satellite-antenna globe-showing-americas globe-showing-europe-africa globe-showing-asia-australia ringed-planet comet milky-way shooting-star star glowing-star',
'sky':'helicopter airplane small-airplane airplane-departure airplane-arrival hot-air-balloon cloud bird dove kite balloon parachute pilot eagle',
'snow':'penguin polar-bear snowman snowman-without-snow skis ice-skate sled snowflake ice skier santa-claus',
'graveyard':'ghost ghost skull skull-and-crossbones coffin person-zombie person-vampire troll ogre goblin bat headstone jack-o-lantern',
'road':'pickup-truck automobile oncoming-automobile tractor taxi police-car oncoming-police-car ambulance red-car automobile motorcycle racing-car fire-engine delivery-truck bus oncoming-bus minibus articulated-lorry motor-scooter sport-utility-vehicle fuel-pump trolleybus',
'station':'railway-car train station locomotive metro tram monorail light-rail steam-engine bullet-train high-speed-train tram-car railway-track',
'stage':'guitar violin musical-keyboard saxophone drum trumpet flute microphone studio-microphone musical-notes musical-note piano radio artist person-dancing woman-dancing man-dancing singer man-singer woman-singer',
'stadium':'football rugby-football soccer-ball american-football baseball cricket-game basketball bowling ice-hockey trophy softball running-shoe tennis golf volleyball',
'cafe':'doughnut coffee hot-beverage croissant teapot bubble-tea teacup-without-handle cupcake shortcake cake espresso cookie wine-glass',
'lab':'microscope dna scientist test-tube petri-dish syringe stethoscope health-worker computer desktop-computer laptop keyboard gear microbe telescope camera',
'library':'books book notebook bookmark closed-book blue-book green-book orange-book open-book scroll ledger student teacher',
'room':'potted-plant couch-and-lamp chair television clock bed candle mirror bathtub',
'temple':'shinto-shrine japanese-castle kimono ninja cherry-blossom red-paper-lantern',
'city':'skyscraper police-officer detective office-worker construction-worker superhero person-superhero person-supervillain traffic-light postbox bank money-bag coin',
'park':'cat dog dog-face cat-face poodle black-cat rabbit mouse horse bird bench tree squirrel boy girl child family man woman person',
'camp':'fire tent',
'kitchen':'pot-of-food oven cook pot cooking knife kitchen-knife burger fried-egg chicken-leg'
}
preference={v:k for k,group in preferences.items() for v in group.split()}
air=set('helicopter airplane small-airplane airplane-departure airplane-arrival flying-saucer dove eagle dragon bird bat fairy person-fairy person-levitating wing phoenix-bird butterfly balloon kite parachute ghost cloud flying-saucer rocket satellite comet shooting-star ringed-planet astronaut robot alien owl parrot cupid honeybee dragonfly person-superhero'.split())
water=set('whale dolphin seal turtle octopus fish shark jellyfish blue-whale tropical-fish spouting-whale blowfish squid'.split())
for k,group in categories.items():
    for v in group:
        if eligible(k,v):
            tail=re.sub('^(man-|woman-)','',v)
            fallback={'Activities':'park','Animals & Nature':'meadow','Travel & Places':'city','Food & Drink':'kitchen','Objects':'room','People & Body':'park','Smileys & Emotion':'sky'}.get(k,'meadow')
            default=preference.get(v,preference.get(tail,fallback))
            assert default in scenes
            objects.append((v,k,default,1 if v in air or tail in air else 2 if v in water else 0))
names=[v[0] for v in objects]
def clean(s):
    return ' '.join(re.sub('[^a-z0-9 ]',' ',s.lower()).split())
book={}
def add(word,key,level=0,force=False):
    w=clean(word)
    if not w or len(w)>47 or len(w.split())>6 or (len(w)<2 and not w.isdigit()):return
    if w not in book or force or book[w][1]>level:book[w]=(key,level)
def put(key,aliases,level=0,force=True):
    for word in aliases.split('|'):add(word,key,level,force)
for i,item in enumerate(names):add(item,'o'+str(i))
# Explicit concept names and high-frequency paraphrases.
aliases="""
cat:kitten|kitty|feline|tomcat|house cat|tabby|kitten cat|ginger cat|kitty cat|kittens|kitties|meow
dog:puppy|pup|puppies|hound|canine|doggy|doggo|doggie|pet dog|golden retriever|labrador|husky|corgi|pug|shepherd|shiba|shiba inu|pitbull|bulldog|dachshund|beagle|chihuahua|border collie|doggy
dog-face:puppy face|dog head
chipmunk:squirrel|squirrels|woodchuck
hamster:guinea pig|gerbil
rabbit:bunny|bunny rabbit|hare
owl:barn owl|snowy owl
prince:king|monarch|emperor
princess:queen|empress
badger:honey badger
lion:lioness|cub
leopard:panther|jaguar|cheetah|cougar|lynx|puma|snow leopard
tiger:bengal tiger
bear:grizzly|grizzly bear|brown bear|bear cub
panda:panda bear|giant panda
polar-bear:arctic bear
raccoon:raccoon dog
wolf:wolves|werewolf|direwolf|dire wolf
fox:red fox|arctic fox|fennec|fennec fox|foxes
deer:reindeer|doe|buck|stag|elk|gazelle|antelope
camel:dromedary
llama:alpaca
rhinoceros:rhino
hippopotamus:hippo
horse:pony|stallion|mare|foal|donkey horse|mustang
ewe:sheep|lamb|sheepdog lamb
ox:bull|bovine|yak
cow:calf|dairy cow
pig:piglet|hog|boar pig
dragon:wyvern|drake|big dragon|fire dragon|chinese dragon|green dragon|flying dragon
unicorn:pegasus|magical horse
phoenix-bird:phoenix|firebird
sauropod:dino|dinosaur|brontosaurus|diplodocus
t-rex:tyrannosaurus|trex|tyrannosaurus rex|raptor|velociraptor|triceratops
crocodile:alligator|gator
lizard:gecko|iguana|chameleon|salamander|axolotl
snake:viper|python|cobra|serpent|rattlesnake
turtle:tortoise|sea turtle
whale:blue whale|orca|killer whale
dolphin:porpoise
fish:salmon|goldfish|trout|koi|koi fish|carp|bass fish|tuna
tropical-fish:clownfish|clown fish|angelfish
shark:great white|great white shark|hammerhead
squid:kraken
seal:sea lion|walrus
spiral-shell:seashell|shell
goose:geese
dove:pigeon|peace dove
penguin:emperor penguin
bird:songbird|sparrow|crow|robin|bluebird|seagull|gull|swallow|raven|hummingbird|finch|cardinal|chickadee|crane bird
eagle:hawk|falcon|bald eagle|osprey|vulture
parrot:macaw|parakeet|toucan
honeybee:bee|bumblebee|bumble bee|wasp
lady-beetle:ladybug|ladybird
butterfly:moth|monarch butterfly
bug:insect|caterpillar
microbe:bacteria|virus|germ
evergreen-tree:pine|pine tree|fir|spruce|conifer
deciduous-tree:tree|oak|oak tree|willow|maple tree|birch|elm
palm-tree:palm|coconut tree
seedling:sprout|sapling
potted-plant:plant|houseplant|plant pot|fern|bonsai
sunflower:flower|daisy|wildflower|flowers
rose:red rose
four-leaf-clover:clover
maple-leaf:leaf
mushroom:toadstool|fungus|mushrooms|shroom
cherry-blossom:sakura tree|cherry tree
sheaf-of-rice:wheat|grain
red-apple:apple|fruit
watermelon:water melon
tangerine:mandarin|orange fruit|an orange|clementine
kiwi-fruit:kiwi
ear-of-corn:corn|maize
cherries:cherry
blueberries:berry|blueberry
grapes:grape
ginger-root:ginger
cheese-wedge:cheese|cheddar|swiss cheese
bell-pepper:pepper
hot-pepper:chilli|chili|chili pepper
green-salad:salad
garlic:garlic clove
peanuts:peanut
cooked-rice:rice
croissant:pastry
baguette-bread:baguette
meat-on-bone:meat
cut-of-meat:steak|beef
bowl-with-spoon:bowl|cereal
pot-of-food:soup|pot|stew
steaming-bowl:noodles|ramen|pho|udon
spaghetti:pasta
cooking:pan|fried egg
hamburger:burger|cheeseburger|beef burger
pizza:pizza slice|pepperoni pizza|slice of pizza
french-fries:fries|chips
doughnut:donut|doughnuts|donuts
birthday-cake:cake|birthday
chocolate-bar:chocolate
hot-beverage:coffee|coffee cup|cup|mug|coffee mug|cup of coffee|espresso|latte|cappuccino|hot chocolate|hot cocoa
teacup-without-handle:tea|green tea|teacup|cup of tea
beer-mug:beer|pint|ale
wine-glass:wine|glass of wine|red wine
glass-of-milk:milk
bottle-with-popping-cork:champagne|bottle
cocktail-glass:cocktail|martini
cup-with-straw:soda|drink|soda pop
kitchen-knife:knife|chef knife
fork-and-knife:fork|cutlery|dinner
"""
aliases+="""
automobile:car|auto|vehicle|sedan|hatchback|coupe|supercar|electric car|tesla|jeep|convertible
racing-car:racecar|race car|sports car|ferrari|lamborghini|porsche|formula one|f1|racer
pickup-truck:pickup|truck|monster truck
sport-utility-vehicle:suv|offroad|van
articulated-lorry:lorry|semi|semi truck
minibus:minivan|camper|campervan
fire-engine:firetruck|fire truck
taxi:cab
police-car:police cruiser|cop car
bicycle:bike|cycle|mountain bike
motorcycle:motorbike|motor bike
motor-scooter:scooter|moped
locomotive:steam train|steam engine
metro:subway train
ferry:boat|ferryboat
sailboat:yacht|sail boat|sailing boat|sail ship
motor-boat:speed boat|motorboat
ship:pirate ship|cruise ship|ocean liner|warship
canoe:kayak|rowboat
airplane:plane|aeroplane|jet|aircraft|airliner|jumbo jet|fighter jet|jet plane
helicopter:chopper
rocket:spaceship|space ship|rockets|spaceshuttle|shuttle|rocket ship|starship|spacecraft|space shuttle|missile
flying-saucer:ufo|saucer|alien ship|flying disc spaceship
ringed-planet:planet|saturn|jupiter|neptune|uranus|pluto|exoplanet
globe-showing-americas:earth|globe|world|planet earth|earth from space
satellite-antenna:satellite dish|antenna
glowing-star:star|starfish
comet:meteor|asteroid
house:home|building|bungalow|cottage|mansion|villa|apartment
hut:shack|hut
tokyo-tower:tower|radio tower|eiffel tower
japanese-castle:pagoda
church:cathedral|chapel
circus-tent:circus
tent:tent
rock:boulder|stone|pebble
fire:flame|flames|fireball|campfire
umbrella:parasol
alarm-clock:clock
hourglass-not-done:hourglass
wood:log|timber
droplet:drop|water drop
sign-of-the-horns:rock on
person:human|somebody|someone|guy|a person
man:gentleman|dad|father|husband|men|male
woman:lady|mom|mother|wife|women|female
boy:kid|son
girl:daughter
child:children|toddler
people-hugging:couple|people|family|friends
detective:spy|sherlock
astronaut:cosmonaut|space man|spaceman|space explorer
scientist:chemist|physicist
health-worker:doctor|nurse|medic|surgeon
cook:chef|baker
police-officer:cop|policeman
technologist:programmer|coder|hacker|developer|engineer
construction-worker:builder
teacher:professor
person-mage:wizard|mage|sorcerer|warlock|magician|wizard hat
woman-mage:witch|sorceress
person-elf:elf|elves
person-fairy:fairy|pixie
person-genie:genie|djinn
person-merpeople:mermaid|merman
person-vampire:vampire|dracula
person-zombie:zombie|undead
person-superhero:hero|superhero
person-supervillain:villain|supervillain
person-surfing:surfer
person-running:runner|jogger
person-biking:cyclist
person-swimming:swimmer
woman-dancing:dancer|ballerina
old-man:grandfather|grandpa
old-woman:grandmother|grandma
guard:knight|soldier|warrior|royal guard
ninja:samurai|assassin
pirate-flag:pirate
robot:bot|android|mech|mecha|ai robot|cyborg|droid|robotic
alien:extraterrestrial|martian
alien-monster:monster|beast|space invader
ghost:phantom|spirit
goblin:demon
ogre:orc
skull:skeleton|dead skull
cowboy-hat-face:cowboy
clown-face:clown
red-heart:heart|love
smiling-face:smiley|happy face|smile|smiley face|emoji
crying-face:sad face
face-with-tears-of-joy:laughing face
grinning-face:happy emoji
eye:eyeball
raised-hand:hand
raised-fist:fist
mechanical-arm:robot arm
bone:skeleton bone
artist-palette:palette|paint
video-game:controller|gamepad|gaming controller|video game controller|console|game console
game-die:dice
soccer-ball:ball|soccer|football
pool-8-ball:billiard ball|pool ball
tennis:tennis ball
baseball:baseball bat
wrapped-gift:gift|present|gift box
t-shirt:shirt|tshirt|tee
billed-cap:cap|baseball cap
top-hat:hat
running-shoe:shoe|sneaker|shoes|trainers
hiking-boot:boot|boots
handbag:bag
guitar:electric guitar|acoustic guitar|bass guitar
musical-keyboard:piano|synth|synthesizer
musical-notes:music|song
microphone:mic
headphone:headphones|earbuds|headset
speaker-high-volume:speaker
saxophone:sax
television:tv|monitor
desktop-computer:computer|pc|desktop|workstation|computer screen
laptop:notebook computer|macbook
mobile-phone:phone|iphone|smartphone|cellphone|cell phone
computer-mouse:pc mouse
light-bulb:bulb|lamp|lightbulb
electric-plug:plug
floppy-disk:floppy
optical-disk:cd|disc
movie-camera:film camera
magnifying-glass-tilted-left:magnifying glass|magnifier
camera:camera lens|photographic camera
goggles:glasses goggles
gem-stone:diamond|gem|crystal|ruby|emerald|jewel|sapphire
crossed-swords:sword|swords|blade|katana
bow-and-arrow:bow|arrow
dagger:short sword
pick:pickaxe
axe:ax|hatchet
hammer-and-wrench:tools
carpentry-saw:saw
gear:cog|cogwheel
ladder:ladder
red-paper-lantern:lantern
couch-and-lamp:sofa|couch|loveseat
locked:lock|padlock
open-book:book|novel
envelope:letter|mail
package:box|parcel|cardboard box
toilet:toilet
dollar-banknote:dollar|cash
money-bag:money|gold bag|treasure
yin-yang:yin yang
atom-symbol:atom
rainbow-flag:pride flag
"""
unknown=[]
for line in aliases.strip().splitlines():
    if not line:continue
    k,v=line.split(':')
    if k not in names:unknown.append(k);continue
    put('o'+str(names.index(k)),v)
# Related nouns derived from WordNet 3.0. Use the commonest sense only.
# Traverse upward from each noun. Skip senses outside concrete categories.
z=ZipFile(data/'wordnet.zip')
(data/'WordNet-LICENSE.txt').write_bytes(z.read('wordnet/LICENSE'))
term={}
syn={}
wn={}
for row in z.read('wordnet/index.noun').decode().splitlines():
    if row.startswith(' '):continue
    v=row.split()
    if not re.fullmatch('[a-z]+(?:[_-][a-z]+){0,3}',v[0]):continue
    word=clean(v[0])
    term[word]=int(v[-int(v[2])])
for row in z.read('wordnet/data.noun').decode().splitlines():
    if row.startswith(' '):continue
    tok=row.split('|',1)[0].split()
    item,kind,num=int(tok[0]),int(tok[1]),int(tok[3],16)
    n=4+2*num
    syn[item]=[clean(tok[i]) for i in range(4,n,2)]
    wn[item]=(kind,[int(tok[k+1]) for k in range(n+1,n+1+4*int(tok[n]),4) if tok[k]=='@'])
blocked=set('''a an on the picture image art style photo render draw make create generate show design looks scene background foreground pixel portrait panorama illustration icon drawing video poster wallpaper watercolor painting animation with without beside behind above near by from under below standing sitting tiny flying walking next inside outside in at over to of or and are is coming my his her your their it there all me any some no as far left right top bottom color white black green orange yellow blue red light dark look like old little young beautiful cute cool sunny bright clear dramatic big small giant huge enormous massive tall large wide long short side looking just bright nice amazing epic pretty middle center front empty full background around simple huge flying running walking jumping playing riding driving standing through among high low holding carrying wearing standing floating sea day night place ground land park water time road town village city space mountain forest lake river garden air cherry sky cloudy rainy stormy realistic fantasy surreal landscape scenery field ground sun moon stars sunrise sunset dawn dusk fire rain fog snow summer spring winter autumn flash table open close happy sad storm light shade star neon body wing face flesh pink purple red brown blue grey gold one two three four five single double triple several many pair group picture background along giant number line point object stuff things detail detail fine highly quality ultra scene left center there please can would want love our old pure id seed print silhouette colorful black white meanwhile beyond displays mighty mist shade field view looking made out up down that this thing wide just beautiful is into other than still life lens full hd dramatic grey detail fantasy surreal focus metal yellow day catlike mythical another company surface reflection ground small oak green lovely ocean deep milky way set real show vintage retro futuristic graphic scene distant free much cinematic ultra digital realism painting textured ground lens tilt aspect product view beautiful now partly around other spring fall wild beside snowy water waterfall photo shot drawing aerial animal waves soft bear looking bright tropical works detail close high atmospheric under surrounded golden reflecting majestic sea dawn desert snow red studio pastel pink lime country drift morning background framing heading road magic wide drawn digital highly view wings face head speed city dining rocks wild clear warm simple inside ground scene object surrounding edge horizon sunset day around like lit starry blue shining boy woman sky lake distance underwater hill fantasy isometric center background man fall art space astronaut raining yes sample amazing ultra ocean abstract jungle frame shade object object world detailed scene room piece cloudy friendly hill focus ground field town scene stars glowing letter pink gold picture somebody ink spread galaxy tree road snow forest flower different flowers grass path all though and through garden robot night spring castle beach looking sky stars nice view giant lovely hide light and if when huge day time four left show painting bright vivid peace feeling'''.split())
# Never claim that a function word names a visual object.
blocked.update('''against above below along throughout standing sitting sunlit meanwhile sunset sign view light background place photography simple parent bit over black body edge staring picture running not unknown close sparkling half under real drawn art pose modeling horizon near against together dramatic space word extremely tall purple modern ground photorealistic vibrant very small about other wide round complete low over like wings background afternoon flying scene scene anime neon style left things looking huge floating no sky turn side wish generate children boy girl'''.split())
roots={}
valid={5,6,13,17,20,25,27}
for w,(target,_) in book.items():
    if w not in term or w in blocked or len(w)<3:continue
    node=term[w]
    if wn[node][0] not in valid:continue
    if w in ['object','animal','building','body','plant','home','food','game','power','wear','work','meal','line','hand','instrument','bar','drink','vehicle','dish','point','board','gift','weapon','cover','writing','club','field','screen','music','ship','thought','food','person','time','tool','doggy','computer screen']:continue
    roots[node]=target
related=0
for word,start in term.items():
    if word in book or word in blocked or len(word)<4 or len(word)>35 or word.split()[0] in ['a','the','an','in','on','at','of']:continue
    if wn[start][0] not in valid:continue
    layer=[start]
    for depth in range(7):
        got=next((roots[id] for id in layer if id in roots),None)
        if got:
            if depth>0 and word in ['picture','painting','photo','drawing','water','landscape','atmosphere','model','scenery','shadow','coast']:break
            add(word,got,1 if depth==0 else 2)
            related+=1;break
        layer=[j for i in layer for j in wn[i][1] if j in wn]
        if not layer:break

# Production vocabulary. Each key is an independent in-font register.
settings="""
mountains:mountain|mountains|alps|alpine|summit|peak|peaks|mount fuji|himalayas|everest|sierra|snow capped mountains|rockies|mountaintop|hills|hillside|mountain range|mountainside|valley|mountain lake|cliff|cliffs|landscape|scenery|fjord
city:city|metropolis|skyscraper|skyscrapers|skyline|downtown|cityscape|city lights|manhattan|new york|new york city|urban|tokyo|san francisco|london|chicago|los angeles|hong kong|megacity|paris|seattle|buildings|cyber city|future city|futuristic city
castle:castle|fort|fortress|keep|kingdom|palace|fairytale|fairy tale castle|medieval|citadel|fantasy castle|hogwarts|castle ruins
islands:archipelago|island|islands|island chain|floating islands|tropical islands|sea stacks
desert:desert|dunes|sahara|dune|sand|sand dunes|wasteland|desert landscape|dusty desert|badlands|arizona
forest:forest|pine forest|woods|woodland|woodlands|grove|pine trees|pines|trees|evergreens|wilderness|enchanted forest|redwoods|dark forest|wood|autumn forest|forest clearing
beach:beach|coast|coastline|tropical|seashore|hawaii|bali|shore|seaside|sand beach|palm trees|sandy beach|beaches|shoreline|surf|tropical beach
ocean:ocean|sea|seas|oceans|water|waves|bay|ocean waves|atlantic|pacific|ocean view|open water|seascape|lake water
meadow:meadow|grass|grassy|prairie|fields|field|hillside meadow|grasslands|field of flowers|green field|green hills|countryside|wildflowers|clearing|spring|flower field|field of sunflowers|flower meadow
snow:winter landscape|winter wonderland|snowy mountain|snowy mountains|snowy forest|snowfield|tundra|arctic|antarctica|frozen lake|glacier|iceland|north pole|snow forest|ski slope|snowy field|iceberg
space:space|outer space|deep space|universe|cosmos|galaxy|milky way|galaxies|solar system|starfield|nebula|orbit|starry sky|asteroids|asteroid belt|planets|planetarium
moon:moon|lunar|moon surface|surface of the moon|moon landing|moonbase|lunar landscape|the moon
mars:mars|martian landscape|red planet|another planet|alien planet|martian surface|surface of mars
underwater:underwater|under water|undersea|deep sea|deep ocean|under the sea|under the ocean|sea floor|ocean floor|reef|coral reef|aquarium|underwater scene|seabed|atlantis
jungle:jungle|rainforest|rain forest|amazon|tropical forest|tropical jungle|tropical rainforest|amazon rainforest|bamboo forest
volcano:volcano|volcanic|lava|eruption|erupting volcano|magma|hell|lava field|lava lake|inferno
canyon:canyon|canyons|grand canyon|mesa|gorge|wild west|westerns|rock formations|rocky desert|red rocks|ravine
cave:cave|cavern|caves|grotto|mine|underground|dungeon|tunnel|cave entrance|crystal cave
lake:lake|lakeside|river|pond|stream|lakefront|loch|riverbank|creek|reservoir|calm water|river side
swamp:swamp|swampland|marsh|bayou|bog|wetlands|mangrove|marshes
park:park|playground|central park|backyard|yard|lawn|picnic|public park|dog park|city park
garden:garden|flower garden|flower fields|orchard|rose garden|botanical garden|gardens|flowerbed|floral garden
village:village|town|neighborhood|neighbourhood|suburb|suburbs|houses|hamlet|countryside village|small town|old town
farm:farm|ranch|farmland|barn|farmhouse|farms|pasture|rural|cornfield|wheat field|vineyard|windmill
road:road|highway|freeway|motorway|roadway|route|path|route 66|race track|racetrack|road trip|asphalt|traffic
temple:temple|shrine|kyoto|japan|japanese|chinese temple|japanese temple|monastery|torii|ancient japan
ruins:ruins|greece|rome|roman|ancient|acropolis|parthenon|roman ruins|greek ruins|colosseum|columns
pyramids:pyramids|pyramid|giza|egypt|egyptian|cairo|egyptian pyramids|sphinx
bridge:bridge|golden gate|golden gate bridge|suspension bridge|viaduct|brooklyn bridge
harbor:harbor|harbour|port|seaport|dock|pier|lighthouse|marina|fishing village|docks|waterfront
cabin:log cabin|cabin|chalet|mountain cabin|forest cabin|log house|cottage in the woods
camp:campsite|camp|camping|campground|campsite in the woods|summer camp
waterfall:waterfall|waterfalls|niagara|niagara falls|cascade|falls|rapids
savanna:savanna|savannah|safari|africa|african savanna|african plains|serengeti|plains|grassland
graveyard:graveyard|cemetery|grave|haunted|halloween|haunted house|haunted forest|spooky|horror|burial ground
room:room|living room|bedroom|lounge|interior|indoors|indoor|studio apartment|apartment interior|office|hotel room|at home|inside a house|inside the house|on a table|on the table|sitting room
kitchen:kitchen|kitchen table|countertop|counter|kitchen counter|dining room|on a plate|on a kitchen counter|on a wooden table|dinner table
library:library|bookstore|bookshop|bookshelf|desk|study|shelves|on a desk|reading room
lab:laboratory|lab|science lab|science fiction laboratory|computer lab|research lab|hospital room|spaceship interior
stage:stage|theatre|theater|concert|opera|performance|festival|dance floor|club|party|music festival|concert hall|disco
street:street|alley|alleyway|sidewalk|avenue|city street|city streets|streets|main street|town square|urban street|boulevard|tokyo street|neon city street
cafe:cafe|restaurant|coffee shop|bistro|bakery|bar|pub|diner|pizza shop|coffeehouse|shop|market|store|food truck|cafe table
school:school|classroom|lecture hall|schoolhouse|college|university|high school
factory:factory|industrial|factory floor|power plant|warehouse|construction site|workshop
airport:airport|airfield|runway|airport runway|hangar|landing strip
station:station|subway|train station|railway|railroad|railway station|subway station|tracks|train tracks|train platform
stadium:stadium|arena|baseball field|soccer field|football field|sports field|basketball court|tennis court|track|ballpark
sky:sky|skies|above the clouds|in the clouds|clouds|in the air|air|heaven|blue sky|cloudscape|sky above
"""
illumination="""
sunset:sunset|sun set|sunsetting|sundown|golden hour|setting sun|orange sky|evening sun|at sundown|sunsets
night:night|nighttime|night time|midnight|at night|moonlight|moonlit|dark|darkness|moonlit night|full moon|crescent moon|in moonlight|night sky|blue hour|late at night|moon light
sunrise:sunrise|sun rise|morning|sun up|dawn|early morning|daybreak|pastel|rising sun|morning light|sunlit morning|first light
aurora:aurora|northern lights|aurora borealis|auroras|auroral|southern lights|green sky
eclipse:eclipse|solar eclipse|blood moon|red moon|lunar eclipse|red sky
twilight:dusk|evening|twilight|pink sky|cotton candy sky|magic hour|pink sunset
day:daytime|day|noon|sunlight|sunny|afternoon|bright|sun|daylight|clear|sunlit|summer|sunshine|midday|sunny day
neon:neon|cyberpunk|synthwave|vaporwave|futuristic|retrowave|outrun|electric|neon lights|neon city|sci fi|scifi|neon pink sky
cosmic:cosmic|galactic|interstellar|starry night|starlight|celestial
underwater:ocean light|undersea light
fire:fiery|burning|apocalyptic|flaming|blazing|on fire
winter:winter|icy|frosty|frozen|cold|wintertime
violet:purple sky|violet sky|fantasy|dreamy|magic|magical|enchanted|mystical|mystic|ethereal|surreal
overcast:grey sky|gray sky|overcast|cloudy|moody|gloomy|dark clouds
"""
effects="""
rain:rain|rainy|raining|raindrops|downpour|heavy rain|drizzle|pouring rain|rainstorm
snow:snow|snowing|snowy|snowfall|blizzard|snowflakes|falling snow|snowstorm
storm:storm|stormy|thunderstorm|thunder|lightning|lightning storm|thunder and lightning|hurricane
fog:fog|foggy|mist|misty|hazy|haze|smoke|smoky|cloud of mist
stars:stars|starry|star filled|sparkling|starry skies|shooting stars|meteor shower|glitter|sparkles
hearts:hearts|valentines|romantic|valentine|love hearts|heart rain
rainbow:rainbow|rainbows|rainbow sky|prismatic|multicolored
leaves:leaves|falling leaves|autumn|autumn leaves|fall|autumnal
bubbles:bubbles|bubbly|bubble|air bubbles
sparks:sparks|embers|fireflies|firefly|glowing embers|fire sparks
petals:petals|rose petals|sakura|cherry blossoms|cherry blossom petals|falling petals|blossoms
fireworks:fireworks|firework|firecrackers|celebration|new year|new years eve
"""
paints="""
red:red|crimson|scarlet|ruby red|maroon|burgundy|cherry red
orange:orange|ginger|tangerine colored|amber
yellow:yellow|lemon yellow|canary yellow
green:green|emerald green|lime green|mint green|teal|lime colored
blue:blue|navy|navy blue|cobalt|royal blue|indigo
purple:purple|violet|lilac|lavender|plum
pink:pink|rose colored|magenta|hot pink|fuchsia
black:black|jet black|charcoal
white:white|silver|gray|grey|cream|ivory|snow white
cyan:cyan|turquoise|aqua|light blue|sky blue|mint
brown:brown|tan|beige|chestnut colored
gold:gold|golden|shiny gold
"""
def registers(text,labels,prefix):
    for spec in text.strip().splitlines():
        name,strings=spec.split(':')
        put(prefix+str(labels.index(name)),strings)
registers(settings,scenes,'s')
registers(illumination,lights,'l')
registers(effects,weathers,'w')
registers(paints,colors,'c')
for scene in scenes:add(scene,'s'+str(scenes.index(scene)),0,True)
for w in ['night sky','nighttime sky','moonlit sky','moonlit night','night scene']:add(w,'l1',0,True)
for w in ['a view','a picture','piece','photo','shot','lens','body','ground','floor','distance','image','portrait','view','photograph','drawing','illustration','foreground','background','frame','mr','ultra','display','fine','silhouette','seed','one','orange fruit tree','in a','an orange','landscape','watercolor','picture','table','sitting','tropical','flying','standing','head','it','air','blue sky','black cat','white flower','red rose','red fox','green dragon','big dragon','flying dragon','red apple','blue whale','black dog','pink sky','green hills','light','an ancient','neon city','autumn forest','snowy forest','snowy mountains','dark forest','sky above','pink sunset','magical forest','purple mountains','the','on','in','to','into','with','behind','front','and','draw','a','next','way','smiling','group','from','of','for','painting','holding','nearby','close','at','show','want','side','flower field of','dream','line','water color','head','wave','please','next to','same','top','sunset sky','sci fi city','wings','nature','doggy lamb','cloudy night','standing in','by','scene','sport','wearing','year','house cat','orange sky','green field','blue bird','blue planet','silver fox','red planet','simple','high','low','far','speed','hand drawn','framed','view of','land','grass field','while','lightning sky','gold fish','soft','just','stuff','over','fun','play','surrounded','rainy night','right','left','playing','riding','sitting on','running','set','detailed','oil','very','landscape painting','old','looking','piece of','head on','front view','spirit of','those','these','light show','thing','animal','beautiful','next to a','piece of art','all','nature','like','and a','word','household','background of','top of','over the','full','small']:
    book.pop(w,None)
for k,w in [('fish','seahorse|ocean sunfish'),('cat','siamese|maine coon|persian cat|ragdoll|bengal cat|sphynx|tabby cat'),('tangerine','orange fruit'),('chair','stool'),('flying-saucer','space station|star cruiser'),('bed','mattress'),('satellite','space satellite'),('person-mage','druid|necromancer'),('japanese-castle','pagoda'),('snail','slug'),('frog','toad'),('dog','dalmatian|border collie|mutt|labradoodle|labrador retriever'),('whale','whale shark'),('balloon','hot air balloon'),('airplane','biplane'),('potted-plant','bush|shrub')]:
    put('o'+str(names.index(k)),w,1,True)
for i,arr in enumerate(['two|pair of|a pair of|couple of|2','three|trio of|a trio of|3']):put('q'+str(i),arr)
for i,arr in enumerate(['left|left side|on the left','right|right side|on the right','center|centre|middle','flying|floating|hovering|soaring|up high|in flight|in the air','grounded|on the ground|on land|sitting|standing']):put('p'+str(i),arr)
for i,arr in enumerate(['tiny|small|little|miniature|mini|miniatic','giant|big|huge|enormous|large|massive|gigantic|close up']):put('z'+str(i),arr)
# Inflection uses the exception tables as well as standard English suffixes.
irregular={}
for line in z.read('wordnet/noun.exc').decode().splitlines():
    plural,*singular=line.split()
    if singular:irregular.setdefault(clean(singular[0]),clean(plural))
def plural(w):
    if w in irregular:return irregular[w]
    if w.endswith(('x','ss','ch','sh','z')):return w+'es'
    if w.endswith('y') and w[-2] not in 'aeiou':return w[:-1]+'ies'
    if not w.endswith(('s','ed','ing','ly','ous','air','fish','man','ese')):return w+'s'
for w,(key,rank) in list(book.items()):
    if key[:1]!='o' or len(w)>26 or w[-1].isdigit() or len(w)<3:continue
    f=plural(w)
    if f and f not in blocked:add(f,key,rank)
for w in ['trees','flowers','waves','stars','snowflakes','clouds','planets','buildings','pyramids','fireworks','rocks','lightning']:
    if w in book:continue
    if w[:-1] in book:book[w]=book[w[:-1]]
# A few particularly frequent two-part descriptions should remain composable.
for word in ['flying saucer in space','sky blue sky','next to','forest green','sea green','black cat','grey wolf','great white','blue jay','green apple','green dragon','red fox','red heart','violet flower','purple flower','blue bird','dark blue','red wine','white wolf','black bird','black bear','brown bear','blue whale','yellow bird','yellow flower','snowy owl','dark night','northern lights sky','forest floor','pine forest at night','golden retriever dog']:
    book.pop(word,None)
# Always let a direct modifier plus a direct object beat a rare compound sense.
# For example WordNet lists "blue cat" as a catfish, a poor default for art.
for w,(key,rank) in list(book.items()):
    parts=w.split()
    if len(parts)<2 or rank==0:continue
    direct=[book[x][0][0] if x in book and book[x][1]==0 else None for x in parts]
    if direct[0] in ('p','c','z','q','s','w','l') or (direct[0]=='o' and 'o' in direct[1:]):
        del book[w]
put('s0','landscape|hill|hills|nature')
put('o'+str(names.index('tangerine')),'orange fruit')
put('o'+str(names.index('fish')),'seahorse')
for w in ['heart','cat','fox','bear','dog','wolf','rabbit','tiger','robot','elephant','mouse','horse','dragon','lion','bird','butterfly']:
    if w not in book:continue
    for color in colors:
        book.pop(color+' '+w,None)
def serialize():
    info=dict(objects=objects,scenes=scenes,lights=lights,weathers=weathers,colors=colors,words=book)
    (out/'vocab.json').write_text(json.dumps(info,separators=(',',':'),sort_keys=True),encoding='utf-8')
    print('Shapes',len(objects),'keys',len(book),'unknown',unknown,'quality',Counter(v[1] for v in book.values()))
    print('Counts by concept',Counter(v[0][0] for v in book.values()))
if __name__=='__main__':serialize()
