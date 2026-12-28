"""Authored English controls for a photographic OpenType student.

Only installed classes enter the noun map. All IDs here are zero-based.
The font can bind a single subject plus the first cue. A matching word is
neither confirmation of visible detail nor evidence of an understood action.
Run python -B wide_terms.py to check the frozen parser development set.
"""
import hashlib
import json
import re


def groups(text):
    rows = [s.split() for s in text.strip().splitlines()]
    return {key: terms for key, *terms in rows}


# Internal teacher labels are the first column. Subsequent entries are complete
# words. Grouping plurals recognizes the noun without imposing an object count.
NOUNS = groups("""
daisy daisy daisies
dandelion dandelion dandelions puffball
roses rose roses
sunflowers sunflower sunflowers
tulips tulip tulips
panda panda pandas redpanda redpandas
cat cat cats kitten kittens kitty kitties feline felines housecat housecats
dog dog dogs puppy puppies pup pups canine canines doggy doggies doggo doggos
bird bird birds songbird songbirds waterbird waterbirds birdie birdies
butterfly butterfly butterflies
train train trains railway railways railroad railroads locomotive locomotives
car car cars automobile automobiles auto autos motorcar motorcars
airplane airplane airplanes plane planes aircraft aeroplane aeroplanes jet jets airliner airliners
ship ship ships boat boats sailboat sailboats sailingboat sailingboats
waterfall waterfall waterfalls falls cascade cascades
mountain mountain mountains peak peaks ridge ridges range summit summits mountaintop mountaintops
forest forest forests woodland woodlands woods trees
beach beach beaches shore shores coast coasts coastline coastlines seashore seashores shoreline shorelines
sunset sunset sunsets sunrise sunrises sundown
bear bear bears
bicycle bicycle bicycles bike bikes pushbike pushbikes
bridge bridge bridges footbridge footbridges
castle castle castles chateau chateaux
deer deer stag stags fawn fawns
elephant elephant elephants
fish fish fishes
fox fox foxes vixen vixens
horse horse horses stallion stallions mare mares foal foals
lake lake lakes lakeside lakeshore lakeshores
lighthouse lighthouse lighthouses
lion lion lions lioness lionesses
motorcycle motorcycle motorcycles motorbike motorbikes
tiger tiger tigers tigress tigresses
zebra zebra zebras
giraffe giraffe giraffes
cow cow cows cattle calf calves
sheep sheep lamb lambs ewe ewes
goat goat goats
rabbit rabbit rabbits bunny bunnies
squirrel squirrel squirrels
frog frog frogs
lizard lizard lizards
snake snake snakes serpent serpents
turtle turtle turtles
monkey monkey monkeys
bee bee bees honeybee honeybees bumblebee bumblebees
dragonfly dragonfly dragonflies
snail snail snails
mushroom mushroom mushrooms toadstool toadstools
cactus cactus cacti cactuses
apple apple apples
grapes grape grapes
pizza pizza pizzas
cake cake cakes cupcake cupcakes
bus bus buses busses
helicopter helicopter helicopters chopper choppers
balloon balloon balloons
tram tram trams streetcar streetcars tramcar tramcars
windmill windmill windmills
house house houses cottage cottages cabin cabins
church church churches cathedral cathedrals chapel chapels
city city cities cityscape cityscapes skyline skylines
temple temple temples pagoda pagodas
desert desert deserts dune dunes
volcano volcano volcanoes volcanos
rainbow rainbow rainbows
cave cave caves cavern caverns
iceberg iceberg icebergs
moon moon moons
tree tree trees
river river rivers stream streams creek creeks
garden garden gardens flowerbed flowerbeds
""")

NOUNS.update(groups("""
pelican pelican pelicans
toad toad toads
wolf wolf wolves
owl owl owls
penguin penguin penguins
otter otter otters
eagle eagle eagles
whale whale whales
shark shark sharks
dolphin dolphin dolphins
duck duck ducks duckling ducklings
leopard leopard leopards
raccoon raccoon raccoons racoon racoons
"""))

# The first 32 Harbor directions are kept in their original order by callers.
# These spellings reuse the corresponding cue table, never invent new modes.
CUES = groups("""
closeup macro close closeup closeups portrait portraits
wide wide landscape panorama panoramic distant far wideangle faraway
bright bright sunny sunshine sunlight light daylight welllit brightly sunlit
dark dark dim night shadow shadows shade shaded nighttime shadowy
green green emerald
red red scarlet crimson
pink pink magenta
yellow yellow gold golden
white white ivory
blue blue azure
orange orange amber
purple purple violet lavender
black black
field field fields grass grassy meadow meadows lawn lawns garden gardens pasture pastures grassland grasslands
sky sky skyward clear skies
clouds cloud clouds cloudy overcast storm stormy clouded
forest forest forests woods woodland woodlands trees tree wooded leafy leaves
sunset sunset sunsets sunrise twilight dusk dawn evening daybreak
mountains mountain mountains hills alpine valley valleys mountainous hillside hillsides
beach beach beaches shore seashore sand sandy seaside coastal
water water river rivers ocean lake lakes sea waves reflections reflection waters watery
snow winter snow snowy ice icy snowcovered wintry
city city cities urban buildings town downtown
road street streets road roads highway highways roadside pavement
blossom flowers blossom blossoms bloom blooms petals flower flowering blooming
front frontal front facing
profile side profile sideways
flying fly flies flying flight airborne
perched branch perched perching
sitting sit sitting seated sits
single one single alone lonely isolated solitary
many group many several crowd groups multiple
""")
EXTRA = groups("""
baby baby young infant newborn juvenile cub cubs
eating eating eat eats feeding feed nibbling chewing snacking munching
sleeping sleeping asleep sleep sleeps napping dozing snoozing
swimming swimming swim swims diving dives dive floating
running running runs run sprinting galloping racing bounding
jumping jumping jump jumps leaping leaps hopping bouncing
walking walking walk walks strolling striding trotting
playing playing plays play frolicking
autumn autumn autumnal fall
rain rain rainy raining rainfall drizzle drizzling
fog fog foggy mist misty hazy
night night nighttime midnight starlit moonlight moonlit
desert desert deserts dunes arid sanddunes
spring spring springtime
standing standing stands stand upright
pair pair pairs couple two duo
hunting hunting hunt hunts stalking chasing
resting resting reclined lying relaxing lounges lounging
sunrise sunrise sunrises dawn daybreak
rock rock rocks rocky boulder boulders cliff cliffs
underwater underwater submerged undersea
winter winter wintry wintertime
yawning yawning yawns yawn
space space cosmic stars galaxy galaxies starry
aerial aerial overhead drone birdseye
storm storm stormy storms thunderstorm lightning
summer summer summery summertime
aurora aurora auroras borealis
""")
LOC = {"forest":"forest", "tree":"forest", "mountain":"mountains", "sunset":"sunset",
       "beach":"beach", "lake":"water", "river":"water", "garden":"field", "city":"city","desert":"desert"}
POSE = {"flying": {"bird","butterfly","airplane","bee","dragonfly","helicopter","balloon","pelican","owl","eagle","duck"},
        "perched": {"panda","bird","butterfly","bee","dragonfly","owl","eagle"},
        "sitting": {"panda","bird","cat","dog","rabbit","fox","squirrel","monkey","bear","frog","lion","tiger"}}
DISPLAY = {"roses":"rose", "sunflowers":"sunflower", "tulips":"tulip", "panda":"red panda",
           "balloon":"hot air balloon"}
CANONICAL = {v:k for k,v in DISPLAY.items()}
CANONICAL.update({"red_panda":"panda", "hot_air_balloon":"balloon", "grape":"grapes"})


def canonical(label):
    name = label.strip().lower()
    return CANONICAL.get(name, name)


def compatible(label, cue):
    """A mask for ranking already scored responses. Does not synthesize a pose."""
    return cue not in POSE or canonical(label) in POSE[cue]


def lexicon(classes, atmospheres, aliases=None):
    """Return the four parser fields for ring.update(...).

    aliases can be keyed by label or zero-based index, or supplied as a parallel
    sequence. Values are single-word aliases. Unknown compounds must be authored
    as token pairs, never passed through as a space-containing word.
    """
    keys = [canonical(v) for v in classes]
    index = {k:i for i,k in enumerate(keys)}
    mods = {k:i for i,k in enumerate(atmospheres)}
    if len(index) != len(keys) or len(mods) != len(atmospheres):
        raise ValueError("Duplicate subject or cue")
    words = {}
    def add(w, i):
        if not re.fullmatch("[a-z]+", w):
            raise ValueError(f"Expected a lowercase word, got {w!r}")
        if words.setdefault(w, i) != i:
            raise ValueError(f"Ambiguous subject spelling {w}")
    for i, key in enumerate(keys):
        for w in NOUNS.get(key, [key]):
            if w == "trees" and key == "forest" and "tree" in index:
                continue
            add(w, i)
    sky = {}
    # Attribute aliases become active in their specialist only.
    preferred={w:c for c in mods if c in EXTRA for w in EXTRA[c]}
    for cue, j in mods.items():
        for w in CUES.get(cue, EXTRA.get(cue,[cue])):
            if preferred.get(w,cue)!=cue:continue
            if w not in words and sky.setdefault(w, j) != j:
                raise ValueError(f"Ambiguous cue {w}")
    # If a dual-role location is absent as a subject, preserve its
    # vocabulary as scenery. Dedicated cues (e.g. sunrise) keep priority.
    for noun,cue in LOC.items():
        if noun in index or cue not in mods:continue
        for spelling in NOUNS[noun]:
            if spelling not in words:sky.setdefault(spelling,mods[cue])
    if aliases is not None:
        for k, forms in (aliases.items() if isinstance(aliases, dict) else enumerate(aliases)):
            if not forms:
                continue
            i = int(k) if str(k).isdigit() else index[canonical(k)]
            if not 0 <= i < len(classes):
                raise ValueError("Unknown class ID")
            for w in ([forms] if isinstance(forms, str) else forms):
                if w in sky:
                    raise ValueError(f"Alias would steal a cue: {w}")
                add(w, i)
    roles = [[index[k], mods[cue]] for k, cue in LOC.items() if k in index and cue in mods]
    # GSUB only sees recognized tokens, with unknown words already discarded.
    # A second synonym for the same location (e.g. city skyline) must not
    # consume the user's one cue before a following descriptor can be seen.
    compounds = [("red","panda","panda"), ("mountain","bike","bicycle"),
                 ("city","bus","bus"), ("city","tram","tram"), ("apple","tree","tree"),
                 ("city","skyline","city"), ("mountain","peak","mountain"),
                 ("forest","woods","forest"), ("beach","shore","beach")]
    names = [[a,b,index[k]] for a,b,k in compounds if k in index and a in (words | sky) and b in words]
    return dict(words=words, sky=sky, locations=roles, names=names)


# Frozen, hand-labelled development set. Text variants and expected semantic
# roles are separate from the dictionary. The complete sentences are unseen by
# the photo trainer. The authors chose them with knowledge of the grammar.
# Each line gives subject, cue (or -), then the full lowercase string.
HELD = """daisy field show me daisies scattered across a meadow
dandelion closeup can you get a macro shot of those dandelions
roses pink i would love a bouquet of pink roses
sunflowers bright sunflowers lit by the afternoon sunshine
tulips many several tulips growing together
panda forest a red panda high in the woods
cat sitting those kittens sitting patiently
dog profile photograph the puppies from the side
bird perched a songbird perched above my window
butterfly flying butterflies in flight over the flowers
train mountains an old locomotive crossing the mountains
car road a vintage automobile parked along the street
airplane sky a passenger aeroplane crossing the open sky
ship water sailboats reflected in the ocean
waterfall forest cascading waterfalls deep in the woodland
mountain snow a ridge covered in winter snow
forest dark a path through the woods at night
beach sunset the shoreline at dusk with a few people
sunset clouds sunset below dramatic clouds
bear forest a bear wandering through the forest
bicycle road bikes parked beside the road
bridge water a footbridge across the river
castle mountains an ancient castle high in the hills
deer field deer grazing on the grass in the distance
elephant front an elephant facing the photographer
fish closeup an extreme close up of a fish
fox snow a fox walking through snow
horse beach horses by the seashore
lake mountains a tranquil lake in the alpine wilderness
lighthouse clouds a lighthouse beneath stormy skies
lion single a solitary lion in the distance
motorcycle road a motorbike parked next to the highway
tiger water a tiger wading through water
zebra many a group of zebras walking past
giraffe wide a wide shot of two giraffes together
cow field cattle out on a grassy pasture
sheep field lambs in the meadow beyond the fence
goat mountains goats climbing in the hills
rabbit forest a bunny hiding in the woods
squirrel closeup portrait of a squirrel holding a nut
frog green the little green frog on a lily pad
lizard profile a lizard seen in profile
snake dark a serpent in the shadows
turtle water turtles swimming under the waves
monkey sitting a monkey seated next to its family
bee blossom honeybees hovering near some flowers
dragonfly perched a dragonfly perched on a reed
snail single a single snail on a stone
mushroom forest toadstools in the forest
cactus bright cacti in intense sunlight
apple red a basket filled with red apples
grapes purple purple grapes ripening on the vine
pizza closeup closeup of a slice of pizza
cake white a cake with thick white icing
bus road a bus on the main street
helicopter flying a helicopter flying over fields
balloon sky a hot air balloon rising into a clear sky
tram city a streetcar weaving through downtown
windmill field old windmills across the fields
house forest a cabin in the woods
church dark a chapel photographed at night
city sunset a city skyline just before sunset
temple mountains a temple overlooking the valley
desert orange orange sand dunes in the desert
volcano clouds volcanoes with clouds over them
rainbow wide panoramic view of a rainbow
cave dark a dim cave deep underground
iceberg water an iceberg in the ocean
moon dark the full moon at night
tree green green leaves on a tree
river forest a river winding through dense forest
garden blossom flowers blooming in a garden
panda - a red panda
dog water a playful dog near the lake
cat field a curious cat in a garden
car city an old car parked in the city
dog forest a puppy near the trees
bird forest a bird in a tree
cat - could you draw my favourite kitty please
train - what an incredible locomotive
motorcycle - i want to see a motorcycle
bicycle - my mountain bike
bicycle sunset a mountain bicycle at sunset
tram - the city tram
bus - a city bus
tree - an apple tree
balloon - two hot air balloons
fox dark a fox at night in the forest
tiger closeup a portrait of a tiger against a blue backdrop
cat yellow a golden eyed kitten in the shadows
beach blue the blue of the coast at dusk
mountain black a black mountain peak looming overhead
dog white a white dog with a carefree expression
dog snow a snowy white dog with a carefree expression
cat single one of those kittens sitting patiently
moon sky the moon in the sky
tree snow trees heavy with snow
ship wide a faraway ship on the horizon
lion bright a sunlit portrait of a lion
elephant - the elephants are here
bird - birdsong and a little songbird
airplane - crossing continents in a jet
sunflowers - please show me some sunflowers
rainbow - a rainbow
fish - fish"""

# No supported subject. A cue alone is not a request for a default species.
NEGATIVE = (
    "qzxv blorp nnn", "a robot fishing beneath cherry blossoms", "a wizard eating a blackberry",
    "a glass of lemonade", "an otter", "a pelican", "an alpaca at dusk", "a dragon",
    "a red bicyclepump", "underwater", "dogmatic categorization", "horsepower",
    "catfishery", "a caterpillar", "a blue whale swimming", "a toad", "a leaping leopard",
    "a snowman", "an astronaut floating in space", "a platypus", "zebrafish",
    "something bright and sunny", "a purple unicorn", "qwer catzz doggg",
)

# These should NOT be counted as solved prompts merely because a token matched.
# A different species, negation, relation or second actor deserves its own score.
PARTIAL = (
    "a pelican riding a bicycle in a rainbow valley", "a blue toad driving a car",
    "a robot riding a motorcycle through the mountains", "a cow jumping over the moon",
    "a wizard eating an apple", "a cat chasing a dog", "a purple winged fox",
    "a giant panda", "a sea lion", "a flying fox", "a tiger lily", "a bear market",
    "a wolf spider near a tree", "a turtle dove", "a goat cheese pizza", "a horse chestnut",
    "a beach without any birds", "a castle inside a mushroom", "a dog behind a glass window",
    "a rabbit reflected in a lake", "three cats and two dogs", "a red panda eating noodles",
    "a terrier running across a bridge", "a forest surrounding an old castle",
)


def cases(classes, atmospheres, b=None):
    """Yield (input, expected subject index or None, first cue index or None)."""
    index = {canonical(k):i for i,k in enumerate(classes)}
    mods = {k:i for i,k in enumerate(atmospheres)}
    # A specialist can recognize a new earlier verb, or distinguish night
    # from generic darkness. Keep the original labels unchanged elsewhere.
    revisions={'a fox walking through snow':'walking','turtles swimming under the waves':'swimming',
        'a fox at night in the forest':'night','a ridge covered in winter snow':'winter',
        'a path through the woods at night':'night','a lighthouse beneath stormy skies':'storm',
        'a chapel photographed at night':'night','the full moon at night':'night','two hot air balloons':'pair'}
    for row in HELD.splitlines():
        label, cue, prompt = row.split(" ", 2)
        if revisions.get(prompt) in mods:cue=revisions[prompt]
        if b and b.get('phraseCues') and label=='bicycle' and 'mountain bi' in prompt:
            cue='mountains'
        if label not in index or (cue != "-" and cue not in mods):
            continue
        if b and b.get('combinations'):
            tagged={'a fox walking through snow':('walking','snow'),'turtles swimming under the waves':('swimming','water'),
                    'a fox at night in the forest':('night','forest'),'butterflies in flight over the flowers':('flying','blossom')}
            k=tagged.get(prompt)
            if k:
                match=next((o for x,y,o in b['combinations'] if {x,y}=={mods[q]for q in k}),None)
                if match!=None:cue=atmospheres[match]
        if "apple tree" in prompt and "apple" not in index:
            continue
        if "in a tree" in prompt and "tree" not in index:
            continue
        yield prompt, index[label], mods.get(cue)
    for text in NEGATIVE:
        gained={'an otter':('otter',None),'a pelican':('pelican',None),'a blue whale swimming':('whale','blue'),
                'a toad':('toad',None),'a leaping leopard':('leopard','jumping')}.get(text)
        if gained and gained[0] in index:yield text,index[gained[0]],mods.get(gained[1])
        else:yield text,None,None


def verify(classes, atmospheres, ring=None):
    """CPU reference test. Actual font output and subject fidelity need separate checks."""
    from numerical import meaning
    b = lexicon(classes, atmospheres) if ring is None else ring
    def parse(sentence):
        try:
            label, environment = meaning(b, sentence)
        except ValueError:
            return None, None
        return label, environment - 1 if environment else None
    pairs = list(cases(classes, atmospheres,b))
    assert len(set(q for q, _, _ in pairs)) == len(pairs)
    for text, label, cue in pairs:
        actual = parse(text)
        assert actual == (label, cue), (text, actual, (label, cue))
    for spelling, i in b["words"].items():
        assert parse(spelling) == (i, None), spelling
    for spelling in b["sky"]:
        assert parse(spelling) == (None, None), spelling
    assert not set(b["words"]) & set(b["sky"])
    n_negative=sum(i is None for _,i,_ in pairs)
    return dict(classes=len(classes), words=len(b["words"]), cueForms=len(b["sky"]),
                locations=len(b["locations"]), compounds=len(b["names"]),
                prompts=len(pairs)-n_negative, negatives=n_negative,
                partialWithWord=sum(parse(t)[0] is not None for t in PARTIAL), partial=len(PARTIAL),
                probeSHA=hashlib.sha256(json.dumps([HELD, NEGATIVE, PARTIAL], ensure_ascii=True).encode()).hexdigest())


if __name__ == "__main__":
    for count in (19, 33, len(NOUNS)):
        print(json.dumps(verify(list(NOUNS)[:count], list(CUES))))
