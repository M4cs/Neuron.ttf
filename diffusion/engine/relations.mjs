import {movementAliases,movementOverrides} from './movement.mjs'
import {inflect} from './verbs.mjs'
import {bindStudio} from './studio.mjs'
import {actionRules} from './actions.mjs'
import {idioms} from './idioms.mjs'
import {nest} from './nested.mjs'
import {ensembles} from './ensembles.mjs'
import {accessories,layered} from './accessories.mjs'
import {quartets} from './quartets.mjs'
// [horizontal center / width, vertical center / height, feature scale,
// orientation] in thousandths. These maps address the learned filters.
// None of them encode object boundaries or candidate output pixels.
const slot=(x,y,scale,flip=1)=>[x,y,scale,flip]
const layout=(name,a,b,words='',setting=null,firstInFront=false)=>({
 name,a,b,phrases:words?words.split('|'):[],setting,firstInFront
})
const vehicleMap={
 'convertible':'convertible','classic-car':'convertible','electric-car':'convertible','muscle-car':'convertible',
 'station-wagon':'convertible','hatchback':'convertible','sports-car':'open-racer','rally-car':'open-racer',
 'taxi':'convertible','van':'open-truck','tractor':'open-tractor','tank':'open-tank','sled':'open-sled',
 'shopping-cart':'open-cart','rowboat':'open-rowboat','canoe':'open-rowboat','fighter-jet':'open-biplane',
 'seaplane':'open-biplane','fishing-boat':'open-motorboat','ship':'open-motorboat','boat':'open-motorboat',
 'automobile':'convertible','oncoming-automobile':'convertible','sport-utility-vehicle':'convertible',
 'racing-car':'open-racer','motorcycle':'open-motorcycle','motor-scooter':'open-motorcycle',
 'pickup-truck':'open-truck','articulated-lorry':'open-truck','delivery-truck':'open-truck',
 'motor-boat':'open-motorboat','speedboat':'open-motorboat','sailboat':'open-motorboat',
 'airplane':'open-biplane','small-airplane':'open-biplane','biplane':'open-biplane',
 'space-shuttle':'open-spaceship','action-flying-saucer':'action-flying-saucer','flying-saucer':'action-flying-saucer','rocket':'open-spaceship','spaceship':'open-spaceship'
}
export function grammar(spec,words,atlas){
 const rules=[
    layout('solo',slot(500,500,1000),null),
    layout('beside',slot(250,500,750),slot(750,500,750),'beside|next to|alongside|near|to the left of|to the left of a|standing beside|and a second'),
    layout('driving',slot(546,337,562),slot(500,644,1410),'driving|drive|drives|driven|who drives|who is driving|that is driving|is driving|drivin a|driving a little|driving the|to drive|steering|steers|drivin|driving an|driving his|driving her|driving its|racing down the street in|behind the wheel of|at the steering wheel of|behind the wheel in|going fast in|in the drivers seat of|drifting|racing in|speeding in|cruising in|rolling in|driving around in|driving around|traveling in|travelling in|road tripping in','highway'),
    layout('riding',slot(506,325,565),slot(500,663,778),'riding|rides|ride|riding on|who rides|sailing on|riding atop|riding on top of|mounted on|mounting|astride|straddling|saddled on|surfing on','meadow'),
    layout('wearing',slot(502,608,814),slot(500,231,529),'wearing|wears|wear|sporting|rocking|who wears|with a pair of|dressed in|donning|with a hat shaped like|with a tiny hat shaped like|wearing a tiny|topped with|with a crown shaped like'),
    layout('holding',slot(444,474,909),slot(639,645,438),'holding|hold|holds|gripping|with|carrying in its arms|carrying|showing off|hugging|cuddling|wielding|grasping|presenting|cradling|using|with a little|with a small|playing|playing a|operating'),
    layout('inside',slot(500,345,572),slot(500,663,735),'inside|in|within|inside of|sitting inside|sitting in|riding in|peeking out of|hiding inside|popping out of|coming out of|emerging from|hiding in|out of|standing in'),
    layout('on',slot(500,280,511),slot(500,716,578),'on|on top of|atop|sitting on top of|sitting on|stands on|standing on|balancing on|perched on|perching on|on a giant|on the back of|resting on|sleeps on|sleeping on|stacked on',null,true),
    layout('under',slot(500,716,578),slot(500,280,511),'beneath|under|underneath|below|holding up|carrying on its head|supporting'),
    layout('over',slot(500,258,472),slot(510,752,478),'above|over|flying over|flying above|hovering over|floating over|floating above|soaring above|soaring over|looking down on|jumping over|leaping over|suspended over|hanging over|falling onto','sky'),
    layout('behind',slot(584,393,742),slot(394,623,778),'behind|standing behind|peeking from behind|hidden behind|hiding behind|looking out from behind'),
    layout('in front',slot(394,623,778),slot(584,393,742),'in front of|standing in front of|before|blocking|in the foreground of',null,true),
    layout('eating',slot(500,415,868),slot(474,733,342),'eating|eats|eat|devouring|biting|chewing on|licking|sipping|drinking|drinks|enjoying|about to eat|taking a bite of|tasting|sharing|feeding on','kitchen'),
    layout('chasing',slot(747,509,776),slot(225,579,540),'chasing|chases|following|following a|running after|chasing after|after|pursuing|hunting|running towards|running toward|approaching|catching|reaching for','park'),
    layout('facing',slot(248,505,736,-1),slot(752,505,736),'facing|facing off against|looking at|staring at|meets|meeting|fighting|battling|versus|vs|greeting|opposite|talking to|talking with|kissing|dueling|racing|racing against|watching|seeing|toasting|admiring'),
    layout('right of',slot(750,500,750),slot(250,500,750),'to the right of|right of|on the right of|east of'),
    layout('carrying above',slot(500,302,595),slot(512,697,425),'carrying below|lifting off with|dropping|lifting|dangling|towing'),
    layout('piloting',slot(546,337,562),slot(500,644,1410),'flying|piloting|pilots|operating the controls of|aboard|on board|captaining|sailing|in the cockpit of|at the wheel of|sailing in','sky'),
    layout('glasses',slot(500,500,1000),slot(500,406,787)),
    layout('large behind',slot(264,605,599),slot(666,473,921),'beside a huge|beside a giant|next to a giant|next to a huge|in the shadow of'),
    layout('little companion',slot(332,480,923),slot(793,642,414),'next to a tiny|next to a little|beside a little|beside a tiny|and a tiny|and a little|and a small|with its baby'),
 ]
 rules.push(
    layout('sailing',slot(535,337,575),slot(500,635,1400),'sails|rowing|rows|paddling|paddles|skippering|navigating|at the helm of','ocean'),
    layout('skating',slot(488,424,709),slot(505,769,937),'skating on|skateboarding on|balancing atop|doing tricks on','park',true),
    layout('surfing',slot(500,379,689),slot(489,737,1234),'surfing|surfs on|shredding on|catching waves on','ocean',true),
    layout('gliding',slot(500,643,492),slot(500,468,1263),'gliding with','sky',true),
    layout('scooting',slot(527,492,594),slot(481,605,861),'scooting on','street',true),
    layout('sitting',slot(515,328,538),slot(492,668,909),'sitting atop|sitting astride|riding a giant|riding a huge|galloping on','meadow'),
    layout('working',slot(490,355,746),slot(487,715,640),'typing on|working on|using a computer with|writing on|typing at|programming on|coding on|hacking on|working at','workshop'),
    layout('playing music',slot(484,433,834),slot(531,658,811),'strumming|performing with|shredding|rocking out on|plucking|playing music on','concert'),
    layout('cradling',slot(423,459,838),slot(660,628,522),'nursing|snuggling|embracing|with its paws around|taking care of|carrying in arms','room'),
    layout('peek',slot(497,365,631),slot(500,707,971),'peeking over|poking out of|poking its head out of|peeking through|peeking out from|jumping out of'),
    layout('flying over',slot(523,289,587),slot(491,754,602),'flying across|soaring past|gliding over|swimming over|hovering above|floating past','sky'),
    layout('portrait',slot(500,519,935),slot(487,387,602),'in a mask shaped like|with a mask of'),
    layout('below',slot(476,713,513),slot(446,303,648),'looking up at|looking up to|under a giant|below a giant|watching a giant'),
    layout('pushing',slot(727,488,847),slot(309,618,659),'pushing|pushing a|kicking|throwing|pitching|tossing|casting|shooting|launching|throwing a|rolling|bouncing|dribbling','park'),
    layout('lying on',slot(500,445,814),slot(512,746,993),'lying on|asleep on|napping on|sleeping atop|lounging on',null,true),
    layout('headphones',slot(500,521,844),slot(500,429,913)),
    layout('ballooning',slot(501,657,273),slot(500,501,1066),'floating in|floating in a|riding inside|gliding in','sky')
 )
 rules.push({...layout('dancing together',slot(278,516,745,-1),slot(712,488,752),'dancing hand in hand with|dancing in sync with|twirling with','dancefloor'),angles:[14,-12]})
 const {tools,motion,...extra}=actionRules(spec,rules,words)
 // An outfit should not send a driver to a snowfield or a dancer home.
 for(const r of rules)if(['neckwear','dressed','on canvas','photo subject','ingredient','thought','passenger','recipient'].includes(r.name))r.setting=null
 for(const item of extra.intransitive)item.setting=rules.find(r=>r.name===item.role)?.setting??null
 for(const [i,r] of rules.entries()){
    for(const phrase of r.phrases)words[phrase]=['r'+i,0]
    if(r.setting&&!spec.scenes.includes(r.setting))r.setting='road'
 }
 inflect(rules,words)
 movementAliases(motion,rules,words)
 const aliases=(name,terms,rank=0)=>{
    const i=spec.subjects.indexOf(name)
    if(i>0)for(const word of terms.split('|'))words[word]=['o'+(i-1),rank]
 }
 aliases('toad','toad|toads|toadlet')
 aliases('bathtub','bathtub|a bathtub|bath tub|a bath tub')
 delete words['in a bathtub']
 const coast=spec.scenes.indexOf('stormcoast')
 if(coast>0)words['stormy coast']=['s'+(coast-1),0]
 aliases('convertible','cabriolet|convertible|convertible car|open top car')
 aliases('automobile','car|cars|automobile|auto|sedan|motor car')
 aliases('racing-car','race car|racing car|racecar|racer|sports car')
 aliases('pickup-truck','truck|pickup|pickup truck')
 aliases('motor-boat','motorboat|speed boat|power boat')
 aliases('automobile','motorcar|motor vehicle|sedan car|audi|bmw|lexus|mercedes|mercedes benz|honda civic|tesla|tesla car',2)
 aliases('sports-car','sports car|sports coupe|supercar|lamborghini|lambo|ferrari|porsche|bugatti',2)
 aliases('airplane','plane|airplane|aeroplane|aircraft')
 aliases('fighter-jet','jet|fighter jet|jet plane')
 aliases('motorcycle','motorbike|motor bike|motor cycle')
 aliases('bicycle','bike|bicycle|push bike|mountain bike|road bike')
 aliases('motor-boat','boat|boats|powerboat|yacht')
 aliases('open-rowboat','dinghy|rowing boat')
 aliases('shopping-cart','shopping cart|cart|trolley')
 aliases('sled','snow sled|sleigh|sledge')
 aliases('aviator-sunglasses','shades|aviators')
 aliases('top-hat','hat|hats|tophat|top hat|bowler hat')
 aliases('wizard-hat','wizard hat|witch hat|witches hat|wizards hat|pointy hat|magic hat')
 aliases('crown','crown|crowns|tiara|royal crown|princess crown|king crown')
 aliases('sunglasses','sunglasses|sun glasses|cool sunglasses')
 aliases('glasses','glasses|eyeglasses|spectacles|reading glasses')
 aliases('mirror-ball','disco ball|mirror ball')
 aliases('seedling','sprout|sapling');aliases(motion.length?'action-branch':'cherry-blossom-branch','branch|tree branch')
 aliases('articulated-lorry','semi truck');aliases('school-bus','school bus')
 aliases('office-building','tall building|building|skyscraper')
 aliases('ribbon','hair bow|bow tie ribbon');aliases('socks','sock|socks')
 const usable=Object.fromEntries(Object.entries(vehicleMap).filter(([a,b])=>spec.subjects.includes(a)&&spec.subjects.includes(b)))
 for(const k of Object.values(usable))usable[k]=k
 const byName=Object.fromEntries(rules.map(r=>[r.name,r]))
 const overrides=[],seen=new Set()
 function add(verbs,names,target,setting=null,item=null){
    const variant=item&&spec.subjects.includes(item)?item:null
    if(setting&&!spec.scenes.includes(setting))setting=null
    for(const object of names.split('|'))if(spec.subjects.includes(object)){
       for(const when of verbs.split('|')){
          if(!byName[when]||!byName[target])throw Error(when+' / '+target)
          const key=when+'-'+object
          if(seen.has(key))continue
          seen.add(key)
          overrides.push({when,object,role:target,setting,variant})
       }
    }
 }
 idioms(spec,rules,words,aliases,add)
 movementOverrides(motion,add)
 if(atlas){
    const partners=atlas.objects.filter(([n,c])=>c==='People & Body'||c==='Animals & Nature'||['robot','alien','ghost','teddy-bear','toad'].includes(n))
    add('dancing',partners.map(row=>row[0]).join('|'),'dancing together')
 }
 bindStudio(tools,add)
 add('piloting|flying free','action-wings','flying with wings','sky')
 if(motion.length)add('flying with wings','airplane|fighter-jet','piloting','sky','open-biplane')
 add('cycling|riding','action-bicycle|bicycle','sitting','park','action-bicycle')
 add('snowboarding','action-snowboard|snowboard','skating','snow','action-snowboard')
 add('on|lying on','bed|sofa|couch-and-lamp','lying on','bedroom')
 add('holding|wearing|inside','scarf|necktie|bow-tie','neckwear')
 add('holding|wearing|inside','dress|t-shirt|coat|lab-coat|safety-vest','dressed')
 add('holding|playing music','ukulele|banjo|bass-guitar|electric-guitar','playing music','concert','action-guitar')
 add('sleeping','bed','lying on','bedroom')
 add('inside|wearing','space-suit|kimono|sari','dressed')
 add('piloting','cloud','flying free','sky')
 add('running','dashing-away','running')
 add('holding','saxophone|trumpet|violin|accordion|bass-guitar','playing music','concert')
 add('jumping over|looking up|dreaming of|over|flying over','full-moon|crescent-moon|full-moon-face','jumping over',spec.scenes.includes('starrysky')?'starrysky':'space')
 for(const o of overrides)if(['full-moon','crescent-moon','full-moon-face'].includes(o.object)){
    o.role=o.when
    if(o.when==='looking up')o.setting=spec.scenes.includes('moonwood')?'moonwood':'forest'
 }
 const vehicle='inside|riding|on|driving|piloting|sailing|sitting|ballooning'
 for(const [raw,model] of Object.entries(usable)){
    const setting=({'open-motorboat':'ocean','open-rowboat':'lake','open-biplane':'sky','open-spaceship':'space','action-flying-saucer':'space',
       'open-tractor':'farm','open-tank':'badlands','open-sled':'snow','open-racer':'racetrack','open-cart':'street'})[model]
    add(vehicle,raw,['sky','space'].includes(setting)?'piloting':['ocean','lake'].includes(setting)?'sailing':'driving',setting,model)
 }
 add('wearing|holding|inside|on','glasses|sunglasses|goggles|eyeglasses|aviator-sunglasses|diving-mask','glasses')
 add('wearing|holding|inside','headphone|headphones','headphones')
 for(const k of spec.subjects)if(k==='crown'||k.endsWith('-hat')||k.endsWith('-cap')||['helmet','military-helmet'].includes(k))
     add('wearing|holding|inside',k,'wearing')
 for(const [raw,role,pose,setting] of [
    ['skateboard','skating','skateboard','street'],['longboard','skating','longboard','coastline'],
    ['surfboard','surfing','surfboard','ocean'],['snowboard','skating','snowboard','snow'],
    ['bicycle','sitting','bicycle','park'],['kick-scooter','scooting','scooter','street'],
    ['magic-carpet|carpet|rug','surfing','magic-carpet','sky'],['broom','sitting','broom','sky'],
    ['submarine','driving','submarine','underwater'],['jet-ski','driving','jet-ski','ocean'],
    ['kayak','sailing','kayak','lake'],['hang-glider','gliding','hang-glider','sky'],
    ['hot-air-balloon','ballooning','hot-air-balloon','sky'],['go-kart','driving','go-kart','racetrack'],
    ['bathtub','peek','bathtub','bathroom'],['unicorn','sitting','unicorn','enchantedforest'],
    ['dragon','sitting','dragon','sky'],['horse','sitting','horse','meadow'],
    ['sauropod|t-rex|dinosaur','sitting','dinosaur','jungle'],['whale|spouting-whale','sitting','whale','ocean'],
    ['turtle','sitting','turtle','lagoon'],['elephant','sitting','elephant','savanna'],['camel','sitting','camel','desert']
 ]){
    const dest='action-'+pose
    if(spec.subjects.includes(dest)){
       add(vehicle+'|skating|surfing|lying on',raw+'|'+dest,role,setting,dest)
    }
 }
 for(const [raw,role,pose] of [
    ['guitar|electric-guitar|acoustic-guitar','playing music','guitar'],
    ['drum|drums|drum-set','playing music','drum-kit'],
    ['piano|musical-keyboard|grand-piano','playing music','keyboard'],
    ['laptop|computer|desktop-computer','working','laptop'],
    ['arcade-machine|video-game','working','arcade-cabinet']
 ]){
    const dest='action-'+pose
    add('playing music|holding|working',raw+'|'+dest,role,null,dest)
 }
 for(const [raw,pose] of [['basket|wastebasket','basket'],['teacup-without-handle|coffee-mug|hot-beverage','teacup'],['treasure-chest','treasure-chest']])
    add('inside|peek',raw+'|action-'+pose,'peek',null,'action-'+pose)
 // Text conditioning uses a family of possible camera positions. The
 // geometry describes only the coordinate transform of a learned field.
 const accessoryLinks=overrides.filter(o=>o.when==='wearing'&&['glasses','wearing'].includes(o.role))
    .map(({object,role})=>({after:role==='wearing'?'glasses':'wearing',object,role}))
 const layouts=rules.map(({name,a,b,firstInFront,angles})=>({name,a,b,c:null,angles,order:b?(firstInFront?[0,1]:[1,0]):[0]}))
 const triples=[]
 const together=(name,a,b,c,order=[2,1,0])=>{
    const i=layouts.length
    layouts.push({name,a,b,c,order})
    return i
 }
 const three=together('three across',slot(170,500,496),slot(500,500,514),slot(830,500,496))
 const passenger=together('passenger and driver',slot(440,338,443),slot(670,337,448),slot(500,636,1435))
 const crowd=together('two riders',slot(422,262,424),slot(672,280,421),slot(500,663,864))
 const sidekick=together('two companions',slot(500,448,819),slot(152,656,423),slot(843,661,444))
 const plus=together('three friends',slot(176,561,478),slot(493,446,594),slot(825,589,456))
 const family=together('a pair up front',slot(500,388,763),slot(297,694,519),slot(683,697,498))
 const duoCaps=together('two hats',slot(250,568,724),slot(750,568,724),[[250,228,426,1],[750,228,426,1]])
 const duoShades=together('two pairs of glasses',slot(250,500,742),slot(750,500,742),[[250,432,588,1],[750,432,588,1]])
 const duoHold=together('two keepsakes',slot(250,483,731),slot(750,483,731),[[331,656,373,1],[831,656,373,1]])
 const face=slot(500,554,822),hat=slot(500,200,492),shades=slot(500,483,648)
 const both=together('hat and glasses',face,hat,shades)
 const other=together('glasses and hat',face,shades,hat)
 const interactions=new Map()
 const set=(a,b,i)=>interactions.set(a+'|'+b,i)
 const vehicles=['driving','piloting','sailing']
 const rides=[...vehicles,'riding','sitting','skating','surfing','inside','on','peek','working','eating','playing music','holding','pushing','chasing','over','behind','in front','facing','cradling']
 for(const base of rides){
    const r=byName[base],fast=vehicles.includes(base)
    set('beside',base,fast?passenger:['riding','sitting','on','skating','surfing'].includes(base)?crowd:plus)
    set(base,'beside',together(base+' with company',slot(r.a[0]*.64|0,r.a[1]*.75+110|0,r.a[2]*.75|0,r.a[3]),slot(r.b[0]*.64|0,r.b[1]*.75+110|0,r.b[2]*.75|0,r.b[3]),slot(824,505,457),r.firstInFront?[0,1,2]:[1,0,2]))
    for(const item of ['wearing','glasses','holding']){
       if(base===item)continue
       const [x,y,k]=r.a
       const center=slot(x,y,k,r.a[3])
       const jewel=item==='wearing'?slot(x,Math.round(y-k*.405),Math.round(k*.61)):
         item==='glasses'?slot(x,Math.round(y-k*.09),Math.round(k*.802)):slot(Math.round(x+k*.19),Math.round(y+k*.215),Math.round(k*.466))
       if(item==='wearing'){
          center[1]=Math.max(center[1],Math.round(k*.53))
          center[2]=Math.min(k,Math.round(center[1]*1.61))
          jewel[1]=Math.max(Math.round(center[1]-center[2]*.435),Math.round(jewel[2]*.3))
       }
       const key=item==='wearing'?'headwear':item==='glasses'?'eyewear':'an item'
       set(item,base,together(base+' with '+key,center,jewel,r.b,
           fast?[2,1,0]:r.firstInFront?[1,0,2]:[1,2,0]))
       set(base,item,together(base+' with '+key,center,r.b,jewel,
           fast?[1,2,0]:r.firstInFront?[2,0,1]:[2,1,0]))
    }
 }
 set('beside','wearing',duoCaps);set('beside','glasses',duoShades);set('beside','holding',duoHold)
 set('wearing','glasses',both);set('glasses','wearing',other)
 set('holding','holding',sidekick);set('beside','little companion',family)
 set('beside','beside',three)
 for(const [key,index] of interactions){
    const [first,second]=key.split('|')
    triples.push({first,second,name:layouts[index].name,index,setting:null})
 }
 for(const row of layouts){
    const base=row.name.split(' with ')[0]
    if(['sitting','skating','surfing','on','riding'].includes(base)){
       const type=['skating','surfing'].includes(base)?'board':'saddle'
       const support=row.c&&row.c[2]===byName[base].b[2]?2:1
       row.contact=['feet',null,null]
       if(base==='sitting'||type==='board')row.contact[support]=type
    }
 }
 accessories(spec,rules,layouts,triples)
 const four=quartets(rules,layouts,triples)
 ensembles(spec,rules,layouts,triples,four.quads)
 layered(rules,layouts,triples,four.quads)
 Object.assign(extra,nest(rules,layouts,triples,four.quads))
 return {...extra,...four,accessoryLinks,relations:rules,vehicleMap:usable,overrides,layouts,triples,defaultTriple:three}
}
export function sourceMap(w,h,box){
 if(box===null)return Array(w*h).fill(0)
 if(Array.isArray(box[0])){
    const left=sourceMap(w,h,box[0]),right=sourceMap(w,h,box[1])
    return left.map((g,j)=>j%w<w/2?g:right[j])
 }
 const [cx,cy,scale,sign]=box
 return Array.from({length:w*h},(_,i)=>{
    const x=i%w, y=Math.floor(i/w)
    const u=Math.floor(w/2+sign*((x+.5)*1000-w*cx)/scale)
    const v=Math.floor(h/2+((y+.5)*1000-h*cy)/scale)
    return u>=0&&u<w&&v>=0&&v<h?v*w+u:0
 })
}
