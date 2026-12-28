from source import *
from collections import defaultdict,Counter
OUT=HOME/'out'
OUT.mkdir(exist_ok=True)
REVIEW=[HOME/('reviewed-'+tag+'.txt') for tag in 'abc']
# Remove over-broad, trademarked, conflicting, typo and context-sensitive drafts.
drop=set('abandoned house|american buffalo|american football ball|android|assistant bot|banana fruit|baseball ball|beef|big wheel|bloom|book bag|bowl of cereal|box|bulb|bullet railway|calico|candy pop|candy sweet|carrot root|caterpillar|chess piece|chicklet|chili|chilli|chip|clarinet instrument|classical guitar|corner store|dimensional portal|dinner fork|drake|droid|eagle owl|egg plant|electric torch|fishing tackle pole|flying disk|flying fox|folded ear cat|forest mushrooms|frisbee|garden house|gas giant planet|ginger|green house|ground squirrel|half moon|hedgehog animal|herbs|home|honey|honey badger|horned toad|ice block|iced cream|insect|large ship|letter|lightning|llama animal|lobster crustacean|mail|mech|mecha|mechanical man|melon fruit|moon|motor scooter bike|movie video camera|music keyboard|navigation compass|needle|owl bird|paddle canoe|pedal bike|pepper|piano keys|piggy|planetary lander|pop corn|railway carriage|ram|red bear cat|robotic assistant|sailing ship|sakura|saloon car|scales|sea monster|sea ship|ship anchor|shirt|shut book|siamese|skate|ski|slide|soda pop|sports car|sportscar|stiletto|story book|string guitar|sub sandwich|suit case|sun behind a cloud|sweet|teddy animal|throwing disc|tin of food|toy bear|tree toad|wave|wrap burrito|writing pencil'.split("|"))
reject=set('a an the this that am as your my its on in over under above across around at to through during near next sitting holding with is are be being i you him he we she they their very and lovely good happy cute beautiful small large tiny huge big old little new cartoon the red blue orange black white pink gray gold silver green yellow purple indigo violet purple sunset city twilight daylight morning moonlight dawn mountains sun outdoors drawing image funny smiling sleepy shiny fun real flying jumping dancing singing red giant you got inner wet carpool human woman man boy girl one two three abcd background'.split())
# Explicitly classified whole color, subject, scene and function words are skipped as stand-alone forms.
def grammar(w):
    return bool(len(w)<=30 and len(w)>=2 and re.fullmatch('[a-z]+(?: [a-z]+){0,3}',w) and not w.startswith(('a ','an ','the ')) and w not in reject)
mass=set('aircraft|art|asparagus|bacon|badminton|baggage|bamboo|baseball|basil|basketball|bass|beef|bison|bowling|bread|broccoli|buffalo|bullion|butter|cabbage|candy|candyfloss|carp|cattle|celery|cereal|cheddar|cheese|chili|chilli|chocolate|cilantro|cocoa|coffee|coriander|corn|curry|custard|dango|deer|drink|eggplant|elk|fire|fondue|food|football|game|garlic|ginger|ginkgo|gold|guacamole|hibiscus|hockey|honey|hydra|ice|ivy|juice|kale|ketchup|kraken|lacrosse|lasagna|lasagne|lemonade|lettuce|lightning|luggage|mail|maize|matcha|meat|milk|moose|mustard|nigiri|noodles|oxen|paella|paper|parsley|pasta|pegasus|pepper|perch|pingpong|pop|popcorn|rain|ravioli|ribbon|rice|rosemary|sage|salad|salmon|salt|sashimi|sauce|sheep|shoes|shrimp|skis|snow|soccer|soda|softball|soup|sourdough|spacecraft|spaghetti|spinach|squid|stew|sushi|swine|tea|tempura|tennis|thread|tiramisu|toast|tortellini|trout|tuna|volleyball|water|yarn'.split("|"))
unchanged=set('aircraft|bass|bison|boar|buffalo|cacti|caribou|carp|cattle|coral|corn|cuttlefish|deer|dice|elk|fish|fruit|fungi|game|geese|goldfish|hippopotami|jellyfish|koi|leaves|lettuce|mice|moose|octopi|perch|pufferfish|reindeer|rice|salmon|scarves|sheep|shrimp|spacecraft|squid|sushi|swine|swordfish|trout|tuna|water|wolves'.split("|"))
irregular={'mouse':'mice','goose':'geese','wolf':'wolves','leaf':'leaves','ox':'oxen','calf':'calves','scarf':'scarves','loaf':'loaves','potato':'potatoes','tomato':'tomatoes','mango':'mangoes','hero':'heroes','half':'halves','knife':'knives','life':'lives','cactus':'cacti','child':'children','person':'people','die':'dice','domino':'dominoes','elf':'elves','buffalo':'buffalo','foot':'feet','tooth':'teeth','analysis':'analyses','tornado':'tornadoes','echo':'echoes','snowman':'snowmen','woman':'women','man':'men','fireman':'firemen'}
skip_plural=set('aerial tramway|american football|bacon and eggs|baggage|baguette bread|bamboo|baseball|basil|basketball|beef|boba|bok choy|bread|broccoli|bullion|butter|candy|carambola|cauliflower|chilli|chocolate|chocolate ice cream|clover|cocoa|coffee|coffee to go|corn|cotton candy|curry|europa|europa moon|field hockey|fire|french fries|grapefruit|green tea|gridiron football|gyoza|honey|honeydew|ice|ice cream|ice hockey|jackfruit|jupiter|ketchup|kiwi fruit|kiwifruit|lasagna|lasagne|latte art|lemonade|lotus|matcha|mate|mercury|milk|mint leaves|mustard|neptune|okra|orange juice|paella|pak choi|pasta|pepper|pho|ping pong|planet jupiter|planet mercury|planet neptune|planet uranus|planet venus|pluto|ramen|rice|root ginger|sage|salmon|salt|sashimi|soccer|soup|spaghetti|spinach|stew|sunny side up|sushi|t rex|table tennis|tea|toast|tuna|udon|uranus|venus|volleyball'.split("|"))
irregular.update({'sheaf':'sheaves','mosquito':'mosquitoes'})
skip_plural.update('locked|hourglass done|magnifying glass tilted left|futbol|yerba mate|sweetcorn|candy floss|catsup|computer memory|sunny side up|mercury planet|venus planet|sun behind cloud|matryoshka|shinkansen|fern leaves|computer memory|soft serve|soft serve ice cream|triple scoop ice cream|pop corn|capsicum|sweetcorn|coffee takeaway|does|doe|garden salad|ice hockey|stage monitor'.split('|'))
def plural(w):
    if w in skip_plural:return None
    if ' of ' in w or ' in ' in w or ' and ' in w or ' with ' in w or ' without ' in w or ' on ' in w:return None
    word=w.split()[-1]
    if word in mass or word in unchanged or word.endswith('fish') or len(word)<3 and word not in ('tv','ev','pc','ax','ox'):return None
    if word in irregular:p=irregular[word]
    elif word.endswith(('s','i','ae','ese','aux','ii','eeps','craft','men','fish','eindeer','eese','lves','dice','rea','shi')) and not word.endswith(('ss','bus','compass','glass','walrus','octopus')):return None
    elif word.endswith(('sh','ch','ss','x','z','bus','octopus','walrus')):p=word+'es'
    elif word.endswith('y') and word[-2] not in 'aeiou':p=word[:-1]+'ies'
    else:p=word+'s'
    return w[:-len(word)]+p if word!=p else None

def direct():
    items={};conflicts=[]
    def enter(w,i,origin,base=None):
        if w in items and items[w]['id']==i:return
        if w in items:conflicts.append((w,items[w]['id'],i,'duplicate'));return
        if origin!='approved' and (not grammar(w) or w in drop):return
        if origin!='approved' and w in old['words'] and not old['words'][w][0].startswith('o'):
            conflicts.append((w,None,old['words'][w][0],'reserved'))
            return
        if not grammar(w):raise ValueError(w)
        if w in observed and i not in observed[w]:conflicts.append((w,i,list(observed[w]),'observed'));return
        prior=candidates.get(w)
        if prior and prior[0]!=i:conflicts.append((w,i,prior[0],'prior'))
        items[w]=dict(term=w,id=i,origin=origin,base=base or w,prior=prior,observed=i in observed.get(w,()))
    for w,i in approved.items():enter(w,i,'approved')
    for f in REVIEW:
        for t in f.read_text().splitlines():
            if not t or t.startswith('#'):continue
            j,terms=t.split(' ',1)
            for w in terms.split('|'):enter(w,int(j),'reviewed')
    for w,r in list(items.items()):
        p=plural(w)
        if p:enter(p,r['id'],'plural',w)
    return items,conflicts
if __name__=='__main__':
    items,conflicts=direct()
    print(Counter(r['origin'] for r in items.values()))
    print([c for c in conflicts if c[-1]!='prior'])
    print('new plurals count',sum(1 for w,r in items.items() if r['origin']=='plural' and w not in old['words']))
