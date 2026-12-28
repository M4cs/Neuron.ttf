"""Conservative, descriptive subject tags for the 2026-12-28 catalogue snapshot.
Labels come from records only. None assert visual presence, crop quality or independent shots.
"""
import re

# First match wins. Mammal and bird name collisions are intentional.
RULES=[
('landscape','coastal prairie|coastal prarie|grass field winter|fallow csg field'),
('building','national zoo entrance'),
('track only','bobcat track'),
('flowers','flower'),
('red panda','red panda'),
('giant panda','giant panda|gant panda|panda tian tian'),
('bear','sloth bear|andean bear'),
('clouded leopard','clouded leopard'),
('lion','african lion'),
('tiger','sumatran tiger'),
('cheetah','cheetah'),
('small wild cat','fishing cat|caracal|sand cat'),
('elephant','asian elephant'),
('elephant shrew','elephant shrew'),
('rhinoceros','black rhinoceros'),
('gorilla','gorilla'),
('orangutan','orangutan|^redd$'),
('monkey','monkey|marmoset|tamarin|saki'),
('lemur','lemur'),('siamang','siamang'),
('zebra','zebra'),('wild ass','onager'),('donkey','donkey'),('horse','horse'),
('guinea pig','guinea pig'),
('porcupine','porcupine|porcupette'),
('goat','goat'),('alpaca','alpaca'),('bison','bison'),('cow',r'\bcow\b'),
('deer','deer'),('antelope','gazelle|kudu|oryx|^sitatunga$'),
('hog and antelope','hog and a sitatunga|sitatunga and red river hog'),
('hog','hog'),('sloth','sloth'),('otter','otter'),
('wallaby','wallaby'),('opossum','opossum'),
('sea lion','sea lion'),('seal','seal'),
('fox','fox'),('wolf','wolf'),('squirrel','squirrel'),
('armadillo','armadillo'),('anteater','anteater|tamandua'),('mongoose','mongoose'),
('coati','coati'),('mole rat','mole-rat'),('beaver','beaver'),
('rodent','agouti|chinchilla|cavy|prairie dog|jumping rat|norway rat|beach mouse|degu|mara'),
('other mammal','bettong|ferret|tenrec|meerkat|tree shrew|hyrax|skunk'),
('frog','frog|mantella'),('toad','toad'),
('salamander','salamander|salmander|newt'),('caecilian','caecilian'),
('turtle','tortoise|turtle|matamata'),
('snake','snake|boa|python|anaconda|cobra|viper|copperhead|cantil'),
('komodo dragon','komodo dragon'),
('lizard','lizard|crocodile monitor|water dragon|basilisk|anole|gila monster|gecko|chameleon'),
('crocodilian','gharial|alligator|crocodile|tomistoma'),
('fish','catfish|pacu|arapaima|leporinus|arowana|piranha|characin|stingray|electric eel'),
('spider','tarantula'),
('bird','sparrow|curlew|grouse|hornbill|flamingo|owl|eagle|rhea|heron|curassow|kiwi|pelican|nighthawk|raven|woodpecker|chicken|emu|kingfisher|guam rail|parrot|crane|peafowl|vulture|bustard|shrike|plover|wood duck|warbler|waterthrush|siskin|spoonbill|sunbittern|manakin')]
# Numeric image-code titles carry precise scientific names or explicitly curated keyword labels.
IDRULES=[
('giant panda','ailuropoda melanoleuca'),
('red panda','ailurus fulgens'),
('zebra','equus zebra'),('wild ass','equus hemionus onager'),
('sea lion','zalophus californianus'),('clouded leopard','neofelis nebulosa'),
('siamang','symphalangus syndactylus'),('sloth','choloepus didactylus|two-toed sloth'),('fish','gold nugget plecostomus'),
('anteater','southern tamandua'),('bird','aves')]
HERD={'red panda':'red panda','giant panda':'giant panda','bear':'other bears',
      'clouded leopard':'large wild cats','tiger':'large wild cats','lion':'large wild cats',
      'cheetah':'cheetah','elephant':'elephant','bird':'birds','landscape':'landscapes',
      'gorilla':'great apes','orangutan':'great apes',
      'snake':'reptiles','turtle':'reptiles','crocodilian':'reptiles','komodo dragon':'reptiles','lizard':'reptiles',
      'frog':'amphibians','toad':'amphibians','caecilian':'amphibians','salamander':'amphibians'}
def zoo(title,words):
    name=title.lower().strip()
    if re.match('smithsonian institution ids (404|503)',name):
        return 'unavailable','error title','unavailable'
    idOnly=name.startswith('nzp-')
    criteria=IDRULES if idOnly else RULES
    value=words.lower() if idOnly else name
    for key,pattern in criteria:
        if re.search(pattern,value):
            return key,'keyword' if idOnly else 'title',HERD.get(key,key)
    return 'unclassified','unrecognized','unclassified'
def air(typ,caption):
    candidate=typ in ('CRAFT-Aircraft','CRAFT-Rotary Wing')
    if candidate:
        if not caption.strip():sub='view unknown'
        elif re.search(r'^(?:full view of |tandem-wing aircraft|canvas and wood langley|wood and fabric bleriot|left front view of yellow monoplane|all-wood construction biplane|cloth, wood, and metal ecker flying boat)',caption.lower()):
            sub='whole-view candidate'
        else:sub='detail or partial'
        return sub,'type and caption','aircraft'
    if typ=='MODELS-Aircraft':return 'aircraft model','object type','models'
    if typ in ('SPACECRAFT-Uncrewed','SPACECRAFT-Crewed'):
        return typ.lower(),'object type','spacecraft'
    return typ.lower(),'object type','other'
