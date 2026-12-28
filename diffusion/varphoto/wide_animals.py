"""Offline Animals training captions. No model loading or generation here.

Each row describes the shared subject and labels, followed by two different
compositions for independent teacher draws. Row order determines the slot.
The first four slots of the inherited species retain their original prompts.
"""

LABELS = (
    'panda cat dog bird butterfly bear bee cow deer dragonfly elephant fish fox frog '
    'giraffe goat horse lion lizard monkey rabbit sheep snail snake squirrel tiger '
    'turtle zebra pelican toad wolf owl penguin otter eagle whale shark dolphin '
    'duck leopard raccoon'
).split()
_OLD = frozenset(LABELS[:28])
_ROWS = {label: [] for label in LABELS}


def _add(label, rows):
    for row in rows.strip().splitlines():
        tags, animal, first, second = row.strip().split('|')
        if first == second or not first or not second or not animal:
            raise ValueError(row)
        _ROWS[label].append((tags.split(), animal, first, second))


def pair(label, slot):
    """Return two separate prompt records with one shared conditioning tag set."""
    if label not in _ROWS:
        raise KeyError(label)
    if not 0 <= slot < 16:
        raise IndexError(slot)
    if label in _OLD:
        if slot < 4:
            from wide_curriculum import pair as inherited
            return inherited(label, slot)
        slot -= 4
    tags, animal, left, right = _ROWS[label][slot]
    return [dict(prompt=f'Natural color wildlife photograph of {animal} {view}. '
                        'Large in frame, clear outline against a distinct background. '
                        'True anatomy, crisp fine detail. No people, text, logos or borders.',
                 tags=list(tags)) for view in (left, right)]


# The 13 new subjects have their own four foundation slots.
_add('pelican', """
water profile|a white pelican with a long orange bill and throat pouch|floating left on turquoise water, low waterline view|gliding right across a dark pond, bright curled back feathers reflected below
closeup front|a brown pelican facing the camera|with an ivory crown, folded bill pointing down over its chest and blue sea behind|lifting its yellow forehead above a cream bill, mottled neck against dark coastal rocks
flying sky|a pelican flying in clear blue sky|seen from below with black wing tips fanned wide and neck folded|banking past the lens, one broad wing raised and long bill in profile
beach standing|a tall pelican standing on a sandy beach|sideways in the foamy tide, wet feathers and black webbed feet|on pale dry sand, turning its long beak over one shoulder with blue surf behind
""")
_add('toad', """
single rock|a squat brown toad with bumpy skin and copper eyes|crouched on pale limestone, high three quarter view|beside moss on a flat slate rock, low angle showing the short forelegs
closeup front|a golden brown toad facing the camera|with two raised eyes and wide mouth just above a curled leaf|puffed up on gravel with a pale throat and dark speckled chin
forest autumn|a warty woodland toad with a broad head|climbing over orange maple leaves, viewed from above|half sheltered by a curled russet oak leaf, low view along the forest floor
water profile|a stocky common toad in profile|at a pond edge with toes in water and eyes reflected in still blue shallows|floating among duckweed, round cheek gland and dark eye above the waterline
""")
_add('wolf', """
single forest|a large gray wolf with tall pointed ears and a thick neck ruff|looking back from a mossy clearing between pines|standing alert on a fallen log with a low bushy tail and pale birch trunks behind
closeup front|a timber wolf looking directly at the camera|with amber eyes, gray cheek tufts and a broad muzzle against dark spruce|with tawny guard hairs and upright ears against pale frost
walking snow profile|a wolf walking in profile through snow|crossing a sloping bank to the left, black nose and gray tail distinct|stepping to the right over a snowdrift against blue woodland shadows
mountains sunset|a gray wolf howling on a mountain ridge at sunset|with its muzzle tilted into a peach sky above distant peaks|sitting tall on a granite outcrop, golden light along the throat and purple peaks behind
""")
_add('owl', """
single perched|a tawny owl perched on an oak branch|turning its round facial disc toward the lens beneath green leaves|leaning forward over rough bark, a curtain of brown foliage behind
closeup front|a great horned owl facing the lens|with bright yellow eyes and upright ear tufts against charcoal trees|tilting its striped face slightly, soft tan chest against blue shade
flying field|a barn owl flying low over a meadow|gliding toward the camera with wings wide above golden stems|sweeping left above green grass, white heart shaped face and one raised wing
snow white|a white snowy owl|watching from a low snow mound, yellow eyes and black speckles clear|resting beside windblown snow grass at the edge of a blue ice bank
""")
_add('penguin', """
single standing|an adult king penguin with orange neck patches and a white belly|standing on a dark pebble bank with blue sea behind|standing on pale shingle with flippers spread and beak tilted upward
pair snow|two emperor penguins on snow|facing one another with curved necks and touching beaks|side by side looking toward the ocean, long shadows on blue snow
swimming underwater|a gentoo penguin swimming underwater|sideways in deep blue sea with bubbles trailing its orange feet|diving toward the lens with flippers wide beneath a rippled turquoise surface
baby closeup|a fluffy emperor penguin chick|with a silver down coat and black cap facing forward against pale ice|looking sideways over a soft round shoulder beneath a glacier blue sky
""")
_add('otter', """
water single|a sleek river otter with wet brown fur and white whiskers|lifting its head from a green river, broad ripples behind|crouched on a log over a blue stream with its tapered tail curving around
swimming profile|a river otter swimming in profile|with its whiskered nose just above the reflective waterline|sliding across golden lake water, head high and a low curved wake behind
closeup front|an otter facing the camera|with wet whiskers fanned out, tiny rounded ears and a pale chin against dark reeds|holding both forepaws under its broad muzzle, blurred blue river behind
resting water|a sea otter floating on its back|with forepaws folded across its chest, overhead view among kelp fronds|with its silver head raised toward the lens and hind feet poking out of the waves
""")
_add('eagle', """
single perched|a bald eagle with white head, yellow hooked bill and dark body|gripping a weathered pine snag with yellow talons over a blue lake|looking back from a forked branch, folded wings against a bright cloud
closeup profile|a bald eagle in profile|with a curved gold bill against dark forest, crisp white feathers|looking left toward a blue lake, pale eye and ruffled white neck
flying sky|an eagle soaring in blue sky|approaching with long wings level and separated primary feathers|banking left against white clouds with a broad fanned tail
hunting water|a bald eagle fishing at the surface of a lake|stretching golden talons toward silver ripples, wings lifted|sweeping across a dark cove with a small fish in its talons, droplets in its wake
""")
_add('whale', """
water single|a humpback whale surfacing in open ocean|with knobbly head and long jaw breaking through turquoise waves, low angle|seen from above a deep blue swell, dark ridged back and pale flippers beneath the surface
jumping water|a breaching humpback whale|arched above blue water with a long white flipper and curtain of spray|launching vertically through surf, striped throat in full view against a cloudy horizon
underwater profile|a humpback whale swimming underwater in profile|moving left through indigo water, long pale pectoral fin low|moving right just beneath a sunlit surface with ripples on its pleated throat
sunset water|the wide notched tail flukes of a diving humpback whale at sunset|viewed straight on above golden waves, threads of water falling from the rim|tilted above a purple swell in a coral sky, bright spray on one side
""")
_add('shark', """
underwater single|a gray reef shark with a tall triangular dorsal fin|cruising over pale coral seen from slightly above, tail curved left|passing a blue reef wall at eye level, pale belly and long pectoral fins
front swimming underwater|a shark swimming toward the underwater camera|with broad gray snout and pectoral fins spread across dark blue water|lifting its nose toward dappled sunlight, pale jaw above a sandy sea floor
profile blue|a great white shark in side profile|moving left through blue water with five gill slits and a high dorsal fin|gliding right below a blue rippled surface, crescent tail and white belly clear
closeup underwater|a hammerhead shark underwater|turning its broad flattened head toward the lens, eyes clearly visible on each side|passing close above the camera, wide head and pale underside outlined by sunlight
""")
_add('dolphin', """
water single|a gray bottlenose dolphin with a curved dorsal fin|surfacing in clear blue waves with a long smooth beak, low camera|seen from above swimming across a jade inlet with white foam on its flanks
jumping sky|a bottlenose dolphin leaping above the ocean|arched sideways against blue sky, water streaming from its tail|rising nose first through spray against peach clouds, both flippers out
swimming underwater|a common dolphin swimming underwater|angled toward the lens over a sandy bottom, light bands on its forehead|sweeping sideways beyond a bright reef, cream hourglass markings on its flanks
pair water|two dolphins at the surface of a clear sea|swimming side by side toward the camera, short wakes behind their noses|surfacing in staggered arcs, two gray dorsal fins above white foam
""")
_add('duck', """
water profile|a male mallard duck in profile|floating on pale blue water with an emerald head and curled tail feather|paddling across a dark pond with gold reflections, yellow bill pointing left
baby swimming|a fuzzy yellow duckling swimming|straight toward the camera with a tiny orange bill and a V shaped wake|between round green lily pads, side view with dark eye and rippled reflection
flying sky|a mallard duck in flight|banking high against blue sky, wing panels flashing blue violet|coming toward the lens with wings raised and orange feet extended against white clouds
standing field|a white farm duck standing on grass|turning sideways with orange webbed feet beside yellow flowers|facing the camera with its neck stretched tall against a deep green field
""")
_add('leopard', """
single forest|a golden leopard with dark rosettes|draped across a thick forest branch with one forepaw hanging down|standing on a fallen trunk amid green leaves, long spotted tail curved low
front closeup|an adult leopard looking into the lens|with pale green eyes and black nose, warm rosettes against dark shade|with white whiskers and spotted cheeks framed by tall golden grass
walking profile|a spotted leopard walking in profile|with one paw raised on a dusty track, tail held in a shallow curve|striding across a sunlit rock ledge, low body outlined by deep foliage
rock resting|a leopard resting on a rock|with chin on crossed front paws, amber eyes open and whiskers lit|with hind legs tucked on a granite shelf, looking over one shoulder into the wind
""")
_add('raccoon', """
forest single|a gray raccoon with a black eye mask and a bushy ringed tail|balanced on a low branch against green forest shade|peeking from a hollow trunk, both front paws gripping the rim
closeup front|a raccoon facing the lens|with white eyebrows, black mask and glossy nose against warm woodland blur|with both round ears and long pale whiskers catching cool window light in a tree hollow
water|a raccoon beside a shallow stream|dipping both black paws into ripples among river stones|looking down into still water from a mossy bank with its striped tail bent behind
night city|a raccoon in an empty city courtyard at night|crossing a low brick wall, bright eyes and striped tail against amber lights|sitting upright on a blue garden step, white face markings in soft street light
""")


def _block(captions):
    for line in captions.strip().splitlines():
        key, row = line.split('|', 1)
        _add(key, row)


# Slots 4–7. Specific life stages, feeding mechanics, rest and motion.
_block("""
panda|baby forest|a red panda cub|peering over a mossy log, fluffy white cheeks framed by ferns|clinging sideways to a cedar trunk with a short striped tail
panda|eating green|a red panda chewing bamboo|holding a green sprig between black paws beneath its muzzle|in side view among arching green leaves, jaws around a stem
panda|sleeping autumn|a sleeping red panda|hanging belly down on a branch above russet leaves, tail dangling|curled into a striped ball in a carpet of copper leaves
panda|walking profile|a red panda striding sideways|along a horizontal log, ringed tail level with its back|down a slanted rock shelf, black paws against pale lichen
cat|baby closeup|a fluffy tabby kitten|looking up through the opening of a wicker basket|stretching both tiny paws over the edge of a cream cushion
cat|eating|a ginger cat eating|from a blue ceramic dish on a kitchen floor, overhead view|a morsel of fish from a white saucer, whiskers forward in profile
cat|sleeping|a sleeping calico cat|curled around its nose in a round wool bed viewed from above|stretched lengthwise on a sunlit sill, paw over eyes
cat|playing jumping|a leaping tabby cat chasing a feather|springing vertically from a rug with front paws together|pouncing sideways across grass, curved tail against a hedge
dog|baby playing|a floppy eared retriever puppy playing|tugging a red rope toy on a wooden porch|rolling on its back in clover, yellow ball between its paws
dog|eating|a brown spaniel eating|kibble from a silver bowl, long ears framing its face|a biscuit between white front paws on a garden path
dog|sleeping|a sleeping beagle|curled tightly in a tartan dog bed, black nose tucked under tail|lying on its side with ears spread across a sunlit floor
dog|running beach|a black Labrador running on sand|racing toward the lens through surf, wet ears flared|sprinting parallel to white waves, red ball in its mouth
bird|baby perched|a fluffy juvenile robin|balancing on a slender apple branch with a spotted chest|perched on the edge of a twig nest, yellow gape wide open
bird|eating yellow|a yellow goldfinch eating seeds|hanging sideways from a dry sunflower head|on a thistle with a white seed tuft in its short beak
bird|sleeping forest|a sleeping songbird|puffed up on a forest twig with bill tucked under blue feathers|nestled in a tree cavity, closed eyelids and rust breast
bird|flying blossom|a hummingbird hovering beside blossoms|reaching left into crimson trumpet flowers with its long beak|facing forward between pink petals, iridescent throat and spread tail
butterfly|orange blossom|a painted lady butterfly on a flower|with orange patterned wings open flat across a purple thistle|showing the orange underside of folded wings on white daisies
butterfly|eating profile|a butterfly sipping nectar in profile|with a long curled proboscis reaching into a red zinnia|on lavender with a black tongue touching a pale floret
butterfly|resting rain|a butterfly resting after rain|wings together on the edge of a wet leaf with beads of water|wings spread across raindark bark, bright white spots on black
butterfly|pair field|two butterflies in a meadow|facing each other on one coneflower, upright lemon wings|settled on neighboring clover heads, blue wings seen from overhead
bear|baby field|a brown bear cub|sitting in yellow meadow flowers with round ears pricked|climbing over a split log at the edge of a grassy clearing
bear|eating|a grizzly bear eating|red berries from a tall bush, broad nose between the leaves|a salmon on a river gravel bar with a huge forepaw bracing it
bear|sleeping|a brown bear asleep|in a curled posture in a mossy den, muzzle beneath one paw|sprawled on warm flat rock with one leg hanging over the edge
bear|swimming water|a bear swimming|toward the lens with wet ears and nose above a silver lake|across a deep blue river in profile, wet shoulder hump rising above the wake
bee|profile white|a striped honeybee in macro profile|combing its antenna on a white daisy|walking up a white fruit blossom, translucent folded wings backlit
bee|eating pink|a bumblebee taking nectar|head deep in a pink foxglove bell, fuzzy abdomen out|on pink clover, tongue extended between petals, side macro
bee|resting rain|a wet bee resting after rain|on a red petal with droplets caught in its fine hairs|clinging beneath a green stem, beaded wings folded together
bee|pair blossom|two bees on flowers|circling opposite edges of an orange marigold, overhead macro|facing one another on adjacent lavender spikes, side macro
cow|baby field|a dairy calf|standing on long legs in buttercups with a wet pink nose|lying with legs folded in deep pasture, sun outlining large ears
cow|eating green|a black and white cow eating grass|tearing thick green blades with its tongue in side view|looking up with green stems trailing from its broad muzzle
cow|sleeping|a sleeping brown cow|tucked into a bed of straw in an open barn|lying flat on a hillside with closed eyes and soft folded ears
cow|walking road|a cow walking along a farm lane|coming toward the lens between old stone walls|passing a wooden gate in profile, long tail flicking behind
deer|baby spring|a spotted fawn in spring|nestled among unfurling ferns with ears high|standing on thin legs between white wildflowers in a clearing
deer|eating autumn|a deer feeding in autumn|stretching its neck to reach scarlet maple leaves|lowering its nose to fallen apples on golden leaf litter
deer|resting fog|a resting roe deer in mist|folded into tall dewy grass, head turned in profile|lying beneath a white birch, face emerging through pale fog
deer|jumping|a buck leaping|sideways over a low fallen tree with forelegs tucked|over a narrow stream toward the camera, tall antlers outlined by pale sky
dragonfly|single profile|a dragonfly in macro profile|gripping a broken cattail, emerald thorax and transparent wings|balanced on a horizontal thorn, long amber abdomen tilted upward
dragonfly|hunting flying|a dragonfly hunting in flight|approaching a tiny gnat over dark water, wings held out|banking beside a reed, forelegs reaching toward a small midge
dragonfly|resting rain|a dragonfly resting after rain|with droplets outlining its wing veins on a wet fern|hanging from a curved stem, glistening wings spread over blue water
dragonfly|pair water|two dragonflies above a pond|settled on parallel reeds against rippled reflections|hovering face to face between lily pads, viewed from above
elephant|baby|a baby elephant|trotting on a dirt path with large ears spread and short trunk raised|kneeling in pale sand and curling its trunk around a twig
elephant|eating|an African elephant eating|pulling a leafy branch down with its raised trunk|placing a bundle of dry grass in its mouth with a curled trunk
elephant|resting water|an elephant resting in a shallow river|reclining on its side, one ear and trunk above the water|sitting low in the mud with its trunk draped across the bank
elephant|walking profile|a tusked elephant walking in profile|crossing a red dust plain beneath pale blue sky|stepping through tall papyrus with trunk swaying between ivory tusks
fish|orange underwater|an orange clownfish underwater|peeking from the tentacles of a violet anemone|turning sharply around green coral, white bands and orange fins lit
fish|eating water|a golden koi fish feeding|with round mouth breaking a pond surface beside a floating pellet|nibbling at submerged green leaves, scales clear through still water
fish|swimming front|a tropical fish swimming toward the lens|with blue fins fanned symmetrically over white sand|with pursed lips and a yellow dorsal crest against deep green plants
fish|jumping|a rainbow trout leaping|out of a rushing river with a silver flank arched left|vertically through a small cascade, pink stripe visible in spray
fox|baby forest|a red fox kit|looking out of an earthy woodland burrow with oversized ears|pawing at a pine cone on a bed of moss, fluffy tail behind
fox|eating|a red fox eating|a dark berry from a blackberry cane in profile|a fallen pear between its black forepaws in orchard grass
fox|sleeping autumn|a sleeping red fox|curled tightly on golden leaves, nose covered by its white tail tip|lying beneath a red maple, one dark paw draped over a log
fox|jumping hunting|a red fox pouncing on hidden prey|diving nose first into deep grass with tail high|arched above a frosty meadow, black forefeet pointing straight down
frog|baby green|a tiny bright green froglet in macro view|clinging to the edge of a broad curled leaf|balanced on a reed with splayed toe pads against blue pond water
frog|eating|a frog catching food|flicking a pink tongue toward a fly on a lotus leaf|closing its mouth around a small grasshopper, front view on wet moss
frog|sleeping|a sleeping tree frog|nestled in a folded banana leaf, eyes closed and legs tucked|flattened against a pale branch, orange toe pads curled around bark
frog|jumping water|a frog jumping over water|launching from a lily pad with long legs trailing behind|approaching a wet rock with toes spread, blue pool below
""")
_block("""
giraffe|baby|a giraffe calf|standing on slender legs beside a thorn bush|kneeling beneath dappled shade, small horns tipped with fuzz
giraffe|eating green|a giraffe eating leaves|curling its dark tongue around fresh green acacia tips|reaching up through a fork in green branches
giraffe|resting field|a resting giraffe|lying in dry grass with upright neck|folded into a meadow with its head turned over one flank
giraffe|water|a giraffe bending down to drink|with forelegs spread wide reflected in a still pool|knees bent on a muddy riverbank, lips touching ripples
goat|baby spring|a baby goat in spring|clambering on a wooden stump among daisies|kneeling in fresh clover, tiny horns and floppy ears
goat|eating|a horned goat feeding|reared on hind legs to nibble olive leaves|chewing straw sideways through a gap in wooden rails
goat|resting rock|a mountain goat at rest|lying squarely on a pale rock shelf|tucked into a granite hollow, beard blowing sideways
goat|jumping|a white goat jumping|between two boulders, all four hooves clear|over a low farm gate toward the lens
horse|baby field|a chestnut foal|trotting through tall grass, upright black mane|lying curled in a buttercup meadow with white forehead blaze
horse|eating|a horse eating|reaching over a gate into a hay rack|grazing with forelock covering one eye and grass on its lips
horse|sleeping|a sleeping horse|standing with lowered muzzle and relaxed hind hoof in a barn|lying in dry straw with muzzle resting against foreleg
horse|jumping|a riderless black horse leaping|in profile over a stream with mane streaming|above a fallen tree, forelegs tucked and nostrils wide
lion|baby|a lion cub|emerging from long straw grass with round dark ears|lying on a termite mound with spotted paws outstretched
lion|yawning closeup|a yawning lion|with huge mane and long canines framed by golden grass|turning its open mouth sideways against a deep blue sky
lion|sleeping rock|a sleeping male lion|with mane spilling across a granite slab|curled on a rock shelf, one paw resting across eyes
lion|hunting field|a lioness stalking prey|lowered into pale meadow grass, intense eyes peering out|creeping sideways through green grass with taut shoulders
lizard|desert rock|a spiny desert lizard|sunbathing on sandstone, wide ribbed body|peering over a rust colored rock, throat pouch inflated
lizard|eating|a chameleon feeding|stretching its long tongue toward a cricket|gripping a twig sideways, grasshopper held between jaws
lizard|sleeping|a gecko sleeping|with toes splayed on a pale tree trunk|curled in a dry leaf, tail wrapped against body
lizard|running|a lizard sprinting|over warm sand, long tail tracing an S|across a sunlit log, legs lifted and claws spread
monkey|baby|a baby macaque|clutching a thin branch with four tiny hands and feet|peeking around a tree trunk, large pink ears
monkey|eating|a capuchin monkey eating|holding a yellow banana upright with both hands|biting a slice of orange fruit beneath green vines
monkey|sleeping|a sleeping monkey|draped over a tree limb with long tail dangling|curled in a fork of branches with cheek against palm
monkey|jumping forest|a spider monkey leaping|between rainforest branches, arms extended overhead|across a gap in jungle leaves with long tail arched
rabbit|baby spring|a baby rabbit|peering out between spring crocuses|crouched in new grass beside a blue flower, ears tilted
rabbit|eating green|a rabbit eating greens|munching the edge of a broad lettuce leaf|tugging a long blade of green grass with twitching nose
rabbit|sleeping|a sleeping brown rabbit|compact on soft hay, ears folded flat along its back|stretched sideways in clover with hind feet extended
rabbit|jumping|a rabbit bounding|over a low mossy branch with long hind legs trailing|toward the lens above a gravel path, ears flying upward
sheep|baby spring|a white lamb|standing on unsteady legs by spring daffodils|nestled beneath a flowering hedge with curly wool and pink nose
sheep|eating|a woolly sheep eating|with muzzle buried in lush pasture|stretching its neck to pull hay from a wooden feeder
sheep|resting sunset|a resting sheep at sunset|nestled in a hillside hollow with gold rimmed fleece|lying beside a fence, pink evening sky behind curled horns
sheep|walking road|a sheep walking|along a narrow gravel road between stone walls|down a muddy farm track toward the camera, hooves splashing
snail|baby closeup|a juvenile snail in macro view|crossing a single pine needle with translucent amber shell|at the tip of a grass blade, tiny eyestalks raised
snail|eating green|a garden snail eating|a scalloped hole in a bright green lettuce leaf|the tender edge of a green shoot, macro underside view
snail|resting rock|a garden snail at rest|retracted inside its striped shell on a dark rock|with short tentacles tucked against damp limestone
snail|pair rain|two snails after rain|meeting head on along a wet twig|side by side with shiny spiral shells on rain slick slate
snake|desert rock|a desert rattlesnake|coiled on a flat rock with rattle raised|sliding across sunbaked red stone, diamond patterns clear
snake|hunting|a hunting snake|poised in a tight S with forked tongue extended above grass|peering out from a bank of reeds with jaws closed
snake|resting forest|a python resting|in stacked coils on a rainforest branch|in a leafy woodland hollow with head resting across its body
snake|closeup front|a cobra facing the lens|hood fully spread against plain warm sand|rising from dark roots with tongue out and pale neck scales
squirrel|baby|a red squirrel kit|peeking from a tree hole with small tufted ears|hanging head down on pine bark with tiny paws spread
squirrel|eating autumn|a gray squirrel eating|an acorn between both paws on bronze fallen leaves|a dark walnut on a branch under red autumn foliage
squirrel|sleeping|a sleeping squirrel|stretched over a wide branch with tail hanging loosely|curled in a leafy hollow beneath its own bushy tail
squirrel|jumping forest|a red squirrel leaping|between tree trunks with all four paws extended|toward an oak branch with tail streaming above dark woodland
tiger|baby|a tiger cub|emerging from tall grass, blue eyes and round ears|balanced on a rough log with one oversized striped paw raised
tiger|yawning|a Bengal tiger yawning|head tilted back with long canines visible in soft forest light|in profile beside a river with whiskers fanned forward
tiger|sleeping|a sleeping tiger|curled on dry bamboo leaves with chin on forepaws|stretched across a shaded rock, striped tail falling over the edge
tiger|running field|a tiger running|straight toward the lens across wet grass|sideways through golden reeds with forelegs extended
turtle|baby beach|a sea turtle hatchling|lifting tiny flippers over rippled sand at dawn|crossing a wet beach beside its own tracks, low view
turtle|eating underwater|a green sea turtle feeding underwater|cropping long seagrass with its blunt beak|nibbling algae on a shallow reef, shell tilted toward light
turtle|resting rock|a pond turtle resting|on a sunlit stone with hind feet stretched out|on a dark boulder with its striped head aimed skyward
turtle|pair water|two freshwater turtles|lined up on a partly submerged log|swimming side by side in shallow water, patterned shells from above
zebra|baby field|a zebra foal|running across pale grass on slender brown striped legs|lying in short green pasture with fluffy mane upright
zebra|eating|a zebra grazing|head bowed almost to its black hooves, overhead view|pulling a tuft of tall grass, side view of striped muzzle
zebra|resting pair|two resting zebras|standing head to tail, chins on each other's backs|lying together in the shade of a single acacia
zebra|running|a zebra galloping|through a red dust cloud, black mane upright|toward the camera through a shallow stream, white spray
""")
_block("""
pelican|baby|a downy pelican chick|stretching its short pouch bill above a reed nest|sitting on a sandy bank with enormous pink feet
pelican|eating|a pelican swallowing a fish|with its long bill lifted, silvery tail at the opening|in profile with a silver fish nestled in the swollen pouch
pelican|sleeping|a sleeping pelican|floating like a white oval with beak tucked into wing|balanced on a weathered pier piling, eyes closed
pelican|hunting water|a brown pelican fishing|plunging beak first into green surf with wings folded|scooping through choppy water with lower bill submerged
toad|baby closeup|a newly emerged tiny toadlet in macro view|climbing over a curled twig with tiny toes spread|resting on a pebbled pond bank, eyes bright above its blunt nose
toad|eating|a broad warty toad feeding|snapping its tongue at a small beetle|swallowing a pale grub on wet soil, throat bulging
toad|sleeping|a sleeping toad|nestled in soft earth beneath an overturned leaf|with closed eyes and limbs drawn in at the mouth of a burrow
toad|jumping|a toad making a short hop|over a fallen twig, hind feet leaving the moss|toward a shallow puddle with forelegs braced to land
wolf|baby|a wolf pup|emerging from a den with dusty gray fur and round ears|trotting over a grassy mound with oversized paws
wolf|pair playing|two young wolves playing|touching noses with forequarters lowered in a clearing|chasing each other around a pine stump with open mouths
wolf|sleeping snow|a sleeping timber wolf in snow|curled nose to tail beneath a spruce|stretched out with cheek against crossed paws on a snowbank
wolf|running field|a wolf running through grass|head on with gray ruff flaring in the wind|in a stretched stride past gold reeds, tail held low
owl|baby|a downy owlet|peering wide eyed over a bark lined hollow|standing on an old log with oversized feet and fluffy gray eyebrows
owl|pair perched|two little owls perched|shoulder to shoulder on a mossy branch|at different heights in a pine fork, one looking upward
owl|sleeping|a barn owl asleep|in a warm wooden loft, heart shaped face lowered|among ivy on a high ledge, eyes shut in daylight
owl|hunting snow|a great gray owl hunting over snow|diving feet first with open talons|gliding inches above a drift, facial disc turned downward
penguin|eating water|an Adélie penguin eating a fish|on an ice edge with silver tail in its beak|surfacing among chunks of ice with a small fish held crosswise
penguin|walking beach|a gentoo penguin walking|across rounded beach stones, orange feet spread|waddling up a sandy bank with one flipper forward and surf behind
penguin|sleeping|a sleeping penguin|standing with bill tucked under one flipper on a pebble beach|lying flat on an ice shelf with eyes closed
penguin|jumping water|a penguin leaping|out of blue water onto a snowy shelf, spray trailing|from a low rock into the sea with flippers swept behind
otter|baby|a young otter pup|peeking from a reed nest with fine downy whiskers|standing at the waterline with fluffy wet ears
otter|eating water|a sea otter eating|a shellfish held in its paws while floating on its back|a crab above the waving kelp, pale chin and whiskers wet
otter|sleeping|a sleeping otter|curled into a tight circle on a riverbank under willow roots|on its back in calm water with paws covering its eyes
otter|pair playing|two playful river otters|wrestling in pale sand beside a stream|splashing nose to nose with forepaws raised in brown ripples
eagle|baby|a downy eaglet|raising its hooked beak from a large stick nest|standing on pale branch tips, wings half open and fluffy chest exposed
eagle|eating rock|a golden eagle eating a fish on rocks|tearing a morsel from silver scales with its curved beak|holding a fish under one talon and swallowing, head lifted
eagle|pair perched|two bald eagles perched|side by side on a bare fork against blue sky|on staggered pine limbs facing opposite ways with white tails hanging
eagle|flying mountains|a golden eagle flying|along a ridge, broad wing tops seen against snow peaks|straight out from a cliff with mountains and cloudy sky behind
whale|baby pair|a humpback mother and calf|swimming side by side from directly overhead in clear blue water|underwater with the small calf pressed against the much larger flank
whale|eating water|a humpback whale feeding|lunging with open jaws through a school of tiny silver fish|rising vertically through a circle of bubbles, baleen just visible
whale|underwater front|a humpback whale approaching the underwater camera|with long flippers outstretched and a knobbly dark nose|angled up toward a rippled surface, white throat grooves visible from below
whale|many water|a small pod of humpback whales|breaking the surface together with tall white plumes|swimming in a loose fan beneath clear shallow water, close overhead view
shark|baby underwater|a juvenile reef shark|swimming above a seagrass bed in clear shallows|curving around a mangrove root with sunlight on its small dorsal fin
shark|hunting underwater|a reef shark hunting|turning sharply toward a swirl of silver fish|rising from dark water just beneath a compact bait ball
shark|resting underwater|a nurse shark resting on the sea floor|under a low coral shelf with barbels near the sand|lying across pale sand ripples, long tail curled behind
shark|pair underwater|two reef sharks|swimming parallel over a turquoise lagoon seen from below|circling opposite ends of a coral head, overhead underwater view
dolphin|baby pair|a bottlenose dolphin mother and calf|swimming flank to flank in a clear lagoon viewed from above|underwater with the small calf tucked below the larger fin
dolphin|eating water|a dolphin catching fish|lifting a small silver fish in its beak above a wave|darting through a school of fish, open mouth closing around one
dolphin|front closeup|a bottlenose dolphin facing the lens|with round forehead and beak lifted through green waves|with flippers spread under a glassy surface, close blue portrait
dolphin|playing underwater|a dolphin playing underwater|swimming through a silver bubble ring|nudging a ribbon of amber kelp with its nose
duck|eating water|a mallard feeding in a pond|scooping duckweed with a broad yellow bill|dipping its head underwater, tail pointing skyward over ripples
duck|pair water|two mallards on a lake|drake and brown hen floating together in reflection|paddling toward one another between reeds, bills nearly touching
duck|sleeping|a sleeping duck|with head tucked into its wing on a bed of dry straw|floating on still water with bill nestled under green feathers
duck|walking rain|a duck walking in rain|across a muddy path with one orange foot lifted|through shallow puddles with droplets sliding down white feathers
leopard|baby|a leopard cub|gripping a gnarled branch with large spotted paws|crouching in green grass with round ears poking through
leopard|yawning|a leopard yawning|with long canines and curved whiskers against a dark canopy|stretching open jaws sideways in pale savannah grass
leopard|sleeping|a sleeping leopard|draped over a tree limb with spotted tail hanging down|curled against a boulder with nose on crossed paws
leopard|hunting field|a leopard stalking in tall grass|eyes just above the gold stalks with ears flattened|in low side view with shoulder blades lifted and tail straight
raccoon|baby|a raccoon kit|poking a tiny masked face through a hole in tree bark|balancing on a small stump with oversized dark paws
raccoon|eating|a raccoon eating|a bright red apple held in both paws|sweetcorn beside fallen leaves, teeth in a yellow cob
raccoon|sleeping|a sleeping raccoon|curled around its striped tail on a bed of leaves|lying across a tree limb with black paws hanging below
raccoon|pair playing|two raccoons playing|tumbling together on a mossy bank, striped tails raised|reaching toward each other around opposite sides of a log
""")

# Slots 8–11. Seasons, weather, light and backgrounds with distinct silhouettes.
_block("""
panda|rain green|a wet red panda|turning its white cheeks toward rain amid green bamboo|shaking water from its russet coat under dripping foliage
panda|sunrise mountains|a red panda at sunrise|on a mossy ridge against glowing Himalayan peaks|descending a pine beside peach mountain mist
panda|spring blossom|a red panda|looking through white spring blossoms|draped on a flowering branch with tail among pink petals
panda|dark night|a red panda at night|peering from blue shade, white cheeks lit by moonlight|balancing on a moonlit limb against dark leaves
cat|rain city|a wet tabby cat in town|sheltering on a rainy brick doorstep|crossing shiny cobblestones beside a reflected streetlamp
cat|orange autumn|an orange cat|threading through fallen maple leaves with tail raised|peeking over a pumpkin in an autumn garden
cat|white blossom|a white cat|sniffing a pale pink blossom in profile|sitting beneath an arch of violet flowers
cat|dark night|a cat at night|peering over a blue roof edge with amber eyes|padding beside a warmly lit doorway, whiskers bright
dog|rain|a wet golden retriever|shaking off rain in a spray of droplets|looking up under dripping leaves with damp ears
dog|autumn forest|a husky in autumn woods|padding along a leaf covered trail with curled tail|lying between pale birches, blue eyes against russet leaves
dog|white mountains|a white mountain dog|poised on a high alpine trail|looking across a glacier valley with thick fur blown sideways
dog|city road|a spotted Dalmatian on a city street|waiting beside a bright red curb|striding over painted crossing stripes, low side view
bird|winter snow|a round robin in snow|on a frosted fence, orange breast glowing against blue winter shade|standing in powder with one foot raised
bird|green forest|a green parrot|climbing a jungle vine with curved beak|preening its long tail among broad forest leaves
bird|sunrise water|a kingfisher at sunrise|above a copper creek on a bent reed|lifting from golden ripples, blue wings spread
bird|black city|a black crow|striding on a city pavement beside a puddle|calling from a brick rooftop against hazy towers
butterfly|spring pink|a swallowtail butterfly|hovering by pink spring azaleas|wings open on a bed of pink cherry petals
butterfly|white green|a white butterfly|folding its wings on a bright green fern|poised against a dark green leaf with black wing tips visible
butterfly|autumn orange|an orange monarch butterfly|glowing on a copper maple leaf|balanced on dry autumn grass against golden bokeh
butterfly|black purple|a black butterfly with violet wing markings|spreading both wings on light sand|folding its iridescent purple wings against pale bark
bear|autumn forest|a cinnamon bear|crossing red leaf litter in a beech forest|standing upright beneath yellow aspen foliage
bear|fog mountains|a grizzly bear|on a pale mountain ledge above mist|emerging from fog between alpine boulders, shoulders high
bear|water rain|a black bear in rain|shaking wet fur beside a stream|looking up from a dripping riverbank, water on its nose
bear|sunset profile|a bear in profile at sunset|striding along a beach with glowing orange water behind|standing on hind legs outlined against pink clouds
bee|spring white|a fuzzy bee|diving into white spring apple blossom|suspended beside a spray of white pear flowers
bee|orange field|a honeybee in a meadow|buried in orange poppy stamens|hovering above an orange cosmos bloom, pollen baskets visible
bee|purple green|a bumblebee|walking along a purple lupine against green hills|gripping a violet bellflower beneath green leaves
bee|sunrise closeup|a dew covered bee at sunrise|warming its open wings on a pale leaf|asleep inside a crocus, fine hairs rimmed gold
cow|rain|a wet dairy cow|looking over a rain soaked farm gate|trudging through a puddle under low clouds
cow|autumn orange|an orange Highland cow|with long horns beneath autumn oaks|peering through a shaggy fringe in russet bracken
cow|winter snow|a thick coated brown cow|pawing through powder in winter pasture|with ice on its muzzle above a snowy fence
cow|sunrise fog|a cow in dawn mist|outlined by a rising sun beside a trough|approaching through silver fog in softly lit pasture
deer|fog forest|a tall stag|among misty pine trunks with antlers rising into fog|turning to look back from a hazy forest track
deer|autumn orange|a red deer stag|calling beside orange autumn trees with neck extended|standing beneath red leaves, orange hillside behind
deer|rain closeup|a roe deer in rain|with drops hanging from black nose and lashes|turning its soaked ears toward falling rain, close side view
deer|sunrise water|a deer at sunrise|wading chest deep through gold reflections|leaning from green reeds to drink from a dawn pond
dragonfly|green forest|a green dragonfly|in a woodland sunbeam on dark bark|against fern fronds, translucent wings casting small shadows
dragonfly|sunrise closeup|a dragonfly in dawn light|on a dew laden cobwebbed stem with amber wing veins|backlit by pink sky, jewel eyes and beaded abdomen
dragonfly|yellow blossom|a dragonfly|balanced atop yellow iris petals|hovering at a yellow lotus with wings outstretched
dragonfly|blue sky|a blue dragonfly|against pale sky on a diagonal reed|seen from below, dark blue abdomen crossing a white cloud
elephant|sunset orange|a bull elephant at sunset|in profile before an orange sun, trunk lifted|facing the camera in orange dust, tusks catching light
elephant|forest rain|an Asian elephant|stepping out between dripping jungle vines in rain|spraying water from its trunk in a wet forest clearing
elephant|desert|a desert elephant|crossing pale dunes, enormous dark ears against sand|beside a dead tree on red sand, trunk reaching down
elephant|rock mountains|an elephant|emerging from behind a boulder in rocky foothills|on a granite slope with blue mountains behind its ears
fish|yellow underwater|a yellow tang|in profile against purple coral|turning above blue sand ripples, translucent yellow tail lit
fish|black white|a striped black and white angelfish|among tall aquarium plants with ribbon fins trailing|over pale coral with triangular fins spread wide
fish|water autumn|a bright orange koi fish|swimming under floating red maple leaves|curving around a copper leaf on dark pond water
fish|green water|a silver trout|resting over green river stones|moving upstream between dark green aquatic plants
fox|rain forest|a wet red fox|sheltering beneath dripping woodland ferns|walking through a forest puddle with spiky damp fur
fox|sunrise fog|a red fox in dawn fog|listening on a mound in pale golden mist|crossing a silver meadow with sunrise outlining ears
fox|desert|a fennec fox|sitting in rippled desert sand, enormous ears upright|peeking sideways from a dune hollow with pale tail curled
fox|night city|a red fox at night|crossing a wet city alley in streetlight|looking over a low garden wall, glowing apartment windows blurred behind
frog|rain green|a green tree frog in rain|clinging vertically to a wet reed|peering from a pool of droplets in a broad leaf
frog|blue black|a blue poison dart frog with black spots|walking on russet bark|crouching on a bright green frond, blue toes visible
frog|night dark|a tree frog at night|calling with throat sac inflated against dark reeds|climbing a moonlit stem, amber eyes against black sky
frog|pink blossom|a small frog|peeking from a pink lotus blossom|balanced across a curved pink petal above a pond
""")
_block("""
giraffe|sunrise fog|a giraffe at sunrise|raising its long neck above misty acacias|turning toward peach light through low dawn fog
giraffe|blue sky|a giraffe against blue sky|reaching straight up, horn tips and eyelashes clear|bending down toward the lens with ears spread wide
giraffe|rain green|a giraffe in rain|with droplets flying from its mane against green trees|standing amid wet green shrubs with soaked neck markings
giraffe|desert orange|a giraffe in arid country|crossing orange sand beneath a desert ridge|looking over an orange dune beside dry thorn bushes
goat|snow winter|a shaggy mountain goat|crossing a steep snowy pass, dark horns upright|wearing frost on its beard against a blue winter snowbank
goat|sunrise mountains|a horned goat at sunrise|outlined on a high alpine crag|standing above a valley with pink light across its flanks
goat|autumn forest|a chestnut goat|pushing through bright autumn woodland leaves|standing on a mossy stump in an amber grove
goat|desert|an ibex with long curved horns|on a warm sandstone spur in the desert|striding beside the steep wall of a red desert canyon
horse|snow winter|a dark horse in winter|pawing at deep snow, breath drifting past nostrils|tossing a snowy mane against frosted pines
horse|desert white|a white Arabian horse|trotting along a red dune ridge|turning in a sandy hollow, white tail billowing behind
horse|rain black|a wet black horse|shaking its mane in rain, water arcing outward|facing the camera over a rain washed stable rail
horse|sunset mountains|a chestnut horse at sunset|on a grassy hill against orange mountain silhouettes|drinking beside an alpine pool reflecting purple peaks
lion|sunset orange|a lion at sunset|standing in tall orange grass with mane blazing in backlight|lifting its head on a dark ridge against a huge orange sun
lion|rain|a male lion in heavy rain|shaking water from a tangled dark mane|staring through wet grass with droplets below its chin
lion|desert|a desert lion|walking along a pale dune crest, heavy tail tuft|resting by a bleached log in windblown red sand
lion|sunrise fog|a lioness in dawn mist|emerging from silver fog between thorn trees|stretching on a mound above pink morning haze
lizard|orange desert|an orange bearded dragon|flattened against desert gravel, dark spiky beard visible|standing high on forelegs atop a pale sand ripple
lizard|blue sky|a blue headed agama|on the crest of a wall beneath clear sky|in low angle view on red stone outlined by bright sky
lizard|night dark|a gecko at night|hanging upside down beneath a dim lit eave|clinging to dark glass, gold eyes and wide toe pads
lizard|rain green|a green anole in rain|on a broad wet leaf with red throat fan open|sheltered beneath a dripping green frond, tail curled
monkey|snow winter|a Japanese macaque|sitting in a steaming spring with snow on its head|walking on fresh snow beneath frost laden branches
monkey|rain forest|a wet capuchin monkey|sheltering under a giant dripping jungle leaf|gripping a vine in a rainy forest clearing
monkey|sunset sky|a monkey at sunset|silhouetted against peach sky with long tail curled around a branch|sitting high on a bare limb above a purple skyline
monkey|spring blossom|a macaque|sniffing a spray of pink cherry blossoms|looking down from a branch covered in white spring flowers
rabbit|orange autumn|a rabbit in autumn|sitting among bright orange leaves with tall ears|stretching toward a small orange pumpkin in dry grass
rabbit|snow winter|a gray rabbit in snow|bounding between blue winter shadows|peering through frosty twigs, warm ears edged in snow
rabbit|green rain|a wet rabbit|sheltering beneath green dock leaves during rain|hopping through rain soaked lawn with ears flattened
rabbit|sunrise fog|a rabbit in dawn mist|in profile against a golden foggy meadow|standing tall in pale fog with peach light shining through ears
sheep|snow winter|a woolly sheep|walking through falling snow with black face clearly defined|beside a winter fence with icicles clinging to its fleece
sheep|autumn field|a horned ram|grazing among copper leaves in an autumn pasture|standing on golden grass with red maple trees behind
sheep|fog mountains|a sheep on a misty mountainside|emerging between dark boulders|turning its head toward a pale cloud filled valley
sheep|green rain|a wet sheep|shaking its fleece in a downpour on green hills|peering through a rain slick fence beside emerald grass
snail|autumn orange|a spiral shelled snail|crossing the veins of an orange maple leaf|climbing over a cluster of tiny orange autumn mushrooms
snail|night dark|a snail at night|leaving a silver trail on dark wet pavement|stretching toward a moonlit leaf tip against blackness
snail|green rain|a snail in rain|reaching upward on a wet green stem|crossing a bed of emerald moss, shell speckled with rain
snail|sunrise closeup|a snail in dawn light|showing a glowing amber shell backlit by sunrise|crossing a dew laden branch against a peach sky
snake|green forest|an emerald tree snake|winding up a pale jungle trunk|looping over tropical leaves with its head angled down
snake|yellow black|a yellow and black banded snake|forming tight spirals on pale sand|undulating over red bark with striped tail straight
snake|night dark|a snake at night|gliding across slate in moonlight with tongue flicking|lifting its glossy head from dark leaves, reflective eyes
snake|autumn|a copperhead snake|coiled on rusty oak leaves by a dark stump|crossing a pale branch against amber autumn foliage
squirrel|autumn red|a red squirrel|climbing through red maple leaves, arched tail overhead|peering out of a hollow in copper autumn woods
squirrel|green spring|a squirrel in spring|bounding across short green lawn with tail high|gripping a thin budding twig beneath fresh green leaves
squirrel|city|a gray squirrel|on a park bench against a blurred city skyline|descending a brick wall beside an empty urban planter
squirrel|rain|a wet squirrel|huddled under a leafy canopy with tail over its head|shaking water from its coat on a rain slick rail
tiger|rain forest|a tiger in monsoon forest|turning through curtains of rain and bamboo|facing forward beneath dripping broad leaves
tiger|sunset orange|an orange tiger at sunset|wading past glowing reeds in a gold river|looking back from a ridge outlined by orange clouds
tiger|snow white|a white tiger in snow|lying among blue ice shadows with massive paws extended|striding toward the camera beneath falling snowflakes
tiger|fog forest|a Bengal tiger in mist|appearing between foggy tree trunks|crossing a shadowed forest trail with white mist behind
turtle|green underwater|a green sea turtle|surfacing beneath green waves, pale belly seen from below|gliding over seagrass with an olive shell viewed from above
turtle|sunset beach|a sea turtle on sand at sunset|moving toward orange water with flipper tracks behind|lifting its head against a pink sky, foamy tide nearby
turtle|rain forest|a box turtle|crossing a wet forest path in rain|emerging beneath dripping ferns, glossy patterned shell
turtle|yellow water|a yellow bellied slider turtle|showing its striped head above dark pond water|swimming just over the lens, yellow underside reflected at the surface
zebra|sunset sky|a zebra at sunset|with mane outlined against a copper sky|galloping across a ridge beneath purple clouds
zebra|rain field|a zebra in a rainstorm|shaking drops from its striped neck on green pasture|standing in flattened meadow grass under sheets of rain
zebra|desert|a mountain zebra in desert terrain|stepping across an orange dune|standing beside a dry riverbed among pale rock formations
zebra|fog sunrise|a zebra at dawn|emerging from cool fog with sunlight outlining both ears|standing sideways before a glowing misty plain
""")
_block("""
pelican|sunset orange|a pelican in orange evening light|landing on glowing sunset water with feet outstretched|standing beside the low sun, long pouch outlined against orange sky
pelican|fog water|a pelican in sea mist|swimming toward the lens through silver ripples|resting on a buoy above foggy waves
pelican|rain dark|a wet brown pelican|in dark rain on a rocky ledge, bill tucked low|shaking drops from its wings under a storm cloud
pelican|city|a pelican on a waterfront|balancing on a city pier against blurred high rises|sitting on stone harbor steps beneath bright urban facades
toad|rain night|a toad at night in rain|sitting in a blue puddle reflected in wet gravel|beneath a dripping fern with golden eyes lit against darkness
toad|desert|a squat desert toad|partly buried in pale sand with eyes raised|crawling beside a small cactus, dark blotches on sandy skin
toad|spring green|a spring toad|amid green moss and tiny white flowers|on a bright green riverbank beneath young fern shoots
toad|sunrise water|a toad at dawn|calling from golden pond water with inflated throat|on wet stones with peach light reflected in the shallows
wolf|winter white|an Arctic wolf in winter|with thick white coat against blue ice|standing above snow blown black rock, white tail lowered
wolf|night dark|a dark gray wolf at night|howling with its nose raised into moonlight|facing the lens on a shadowed forest path, amber eyes gleaming
wolf|autumn forest|a timber wolf in autumn|trotting past orange aspen trunks|looking over a shoulder through red forest underbrush
wolf|water rain|a wolf in rain|wading in a rippling stream, fur darkened by water|shaking droplets on a wet gravel bank beside rushing water
owl|night dark|an owl at night|peering from a shadowed barn window with moonlit white face|landing on a dark fence, broad wings edged in blue light
owl|autumn orange|a tawny owl|framed by orange autumn leaves in an oak hollow|turning sideways on a branch against copper woodland
owl|desert rock|a burrowing owl in desert country|standing tall on a red stone beside its burrow|peeking between dry rocks and pale prickly pears
owl|rain forest|a wet woodland owl|looking down through dripping fir branches|shaking rain from its feathers on a mossy tree stump
penguin|winter blue|an emperor penguin in winter|looking up against a blue glacier wall|crossing a blue ice shelf with long shadow behind
penguin|sunset beach|a penguin at sunset|walking beside the wet shoreline with a long reflected silhouette|standing on black beach pebbles with orange clouds behind
penguin|fog rock|a rockhopper penguin|on a misty basalt cliff with bright yellow crest|climbing between wet rocks in pale sea fog
penguin|green field|a king penguin on coastal grassland|striding through bright green tussocks above a bay|nestled among short green grass with both orange ear patches visible
otter|winter snow|a river otter|sliding belly first down a snowy winter bank|peeking out of a hole in snowy ice with wet whiskers
otter|autumn water|an otter in autumn|surfacing among orange maple leaves on a pond|climbing onto a copper leaf covered bank beside a stream
otter|sunrise fog|a river otter at dawn|looking out through gold mist from a floating log|swimming toward the camera through a foggy pink inlet
otter|beach rock|a sea otter|sitting on a dark beach rock with seaweed around its feet|scrambling over shingle beside a pale boulder and white surf
eagle|sunrise mountains|a golden eagle at sunrise|flying over misty mountain peaks, wings outstretched|calling from an alpine pine snag lit by early sun
eagle|winter snow|a bald eagle in winter|standing on a snowy tree stump with talons visible|lifting its wings amid falling snow above an icy lake
eagle|rain clouds|an eagle in heavy rain|tossing droplets from its head beneath storm clouds|spreading wet feathers against a gray cloud bank
eagle|autumn forest|a bald eagle|perched among bronze autumn maples|gliding low against a wall of red and gold woodland
whale|winter blue|a humpback whale in winter|surfacing alongside a blue iceberg, breath forming a tall plume|lifting a pale flipper from dark blue waves near floating ice
whale|fog water|a gray whale in sea mist|showing a mottled head through silver water|arching a barnacled back beneath a pale foggy horizon
whale|sunrise sky|a humpback whale at sunrise|raising its head vertically beneath pink sky|blowing golden spray across a dawn horizon
whale|white underwater|a white beluga whale underwater|turning its rounded forehead toward the lens below ice|in side view against blue depths with a gently curved tail
shark|blue underwater|a blue shark|angled upward from indigo depths with long hooked flippers|curving across bright blue shallows, long slim snout visible
shark|night dark|a reef shark at night|outlined by moonlit water above a dark reef|approaching a narrow shaft of light in black water
shark|rock underwater|a leopard shark underwater|threading a gap between dark lava rocks|passing over a stony seabed, black saddle markings visible from above
shark|sunrise water|a shark in shallow water at dawn|dorsal fin above a pink surface with body visible below|seen overhead in sunlit turquoise shallows edged by gold sand
dolphin|sunset orange|a dolphin at sunset|leaping in a dark arc against orange sky|breaking through an orange wave with its beak tilted up
dolphin|underwater blue|a bottlenose dolphin|gliding through shafts of light in blue water|rolling belly up beneath a sapphire surface
dolphin|beach water|a dolphin in coastal water|riding a wave parallel to a white sand beach|swimming above sandy shallows at the surf line seen from above
dolphin|sunrise fog|a dolphin in morning mist|exhaling a lit plume against dawn fog|lifting its smooth head from a pink misty bay
duck|winter snow|a mallard in winter|standing on a snow covered bank with orange feet visible|floating between snow edged ice sheets under falling flakes
duck|autumn orange|a mandarin duck in autumn|with orange sail feathers reflected in a bronze pond|on a bank of orange maple leaves, head turned back
duck|sunrise fog|a duck in dawn fog|swimming through peach reflections in silver mist|stretching wings over a foggy lake with sunlight shining through
duck|green spring|a mallard in spring|in fresh green reeds beneath white blossoms|preening its emerald head beside new lily pads
leopard|snow winter|a snow leopard|crossing a snowy mountain ledge, thick tail held level|resting above a blue winter valley, fur dusted with snow
leopard|night dark|a melanistic leopard at night|with faint dark rosettes on black fur in moonlight|looking from deep shade, gold eyes and silver whiskers
leopard|sunset orange|a leopard at sunset|stalking beneath an orange sky with curved tail|sitting on a branch against an orange sun, ears distinct
leopard|rain forest|a leopard in jungle rain|crossing a wet log under hanging vines|licking rain from its spotted muzzle between glossy leaves
raccoon|autumn orange|a raccoon in autumn|reaching from orange leaf litter toward a fallen chestnut|climbing a tree framed by copper leaves, tail visible
raccoon|snow winter|a raccoon in winter|with snow on its black mask and ears above a fallen branch|crossing a snowy yard with ringed tail dragging a line
raccoon|rain green|a wet raccoon in rain|on a mossy fence above dripping green leaves|washing its forepaws in a green woodland puddle
raccoon|spring blossom|a raccoon in spring|sniffing a low cluster of cherry blossoms|curled in an apple tree amid white flowers
""")

# Slots 12–15. Diagnostic anatomy, social behavior and less common viewpoints.
_block("""
panda|pair playing|two red pandas playing|pawing nose to nose atop a fallen trunk|rolling in dry leaves, two striped tails framing their faces
panda|standing front|a red panda standing upright|facing the camera with black forepaws lifted over its ears|front view astride a stump, white brows and dark belly exposed
panda|bright sitting|a red panda sitting in bright sunlight|grooming its striped tail on a branch|scratching its ear with a hind paw in tall grass
panda|rock water|a red panda|leaning from a mossy rock to drink from a stream|crossing a cascade on wet stones, long tail raised for balance
cat|pair|two domestic cats|touching pink noses on a window ledge, black and white coats|curled together on a linen throw, ginger and gray tails intertwined
cat|yawning front|a cat yawning toward the lens|showing a curled pink tongue between white whiskers|raising its chin slightly with eyes squeezed shut in a garden
cat|bright profile|a Siamese cat in bright profile|with blue eye and dark muzzle against a sunlit yellow wall|balancing on a white fence, narrow dark tail upright
cat|hunting|a cat stalking prey|crouched in a garden with pupils wide and ears forward|creeping along a low wall toward a fallen feather
dog|pair playing|two dogs playing|pulling opposite ends of a knotted rope, terrier and collie|chasing a yellow ball on grass with floppy ears flying
dog|jumping|a border collie jumping|catching a red flying disc in midair over a lawn|vaulting a low fallen branch, black and white paws tucked
dog|bright closeup|a smiling dog in bright sunlight|with curly apricot fur and pink tongue, close front portrait|with windblown white whiskers, shaggy eyebrows and black nose in profile
dog|swimming water|a retriever swimming|toward the camera holding a wooden stick above ripples|alongside a clear shallows bank, wet muzzle pushing a low wave
bird|pair|two small parakeets|preening each other on a twig, one yellow and one green|touching beaks on a diagonal branch, two long blue tails
bird|walking beach|a sandpiper walking on sand|probing a tide line with its narrow beak|stepping across shallow foam, long black legs reflected
bird|bright blue|a bright blue bird in sunlight|calling from a fence post with beak open|bathing in a shallow stone pool, water sparkling on blue wings
bird|hunting water|a kingfisher hunting|diving beak first through a pool surface|emerging above a creek with a small silvery fish
butterfly|many|a dense cluster of monarch butterflies|covering a pine bough with overlapping orange wings|gathering on wet sand, several upright wings forming a fan
butterfly|profile rock|a butterfly on a rock in profile|with a folded wing showing a large peacock eyespot|reaching into a damp crevice with a long tongue, scalloped brown wings
butterfly|bright yellow|a yellow butterfly in strong daylight|with black striped wings flat against a red flower|taking off above white gravel, sun shining through lemon wings
butterfly|green closeup|a butterfly in macro view|with leaf green folded wings, eyes and curled tongue on pale bark|with clear glasslike wings perched on a bright green tendril
bear|pair|two grizzly bears|touching noses on a riverbank|standing upright opposite one another in a clearing, massive paws raised
bear|hunting water|a brown bear catching salmon|sweeping a paw into foaming rapids|closing its jaws around a leaping silver fish above a cascade
bear|bright rock|a bear in bright sunlight|scratching its back upright against a granite boulder|shaking dust from blond fur on a broad red rock
bear|yawning closeup|a yawning bear|showing a broad pink tongue and large incisors from the side|with jaws open wide toward the camera, round ears against pines
bee|flying sky|a honeybee in macro flight|hovering against blue sky with full orange pollen baskets|approaching the lens beneath pale clouds, six legs tucked
bee|black closeup|a black carpenter bee in macro view|on a wooden surface, glossy abdomen and violet wing reflections|peeking out from a round tunnel in pale wood
bee|bright orange|a bee in brilliant sunlight|on orange blossom stamens with antennae raised|carrying orange pollen across a sunlit white petal
bee|water|a honeybee drinking|at a shallow waterline with feet planted on wet stone|from a clear bead of water hanging off a curved leaf
cow|pair|two dairy cows|standing nose to nose across a low fence|walking side by side along a field edge, contrasting piebald patterns
cow|water|a cow drinking|with broad pink nose reflected in a pond|leaning over a round water trough, drops falling from chin
cow|bright white|a white cow in bright daylight|against a vivid blue sky, long horns held level|flicking its tail in a field of yellow flowers
cow|running|a brown cow running|down a gentle green slope with ears flopping|across a dusty farmyard, hooves kicking up straw
deer|pair|two antlered stags|locking branching antlers in a grassy clearing|facing opposite ways beneath hazel trees, overlapping brown flanks
deer|running|a deer running|toward the camera with ears tilted back and nostrils wide|across a stony hillside with white tail raised
deer|bright profile|a red stag in bright side view|lifting its head to bellow against a blue sky|rubbing velvet antlers along a sunlit tree trunk
deer|water swimming|a deer swimming|with branching antlers above a dark lake, wide wake|across a reed lined inlet, nose tilted above gold ripples
dragonfly|flying blue|a blue dragonfly flying|toward the lens above a dark pond with legs folded|parallel to a green reed, long blue abdomen perfectly level
dragonfly|green closeup|a green dragonfly in macro view|with enormous faceted eyes and fine black legs on pale wood|seen from overhead, emerald segments and four lace wings over sand
dragonfly|bright orange|an orange dragonfly in bright sun|with transparent wings casting four distinct shadows on a stone|perched on a white bud with tail raised vertically
dragonfly|red water|a red dragonfly|dipping its abdomen into blue water with delicate concentric rings|skimming a reflective pond, scarlet body mirrored below
elephant|pair|two adult elephants|intertwining trunks against pale sky|walking flank to flank through a shallow river, ears overlapping
elephant|closeup|an elephant in close portrait|showing wrinkled eye, long eyelashes and sweeping tusk against forest|raising the curled tip of its trunk beside a broad ear
elephant|bright playing|a playful elephant in bright sun|blowing a fountain of water over its back|throwing pale dust across one shoulder with curled trunk
elephant|swimming water|an elephant swimming|with only eyes, ears and raised trunk above a river|paddling in clear water seen from overhead, enormous ears spread
fish|pair|two ornamental koi fish|circling head to tail over dark pond gravel|meeting nose to nose, one orange and one white in clear water
fish|yellow black|a tropical butterflyfish with yellow and black stripes|turning sharply above a red coral fan|presenting its round flat flank against plain blue water
fish|bright blue|a bright blue fish in sunlight|with a yellow tail against a sunlit coral shelf|darting through white underwater sunbeams, cobalt scales flashing
fish|rock underwater|a fish resting underwater|with speckled fins spread on a rounded river stone|peeking out from a narrow rock crevice on a green reef
fox|pair playing|two red foxes playing|rearing toward one another in bright grass|chasing each other around a stump with white tail tips high
fox|running field|a red fox sprinting|toward the camera in a wildflower field|across pale harvested stubble with bushy tail streaming
fox|bright white|a white Arctic fox in bright daylight|looking up from dark volcanic rock, fluffy ears upright|standing on tundra among tiny purple flowers, white plume tail visible
fox|yawning|a red fox yawning|with eyes shut and narrow muzzle raised above gold grass|lying on a fallen branch with pink tongue curled out
frog|pair|two small frogs|facing one another on a round lily pad|side by side peering over a mossy stream bank
frog|swimming underwater|a frog swimming underwater|seen from above with webbed hind feet splayed against brown gravel|approaching through green pond weeds with legs folded
frog|bright yellow|a bright yellow frog in sunlight|climbing a black stone with all toes visible|turning sideways on a shadowed red leaf, dark eyes gleaming
frog|orange closeup|a red eyed tree frog in macro view|with orange toes gripping a waxy leaf edge|with scarlet irises and orange feet resting on a pale twig
""")
_block("""
giraffe|pair|two giraffes|crossing their long necks in an X against blue sky|rubbing spotted cheeks with ears held wide
giraffe|running|a giraffe running|in a long swinging stride across dry grass|down a sandy slope with black tail lifted
giraffe|bright profile|a giraffe in bright profile|with large dark patches and short stiff mane against pale sky|curling its tongue toward its nose in sunlight
giraffe|blossom spring|a giraffe among spring flowers|reaching over a spreading tree crowned with yellow blossoms|looking through a spray of pale pink acacia flowers
goat|pair|two horned goats|bracing their foreheads together on a hillside|peering over a barn gate, one white and one brown
goat|standing front|a goat standing face on|with spiraled horns and white beard on a low stone wall|on a wooden platform with long drooping ears framing its face
goat|bright field|a goat in bright pasture sunlight|scratching its jaw with a raised hind hoof|balanced upright on a fallen orchard tree
goat|running|a goat running|across a strip of green grass with ears bouncing|down a dry slope kicking up dust behind its hooves
horse|pair|two horses|touching muzzles across a fence, one gray and one black|standing cheek to cheek with wind tangled manes
horse|running water|a galloping horse|coming through river shallows with a fan of spray|racing across a shining wet shoreline, dark reflection beneath
horse|bright standing|a horse standing in bright sunlight|on hind legs with mane flying against clear sky|squarely on all four legs with flowing flaxen mane on green turf
horse|playing|a playful young horse|rolling on its back in a dusty paddock, legs curled|bucking on a grassy slope with tail fanned upward
lion|pair|two lions|rubbing heads together, lioness beside a heavy dark mane|lying side by side with forelegs crossed on warm stone
lion|closeup front|a male lion facing the lens|with pale amber eyes surrounded by a dark shaggy mane|with lips parted in a roar, white chin and golden whiskers lit
lion|bright rock|a lion in bright midday light|standing on an ochre boulder with mane blowing sideways|climbing down a rock face with powerful forepaws spread
lion|water|a lioness|lapping from a pool with chin reflected below|wading across shallow water, droplets on whiskers
lizard|pair|two lizards|lying parallel on a warm sandstone wall, tails curled apart|facing one another on a branch with throat fans spread
lizard|water swimming|a swimming iguana|with spiny back above the sea, long tail undulating|paddling above clear rocky shallows seen from high overhead
lizard|bright yellow|a yellow leopard gecko in bright light|climbing pale bark with spotted tail held high|lying on dark slate with wide eyes and pink toes
lizard|front standing|a frilled lizard standing face on|with a broad circular orange ruff fully open|on upright hind legs with forefeet raised against pale grass
monkey|pair|two macaques|grooming one another on a broad branch|looking in opposite directions from a stone ledge, shoulders touching
monkey|playing|a playful capuchin monkey|hanging by one arm and reaching toward the lens|swinging beneath a vine with curved tail wrapped overhead
monkey|bright green|a small monkey in bright jungle light|framed by two broad green banana leaves|walking along a green mossy log with tail upright
monkey|yawning|a macaque yawning|with head tilted back in a warm spring|leaning against a stone wall with long canines visible
rabbit|pair|two rabbits|touching noses in a patch of clover|huddled in hay, one black and one white with upright ears
rabbit|running field|a rabbit running|along a field path with hind legs stretched behind|toward the lens through daisies, ears flying out
rabbit|bright closeup|a rabbit in bright close portrait|showing a twitching pink nose, long whiskers and soft gray fur|looking upward with sunlight shining through one tall ear
rabbit|black sitting|a black rabbit sitting|alert against a pale garden wall, ears perfectly upright|on golden straw, one floppy ear falling across its cheek
sheep|pair|two sheep|standing nose to nose under a stone arch|leaning over a wooden rail, black face beside pale face
sheep|running|a woolly sheep running|toward the camera with thick fleece bouncing|across a dirt track with front feet stretched forward
sheep|bright white|a white sheep in bright sun|standing in vivid green pasture, soft curls rimmed with light|rubbing its shoulder against an old wooden post
sheep|jumping|a sheep jumping|over a small drainage ditch between fields|from a low rock ledge into a grassy meadow
snail|water|a pond snail|crawling up a submerged stem near the waterline|gliding across a dark river stone in clear shallow water
snail|profile forest|a forest snail in profile|reaching across a gap between two fallen twigs|climbing the underside of a broad mushroom cap
snail|bright yellow|a bright yellow banded snail|in direct sun on a pink petal with its shell casting a shadow|backlit on a dark green blade of grass
snail|white beach|a white spiral sea snail|on dark wet beach pebbles, foot extended|creeping over striped sand with a thin wash of foam behind
snake|swimming water|a swimming grass snake|with yellow collar just above a reflective stream|forming an S in shallow pond water viewed from above
snake|orange profile|an orange corn snake in profile|with scarlet saddles stretching from a hollow log|curving along the edge of a pale boulder, tongue out
snake|bright green|a green vine snake in bright light|reaching between branches, pointed head and round eye clear|looping round a sunlit red flower stem
snake|pair|two garter snakes|twined in a loose braid across sunlit stones, two heads visible|facing one another beside a tuft of dry grass
squirrel|pair|two squirrels|facing each other around a pine cone|climbing opposite sides of the same trunk, tails pointing down
squirrel|running field|a gray squirrel running|low over a lawn, tail stretched straight out|bounding through a flower field with front paws tucked
squirrel|bright rock|a ground squirrel in bright sun|standing upright on a dark boulder with paws together|stretching out flat across pale rock in desert light
squirrel|eating green|a red squirrel feeding|gnawing a green pine cone on a branch|chewing a green walnut held between its paws in grass
tiger|pair|two tigers|touching striped foreheads in long grass|wading side by side through a shallow pool
tiger|jumping|a Bengal tiger leaping|over a broad fallen log, front paws thrust forward|across a jungle stream with striped tail extended
tiger|bright closeup|an orange tiger in bright light|showing sharp green eyes and white cheek fur from close range|pressing its nose to a sunlit tree trunk, long whiskers visible
tiger|swimming water|a tiger swimming|looking straight ahead with ears just above green water|crossing a wide river, wet striped back trailing a wake
turtle|swimming profile|a hawksbill turtle swimming in profile|with hooked beak close to a coral fan|silhouetted against turquoise water with patterned foreflipper raised
turtle|walking forest|a land turtle walking|over damp brown leaves beneath ferns|under an arch of tree roots, one clawed foot braced
turtle|bright orange|an orange spotted box turtle in bright light|extending a patterned neck from a high dark shell|climbing a sunlit bank with orange scales and black claws
turtle|resting water|a sea turtle at rest|nestled in white sand beneath clear shallow water|tucked under a submerged shelf of mottled coral
zebra|pair|two zebras|touching striped noses in a meadow|standing head to tail, each chin resting on the other's back
zebra|walking road|a zebra walking|across an empty dusty road from the side|straight down a pale track between low thorn trees
zebra|bright closeup|a zebra in bright daylight|turning one glossy eye toward the lens with striped ears upright|showing a close view of stiff mane and striped neck against blue
zebra|playing|a playful zebra|rolling on its back in loose sand with hooves bent|kicking its hind legs into the air with tail flying
""")
_block("""
pelican|pair|two pelicans|crossing long bills as they turn toward one another|sitting side by side on neighboring dock posts
pelican|swimming front|a white pelican swimming toward the lens|with a centered yellow bill cutting a dark reflection|with wings slightly spread, water rolling around its breast
pelican|bright flying|a pelican in bright sunlight|lifting from blue water with webbed feet still splashing|gliding sideways with a crisp wing shadow on pale sand
pelican|closeup yellow|a pelican in close side view|stretching its large yellow throat pouch beneath a raised bill|preening white breast feathers with the tip of its yellow beak
toad|pair|two common toads|facing each other across a wet leaf|nestled together in a shallow hollow, backs showing different mottled patterns
toad|swimming underwater|a toad swimming underwater|paddling between pale green stems with hind toes spread|rising from a gravel bottom, pale throat and copper eyes clear
toad|bright orange|a bright orange toad in sunlight|crouched low on black volcanic rock, granular skin in sharp detail|climbing a green mossy bank, tiny dark eyes outlined
toad|spring water|a calling toad in spring|with its vocal sac inflated above a reflective pool|sideways among flowering marsh plants with bulging throat
wolf|pair|two gray wolves|standing shoulder to shoulder, one higher on a ledge|touching noses in a clearing with tails lowered
wolf|blue closeup|a wolf in close portrait|with icy blue light on dark facial fur and pale eyes|looking back against blue dusk with pointed ears in focus
wolf|bright field|a wolf in bright grassland|stretching its forepaws forward in sunshine|standing on a mound with tall grass brushing its legs
wolf|hunting forest|a timber wolf tracking prey|nose lowered to tracks in soft woodland earth|crouching low behind a fallen spruce, ears aimed forward
owl|pair forest|two tawny owls in woodland|looking out of adjacent holes in an ancient oak|facing each other on a mossy branch with round faces touching
owl|flying night|an owl flying at night|wings curved around its bright face in blue moonlight|sweeping sideways past dark trees with lit wing edges
owl|bright yellow|an owl with bright yellow eyes|bobbing its head sideways in direct sunlight|looking back over spotted feathers against a bright stone wall
owl|standing rock|a little owl standing on a rock|with long legs straight and head tilted|gripping a narrow limestone edge with talons and looking down
penguin|pair baby|an emperor penguin and its fluffy chick|touching beaks on the ice|with the chick nestled against the adult's orange feet
penguin|many|a compact group of penguins|huddled face to face in falling snow|marching in single file past a blue ice wall, nearest bird dominant
penguin|bright closeup|a king penguin in bright close portrait|showing a golden ear patch and a long black bill from the side|turning its head downward to groom orange breast feathers
penguin|resting beach|a penguin resting on a beach|lying on its belly by a line of kelp|sitting back on its heels with both orange feet pointed forward
otter|many water|a small family of otters|poking three whiskered heads above a blue pool|swimming together through green reeds, ripples crossing
otter|swimming underwater|a river otter swimming underwater|twisting through bubbles with a long sleek tail|paddling toward the lens above smooth round stones
otter|bright standing|a river otter standing upright in sunlight|on a weathered stump, front paws held to its chest|at the river edge with bright wet whiskers and low tail
otter|yawning|a river otter yawning|on a mossy bank with pink tongue extended|stretching on a pale log, tiny teeth and round ears visible
eagle|front closeup|a bald eagle looking directly at the camera|with symmetrical pale eyes above a hooked yellow beak|ruffling its white neck feathers against a black background
eagle|flying sunset|an eagle flying at sunset|with wings raised in a V against golden clouds|sweeping across a pink sky with spread tail and dark wing tips
eagle|bright standing|an eagle standing in sunshine|on a driftwood snag with golden talons lit|on green turf drying broad wings in bright light
eagle|hunting field|a golden eagle hunting in grassland|stooping above a field with long wings folded back|landing talons first in pale grass with wings spread high
whale|closeup|a humpback whale at close range|showing one curious eye, knobbly jaw and barnacles above waves|lifting a broad ridged head from a calm sea beside its reflection
whale|swimming underwater|a blue whale swimming underwater|gliding toward a shaft of light, broad flat head and mottled skin|passing diagonally below the lens with a long tapering blue back
whale|bright water|a humpback whale in bright sunshine|slapping a long white flipper into a clear sea|rolling sideways through sparkling blue water with throat grooves exposed
whale|playing jumping|a young whale playing|jumping clear of the water in a sideways twist|breaching belly up through spray, short fins raised
shark|many underwater|a small school of hammerhead sharks|moving toward the lens in staggered formation|circling a pale reef shelf, broad heads and long tails seen from above
shark|sky water|a great white shark at the waterline|with its dorsal fin cutting waves below cloudy sky, split surface view|rising snout first above the waves beneath blue sky
shark|bright underwater|a whale shark in clear sunlit water|with a broad flat head and rows of bright white spots|gliding above the camera, white spotted flanks in sunbeams
shark|water beach|a blacktip reef shark near a beach|cruising through clear shallow water above white sand ripples|turning in a narrow turquoise channel beside a sandy spit, overhead view
dolphin|many|a small pod of dolphins|surfacing together in a row, several curved dorsal fins|swimming below the camera in a tight formation over bright sand
dolphin|swimming profile|a dolphin swimming in profile|just beneath a silver surface, tail curving downward|above purple coral, long beak aimed upward
dolphin|bright water|a dolphin in sunlit water|rolling onto its side with one flipper raised|surfacing through bright sparkling foam with a curved dark back
dolphin|jumping pair|two dolphins leaping together|in parallel arcs above a blue swell|arching toward one another with tails trailing scattered drops
duck|pair baby|two ducklings|following each other across rippled water|nestled together in grass, yellow heads touching
duck|flying water|a duck taking flight|running over a pond with a trail of splashes|just above a lake with webbed feet drawn up and wings raised
duck|bright closeup|a mallard in a sunlit close portrait|with emerald feather sheen beside its yellow bill|looking over its shoulder, bright blue wing bar visible
duck|resting beach|a duck resting by a sandy shore|sitting on pale sand with folded wings|preening a breast feather beside shallow foam
leopard|pair|two leopards|rubbing their spotted cheeks together|walking shoulder to shoulder past pale rocks
leopard|jumping|a leopard leaping|from a tree branch toward the ground with paws spread|across a stream with hind legs extended and tail curved
leopard|bright profile|a leopard in bright sunlight|showing sharp rosettes along its flank in profile|in head profile with whiskers lit against blue sky
leopard|water|a leopard drinking|with pink tongue touching its reflected muzzle|crouching on a riverbank with long spotted forelegs braced
raccoon|standing front|a raccoon standing upright|facing the camera with black paws held to its chest|looking forward from a low stump with ringed tail across its feet
raccoon|walking profile|a raccoon walking in profile|along a split rail fence with tail held straight|across damp sand with tiny handlike tracks behind
raccoon|bright water|a raccoon beside water in bright sunlight|shaking its wet forepaws above a sparkling brook|peering into a clear pool with its mask reflected below
raccoon|yawning|a raccoon yawning|at the opening of a tree hollow with teeth visible|stretching on a broad branch, eyes squeezed shut and tongue curled
""")
