"""Hand-written offline photo curriculum for the private Scenes student.

Every row is one conditioned slot. Two separately seeded views share the cue
labels before the first pipe. Cues describe the training prompt, never proof
of the actual visual result. Existing groups 0 to 3 retain their exact plans.
"""

LABELS = (
    'waterfall mountain forest beach sunset bridge castle lake lighthouse '
    'windmill house church city temple desert rainbow cave iceberg moon '
    'tree river garden volcano balloon'
).split()

_EXTRA = {'volcano', 'balloon'}
_EXTRA_CUES = set('rain autumn spring fog desert space aerial storm winter summer night aurora'.split())

# Focal descriptions vary individually. Only the photographic medium and
# lens vocabulary are shared. The first part always describes the scene.
_PLATES = {}

_PLATES['volcano'] = """
single clouds|a steep dark volcano erupting into a bright sky above a green island, dense ash columns lit from the left|a solitary conical volcano over a coastal plain, a tall cauliflower plume spreading into gray clouds
night dark|a volcano at night with a scarlet lava stream zigzagging down black slopes under stars|a black volcano silhouetted at night by a fountain of incandescent sparks, red lava branching down the cone
mountains snow winter|a snow coated volcano lifting a thin plume above a frozen chain of winter mountain ridges|a smoking volcano with a jagged snowy rim framed by two dark winter peaks, cold sunlight
aerial water|a near vertical aerial view of a volcano with a bright jade crater lake and a ragged circular rim|a volcano viewed from an aircraft above its ash slopes, a milky turquoise pond inside the steaming summit
sunset orange|an erupting volcano against a glowing orange sunset, lava catching on the ridges above a coastal town|a sharply outlined volcano at sunset with windswept ash and orange light filtering below its long plume
forest green|a tall jungle volcano rising through dense green palm forest, vapor curling out of the summit|a steaming volcano viewed above sunlit emerald rainforest, strips of black basalt cutting the canopy
beach water|a smoking island volcano above a dark sand beach with white breakers and a rocky headland|an active volcano on a rugged shore over a crescent beach of black sand, clear sea against fresh lava rock
closeup red|a tight telephoto view of the crater of a red hot erupting volcano, molten rocks hanging in midair|an active volcano summit broken open by red lava fountains and spatter
fog|a dark volcano breaking out of low fog, its sunlit vent releasing winding steam|a smoking volcano emerging through a rolling fog bank at dawn, the upper ridges cut by deep gullies
wide desert|a high desert volcano above a sweep of barren ochre gravel, a white steam plume stretching across the panorama|a wide view of an isolated volcano rising from a desert of pale pumice and salt, ridged cone in strong sun
rain storm|a volcano in tropical rain under a thunderstorm, a bright shaft of light picking out falling ash on its flank|a steep volcano under a storm cloud with heavy rain streaks to one side, a pale ash plume visible in front
spring blossom|a smoking volcano rising sharply above a spring meadow of blue lupine flowers, snow melting from its crown|a distant snow streaked volcano above pink spring orchard blossoms, a narrow column of steam in bright air
many wide|a broad view along a chain of smoking volcano cones on a rust colored plateau under broken cloud|a panorama of three volcanic peaks, the nearest volcano sending up a soft plume beside smaller cinder cones
blue sky|a perfect black volcano cone with a bright white vapor trail high against a clear blue sky|a rugged Vesuvius shaped volcano under clean cobalt skies with chalk white smoke escaping a side vent
aurora night|a dark Icelandic volcano glowing with red lava beneath green aurora ribbons at night|a steaming volcano outlined under the northern lights at night, glowing lava on the snow and a green aurora overhead
summer bright|a sunlit volcano with a deep crater and summer grass on its lower slopes, sharp lava scars on the ridge|a bright summer view of a volcano over terraced farms, ash gray summit steaming against the light
"""

_PLATES['balloon'] = """
single bright|one colorful striped hot air balloon in full view, woven basket suspended over sunlit rolling meadows|one large patchwork hot air balloon with a hanging basket drifting through clear daylight above green foothills
many aerial|an aerial view across many inflated hot air balloons above ridged valleys in Cappadocia at sunrise|a high aerial photograph of a hot air balloon festival over pale rock spires, dozens of floating colored envelopes at different heights
sunset orange|a round orange hot air balloon above a dark valley at sunset, the low sun lighting the side of its basket|an orange and cream hot air balloon floating across the peach glow of sunset, long evening shadows on farmland
desert flying|a striped hot air balloon flying just above the crest of an ochre desert dune, low raking sunlight|a hot air balloon in flight over folded desert sand dunes with its small round shadow visible far below
mountains winter snow|a red hot air balloon framed between snow covered winter mountain peaks above a frozen village|a tall hot air balloon floating over white Alpine ridges in winter with a tiny basket in crisp sunlight
water blue|a blue hot air balloon reflected almost perfectly in a still lake, reeds at the shore|a cobalt blue hot air balloon over a turquoise reservoir, the basket just clear of its rippled reflection
fog|a yellow hot air balloon emerging from white fog pooled in a dark wooded valley|a bright patterned hot air balloon above a sea of dawn fog with only a ridge visible behind the basket
night dark|a fully inflated hot air balloon glowing from the burner at night, ribs bright against a dark field|a hot air balloon illuminated like a lantern at night above a launch meadow under deep indigo skies
spring field blossom|a hot air balloon sailing over a spring field of yellow rapeseed flowers and a patchwork of fresh green crops|a striped hot air balloon very low over a spring meadow full of red poppies and white blossoms
city|a hot air balloon floating above the ochre roofs of a hillside city with a square tower and narrow lanes|a colorful hot air balloon seen above glass city towers, a bridge and a river below it in clear morning light
closeup red|a close view of a red hot air balloon with a bright flame reaching into the fabric and a wicker basket|a tight upward view of a red striped hot air balloon, curved fabric panels leading down to the burner and suspended basket
beach summer|a yellow hot air balloon drifting along a bright sandy beach beside the turquoise sea on a clear summer morning|a hot air balloon floating beside a coastal bluff over a long summer beach with curling white waves
forest autumn|a patterned hot air balloon rising over a thick woodland canopy of orange and scarlet autumn leaves|a hot air balloon seen above an autumn forest of gold larches, the basket outlined against a dark ridge
purple sky|a purple hot air balloon with pale vertical panels and a tiny basket against wide clear blue skies|a violet hot air balloon with a cream diamond pattern rising into a clean blue sky above a distant plain
wide clouds|a panoramic view of a bright hot air balloon over fields under huge white summer clouds, a long river beyond|a wide landscape of chalk cliffs and a single hot air balloon below towering cumulus clouds
green road|a lime green hot air balloon skimming above a curving rural road running between hedges|a green and white hot air balloon over a winding asphalt road through rolling green pasture, bright afternoon sun
"""

_PLATES['waterfall'] = """
aerial water|a horseshoe waterfall from the air, luminous spray tracing a curve through dark green water|an aerial view straight down a wide white waterfall spilling into a misty circular gorge
autumn orange|a fan shaped waterfall among orange maple trees in an autumn glen|a narrow waterfall emerging between black rocks and copper orange autumn foliage
fog|a waterfall plunging almost vertically out of a high fog bank above a basalt gorge|a tall silver waterfall disappearing into soft morning fog in a redwood valley
rain green|a tropical waterfall in warm rain with glistening green ferns and slick rock|a rushing waterfall under heavy rain in a deep green gorge, beads of water on foreground leaves
summer blue|a pale waterfall dropping into a vivid blue Caribbean swimming hole in summer sun|a summer waterfall staircasing down chalky terraces into cobalt blue pools
desert|a waterfall pouring from a notch in a red desert canyon into an oasis|a thin desert waterfall cutting a dark stripe into pale sandstone above a rocky pool
sunset pink|a coastal waterfall dropping into the sea through pink sunset light|a broad waterfall catching a rose pink sunset on its white spray above a dark ravine
spring blossom|a spring waterfall on a limestone bluff framed by flowering dogwood branches|a tumbling waterfall seen through white cherry blossoms in a fresh spring valley
storm clouds|a mighty waterfall surging over a black plateau beneath dense storm clouds|a waterfall swept sideways by strong winds under layered slate thunderclouds
winter aurora night|an Icelandic waterfall flowing between ice shelves under green aurora curtains on a winter night|a moonlit waterfall and a halo of frozen spray beneath a winter night sky alive with northern lights
closeup white|a close view of a white waterfall breaking into long silvery threads over dark moss|a close waterfall detail with a curling lip of white foam and the green rock face behind it
many wide|a wide panorama of several parallel waterfall ribbons crossing a tropical cliff|a broad limestone escarpment with many waterfalls descending in steps across its face
"""

_PLATES['mountain'] = """
autumn forest|a single massive granite mountain above a forest of golden autumn larch|a sharp bare mountain crest rising out of a valley of red and yellow autumn maples
fog|a dark mountain spire pushing through a low bank of fog at first light|a mountain summit emerging from a blanket of fog with only the highest ridges exposed
aerial wide|a wide aerial view down the spine of a jagged mountain range with glaciers on each side|a mountain panorama from a small aircraft, snow streaked summits receding in overlapping lines
storm clouds|a storm sweeping around a steep mountain face with slashes of sunlight between charcoal clouds|a pyramidal mountain peak with lightning in a storm cloud off its shoulder
desert red|a red sandstone mountain rising out of a desert of pebbles and dry salt flats|a rust red desert mountain with folded strata lit by early morning sun
spring blossom|a high mountain framed by pink almond blossoms in a terraced spring orchard|a snowcapped mountain above an open spring pasture of yellow wildflowers and purple blooms
aurora night|a black triangular mountain below sweeping bands of green aurora at night|a moonlit mountain ridge in the far north beneath a bright violet and green night aurora
summer field|a steep mountain above a high summer meadow striped with a trail and long grass|a rugged gray mountain soaring over a bright summer field with hay bales at the edge
winter blue|a mountain of blue glacial ice and fluted snow flanks under a cold winter sky|a deep blue winter twilight on a mountain peak cut by a gleaming white icefall
closeup|a tight telephoto view of a mountain summit with clearly separated needlelike granite pinnacles|a close view of a sunlit mountain face revealing cracks and bands of dark stone
rain|a mountain view across a passing curtain of rain, the summit lit against silver rain streaks|a mountain headwall behind a green valley with sheets of rain in the middle distance
green sky|a green mountain ridge rising sharply into clear cobalt sky, deep ridges of tropical vegetation|a velvet green mountain cone under clear sky above a steep terraced valley
"""

_PLATES['forest'] = """
fog green|a green forest of ancient mossy beech trees half hidden in low white fog|a lush tropical green forest with white fog between enormous tree ferns and dark trunks
spring blossom|a forest carpeted with bluebells and tiny white spring blossoms under fresh leaves|a light spring forest of silver trunks with pink flowering shrubs beneath the canopy
water|a forest of tall redwoods enclosing a small sunlit stream edged with sword ferns|a flooded cypress forest of flared trunks reflected in mirror still brown water
aerial autumn|an aerial view of a forest canopy woven from red and gold autumn leaves|an overhead autumn forest with tall green pines among crimson hardwood crowns
summer bright|a bright summer forest of lime green birch leaves shimmering against chalk white bark|a sunlit summer eucalyptus forest with tall peeling trunks and deep bronze leaf litter
winter fog|a winter forest disappearing into pale fog with frosted branches crossing a narrow trail|a dense winter pine forest of ice coated needles against a bank of silver fog
rain|a tropical forest in monsoon rain with glistening leaves and sheets of water in sunlight|an oak forest in steady rain, shiny bark on dark trees and ripples in a puddled path
mountains wide|a wide panorama of dark evergreen forest climbing the slopes of a mountain gorge|a vast green forest under a serrated mountain ridge with sunlight in the valley
night aurora|an upward view through a spruce forest at night into luminous curtains of green aurora|a dark boreal forest at night beside a clearing under the violet northern lights
road|a narrow dirt road twisting between the immense trunks of a redwood forest|a straight empty road under a green forest canopy forming a natural tunnel
sunset red|a pine forest backlit by a red sunset between close vertical trunks|a broadleaf forest with deep red sunset rays cutting diagonally through the boughs
closeup|a close forest view of tangled old roots and rich moss below steep weathered trunks|a close forest scene of peeling paper birch bark in front of layers of slender trees
"""

_PLATES['beach'] = """
black|a black volcanic sand beach with white lace surf breaking at a jagged sea stack|a silky black beach curving around green coastal cliffs, sharp lines of foam on the shore
aerial summer|a wide summer beach from a plane showing striped umbrellas beside pale aquamarine shallows|a high aerial view of a narrow coral beach between lush palms and sparkling summer reefs
winter snow|a winter beach with snow on the sand and foamy gray waves under clean northern light|a snowy beach below frozen sand dunes in winter, clear ice scattered at the tideline
fog|a beach of wet sand disappearing into sea fog, dark stacks reflected in the shallows|a quiet beach at low tide with the far headland softened by rolling ocean fog
storm|a large curling wave exploding on a pebbled beach in a gray coastal storm|a narrow tropical beach in a storm, palms bent by high wind and blown spray
pink bright|a bright beach of powder pink coral sand and crystalline shallow water|a sunny pink sand beach and pink shell fragments at the edge of translucent waves
night aurora|a northern beach washed by dark waves under a sweeping green aurora at night|an arctic beach of wet stones reflecting violet northern lights on a clear night
spring blossom|a beach beneath coastal dunes covered in bright purple spring flowers|a soft sandy beach beyond a bank of white spring blossoms and beach grass
wide mountains|a panoramic white beach beneath towering green mountain walls in a secluded cove|a long wide beach backed by sharp coastal mountains, whitecaps receding to the horizon
rain|a long beach under warm tropical rain with rippling puddles and bright surf|a deserted beach where an approaching curtain of rain moves across sunlit water
closeup|a close ground level beach photograph with tiny fan shells and a foamy wave at their edge|a close beach view of rounded stones shining beneath a thin wash of clear seawater
water green|a curved beach of bright sand around a sheltered basin of emerald water|a golden beach framed by two rocky points, striped green sea with translucent crests
"""

_PLATES['sunset'] = """
beach water|a vivid sunset on a sandy beach with the solar disk touching the waves and mirrored in wet sand|a golden sunset seen across lines of surf on a beach framed by dark palm fronds
desert|a desert sunset over crossing dune ridges, the sun a copper disk through dusty air|a brilliant sunset behind flat desert mesas and long purple shadows across a salt pan
forest|a forest sunset with the sun just above a dark line of pines, warm shafts through the trunks|a glowing sunset framed by oak branches over a distant belt of forest
storm rain|a blazing sunset shining through rain beneath the edge of a departing thunderstorm|an orange sunset behind a storm front with bright rain curtains on the horizon
winter snow|a winter sunset with a low yellow sun reflected on a snow covered plain|a winter sunset above a frozen inlet with pink snowbanks catching the last light
fog|a large red sunset disk sinking into dense fog, layers of tree silhouettes below|a sunset shining through golden fog over distant low hills, pale orange sun sharply outlined
purple pink|a radiant pink sunset between violet layers of cloud reflected in tidal pools|a purple and pink sunset streaked with copper light above a calm lagoon
field summer|a rich summer sunset over a golden wheat field, stalks outlined against the sun|a summer sunset behind a low windbreak on a grass field with hay bales in silhouette
wide aerial|a panoramic sunset from above a sea of clouds, the sun balancing on a distant horizon|a wide aerial sunset view across a winding delta with orange channels reflecting the sun
road|a sunset aligned with a long empty highway, its yellow line pointing towards the sun|a copper sunset seen above a curving hill road with glowing edges and distant haze
closeup red|a close telephoto sunset with a huge red sun crossing the horizon behind thin cloud stripes|a close sunset view of the deep scarlet sun sinking into a sharp dark ocean line
spring blossom|a spring sunset between flowering cherry branches with orange light around each blossom|a glowing sunset above spring fields of pink blossoms, solar disk just above the orchard
"""

_PLATES['bridge'] = """
fog|a red suspension bridge towering through dense coastal fog, cables disappearing into white air|a steel cable bridge emerging through a bank of fog over a deep blue bay
city sunset|a stone arch bridge spanning a river through an old city at sunset, lamps reflected in copper water|a steel bridge silhouetted against a tall city skyline at sunset with lights along the span
aerial blue|a high aerial view of a long white bridge curving across intense blue ocean shallows|a narrow road bridge seen from an aircraft over a vivid blue channel between two islands
winter snow|a red covered wooden bridge in winter snow across a partly frozen creek|a snowy stone bridge over an icy river in a bare winter woodland
storm clouds|a suspension bridge stretching across a strait as a wall of storm clouds gathers over its pylons|a stone arch bridge crossing a wild gorge under heavy thunderclouds with a shaft of light on the arch
spring blossom|a small red arched bridge between banks of flowering cherry trees in spring|a white wooden bridge over a quiet garden stream beneath branches of pink spring blossoms
green summer|a rope suspension bridge dipping between steep walls of green tropical foliage in summer light|a long narrow wooden bridge crossing a green rice valley in the height of summer
front road|a centered frontal view down the road over a steel truss bridge, triangular girders framing the horizon|a frontal road view through the tall stone towers and curved suspension cables of a bridge
desert|a steel arch bridge spanning a narrow cleft in a rust colored desert canyon|a concrete bridge soaring between dry desert plateaus above a green river far below
rain night|a modern city bridge in night rain with blue cable lights reflected along the pavement|a river bridge with warm lamps glowing through rain at night, wet stone railings in the foreground
autumn orange|a red timber covered bridge behind branches of brilliant orange autumn leaves|a graceful stone bridge with three arches and bright orange autumn foliage on either bank
closeup white|a close photograph of a white cable stayed bridge with sweeping cables against a deep blue sky|a close view of white painted steel arches and rivets curving over a bridge deck in strong daylight
"""
_PLATES['castle'] = """
night dark|a floodlit stone castle with tall golden towers and walls reflected in a dark moat at night|a castle on a black hillside at night, bright arched windows glowing along the battlements
autumn forest|a white castle with high turrets among brilliant autumn woodland on a red and gold hill|a medieval castle keep rising above copper autumn forest, narrow slate spires in clear light
fog|a stone castle emerging from a bank of morning fog, its dark towers sharply silhouetted|a castle with clustered towers high on a crag above an ocean of pale valley fog
beach storm|a coastal castle on cliffs above a storm battered beach with huge breaking waves|a ruined stone castle over a shingle beach with a rolling Atlantic storm on the horizon
spring blossom|a white Japanese castle with upturned tiled roofs framed by pink cherry blossoms in spring|a tall stone castle behind flowering spring orchard branches, sunlight on its slate turret roofs
aerial|an aerial view down onto a square medieval castle within a flooded moat and formal gardens|a circular castle with four stone towers seen from above a rocky green peninsula
rain|a medieval castle with polished slate roofs gleaming through a curtain of rain|a fortified castle across a rain rippled lake, water streaming down the battlements
desert red|a red sandstone castle with crenellated walls rising from a sandy desert plain|a historic red mud brick castle at a desert oasis, high square towers and dark palms
winter sunset|a winter castle reflected in a frozen moat at sunset beneath a deep coral sky|a cluster of stone castle towers with frosted spires catching golden winter sunset light
green field summer|a stone castle with a round keep above a green summer meadow crossed by a winding path|a small turreted French castle beyond a field of bright green summer grass
closeup front|a close frontal view of a castle gate flanked by two massive stone towers and crenellated battlements|a straight on close view across a drawbridge towards the iron portcullis of a fortified castle
wide city|a wide city panorama dominated by a hillside castle above a maze of red tiled rooftops|a broad view across a riverside city towards a sprawling castle with towers along the ridgeline
"""
_PLATES['lake'] = """
aurora night|a still lake at night mirroring vivid vertical curtains of green aurora behind a line of firs|a northern lake reflecting a sweeping green and violet aurora on a starry night
aerial green|an aerial view of a round emerald green lake in a volcanic crater with a jagged rim|a green lake from high above with tiny rocky islands and pale shallows along its edge
fog|a glassy lake in morning fog with one rocky island reflected in silver water|a low view over a lake where lines of fog drift between tree covered headlands
summer bright|a bright summer lake with red canoes pulled ashore on a pine covered point|a sunlit turquoise lake in summer viewed from a weathered wooden jetty beside tall reeds
desert pink|a vast pink salt lake with bright salt crusts on a parched desert plain|a rose pink lake in a dry desert basin bordered by white mineral shelves and red hills
rain|a calm mountain lake dimpled by falling rain, a wooded island beyond a weathered jetty|a summer cloudburst over a lake with a broad gray rain curtain reflected between bright shores
wide blue|a panoramic view of a deep blue lake ringed by pale rocky headlands and secluded coves|a wide blue lake extending to the horizon with a small tree covered island off the shore
autumn yellow|a still lake surrounded by yellow autumn aspens, a fallen trunk in the foreground|a mountain lake reflecting rows of golden autumn larches and pale rock
storm clouds|a lake of short white waves beneath a fast approaching bank of storm clouds|a low view across a wind roughened lake towards forked lightning and dark thunderclouds
winter|a frozen lake with cracks radiating through black winter ice, a white shoreline in the distance|a winter lake with thin plates of ice floating between snow edged rocks and dark pines
spring blossom|a quiet lake framed by the flowering branches of a spring apple orchard|a lake below a bank of white spring blossoms and purple lupines, pale green hills reflected in the water
city night|a small city lake at night with a ribbon of tower lights reflected on the water|a long exposure of a lake beside a city park at night with a glowing skyline beyond dark reeds
"""
_PLATES['lighthouse'] = """
fog|a striped lighthouse cutting through coastal fog with a bright fan of yellow light|a tall white lighthouse above a sea of gray fog on a jagged rocky outcrop
winter snow|a red lighthouse standing over ice covered rocks and deep snow in a winter harbor|a coastal lighthouse in winter with snow sweeping past the bright lantern and icy railings
aerial green|an aerial view of a bright white lighthouse on a green headland ringed by breakers|a tall lighthouse seen from a helicopter above a curved green peninsula with a narrow path
aurora night|a glowing lighthouse on a northern coast under bright green aurora at night|a white lighthouse against ribbons of violet northern lights reflected in a dark bay at night
red single|a solitary red lighthouse on bare gray boulders at the tip of a wave swept island|a lone red brick lighthouse with a black lantern on a flat sea wall facing the open ocean
spring blossom|a tall coastal lighthouse above a field of spring daffodils blooming beside a footpath|a white lighthouse framed by bright pink spring flowers on a granite headland
rain|a white lighthouse and keeper house through slanting rain on a windswept cape|a rain streaked lighthouse on black rocks guarding a harbor, the lantern still visible through spray
closeup|a close upward view of a lighthouse with a black gallery railing and a red glass lantern room|a tight photograph of the upper tower of a weathered lighthouse with a polished lens behind the windows
wide mountains|a broad view of a white lighthouse at the mouth of a long fjord between jagged mountains|a panoramic mountain coast with a tall striped lighthouse in front of distant peaks and deep water
summer blue|a white lighthouse standing above vivid blue Adriatic water in bright summer light|a stone lighthouse below a clear blue summer sky beside a quiet Mediterranean harbor
autumn forest|a lighthouse rising above copper autumn forest along a stony lake shore|a white lighthouse against a thick woodland of golden maples in autumn beside dark water
city water|a small harbor lighthouse standing on the breakwater against a tall city skyline|a green metal lighthouse at the edge of a harbor with a waterfront city rising behind it
"""
_PLATES['windmill'] = """
autumn fog|a timber windmill standing above golden autumn reeds in dawn fog beside a canal|an old windmill emerging from autumn fog, dark sails over a low copper woodland
winter snow|a brick windmill above snow covered roofs and an icebound canal in winter|an old white windmill with dark wooden sails in a wide winter snowfield
desert blue|a white Spanish windmill with four dark sails against clear blue sky in a rocky desert|an isolated round windmill rising from a dry desert plateau beneath cobalt blue skies
storm clouds|a black timber windmill outlined by a silver break in heavy storm clouds|a white windmill with broad sails beside rough water below towering purple thunderclouds
aerial water|an aerial view of a timber windmill between two canals surrounded by long strips of farmland|a large windmill seen from above on a grassy island in a waterway reflecting the crossed sails
spring blossom|a Dutch windmill with a thatched cap above rows of red tulips blooming in spring|a stone windmill on a spring hillside covered with yellow wildflowers and white blossoms
green summer field|a broad sailed wooden windmill overlooking a green summer wheat field with a low hedge|an old stone windmill on a green pasture in bright summer light with hay bales in the distance
night dark|a brick windmill at night with warm light on its wooden sails and windows|a white windmill standing out against deep blue night skies with moonlight on its four sails
closeup|a close view of a traditional Dutch windmill with dark lattice sails and a thatched tower|a close angle upward at a stone windmill with intricate timber gear and white canvas on the sails
rain|a Dutch windmill reflected in rain dimpled canal water below streaks of gray sky|a windmill standing in a damp meadow under diagonal rain, its pale sails bright against wet stone
red single|a solitary red wooden windmill with four black sails beside a narrow country lane|one red painted windmill with a dark conical cap at the edge of a flat pasture
mountains wide|a wide landscape of a white windmill on a Mediterranean ridge framed by hazy coastal mountains|a broad highland view of a timber windmill against mountain foothills across a rolling valley
"""
_PLATES['house'] = """
autumn orange|a wooden country house with a porch beside orange autumn maples and fallen leaves|a white clapboard house in orange autumn woodland with pumpkins along the steps
mountains summer|a timber chalet house with carved balconies in a green mountain valley in summer|a small stone house with a pitched roof beneath tall alpine peaks in summer sunshine
rain night|a house with warmly lit windows reflected in a puddled street on a rainy night|a traditional wooden house at night with a glowing porch light illuminating heavy rain
water sunset|a glass fronted modern house on a lake at sunset reflecting in calm water|a red lakeside house on short stilts in the warm evening light of sunset
spring blossom|a blue house with a white porch framed by a pink flowering cherry tree in spring|a low thatched house behind a garden of bright spring blossoms and a stone wall
aerial|an aerial view of a single red roofed house with a garden amid terraced green fields|a timber house on a small rocky island viewed from above, a wooden dock reaching into deep water
desert|an adobe house with a flat roof and blue door among large cacti in a desert clearing|a contemporary house with deep shaded windows at the base of a desert sandstone bluff
city front|a frontal view of a narrow brick house with tall bay windows on a historic city street|a painted Victorian house seen straight on between two smaller homes on a sloping city block
winter aurora night|a timber house with glowing windows under a green aurora on a clear winter night|a red house with a snowy roof beside a frozen fjord under violet northern lights on a winter night
green field|a long white country house with a tiled roof at the edge of a lush green field|a simple stone house beyond a green meadow crossed by a footpath and wooden fence
storm clouds|a small farm house under rolling thunderclouds at the edge of an open plain|a clapboard house on a windswept hill lit by a narrow break in dark storm clouds
fog|a stone house with a pitched roof standing above a valley of morning fog|a low wooden house with lit windows on the edge of a reed marsh softened by fog
"""
_PLATES['church'] = """
autumn forest|a white church with a black spire nestled in brilliant autumn forest|a small wooden church on a hill above a red and golden woodland in autumn
beach blue|a white island church with a blue dome and small bell tower over a sandy beach|a blue domed church built into a Mediterranean cliff above a crescent beach
fog|a Gothic church spire and stone nave emerging from dawn fog above old rooftops|a weathered country church surrounded by misty fields with fog around its square bell tower
rain storm|a stone church in heavy rain beneath a storm sky, wet paving mirroring its spire|a hilltop church in a sweeping rainstorm with bright light on its white steeple
spring field blossom|a white country church beyond a field of yellow spring flowers and flowering hawthorn|a brick church at the edge of a spring meadow covered in tiny blue and white blossoms
aerial|a Gothic church seen from above with its long nave and stone buttresses above terracotta rooftops|an aerial view of a small church with a steep spire at the center of a hilltop village
sunset water|a church reflected in still lake water at sunset, black steeple outlined by orange clouds|a riverside church with an onion dome catching sunset light over a copper colored river
winter mountains|an alpine church with a pointed wooden spire surrounded by steep winter mountain slopes|a small stone church in a winter mountain pass with pale snow and black rock walls
closeup front|a close frontal photograph of a church with an ornate arched entrance and round stained glass window|a straight on close view of a limestone church facade with twin towers and carved doorways
green summer|a wooden stave church set against green hills in clear summer daylight|a low stone church with a bell gable and ivy covered walls beside a green summer lawn
red single|a solitary red wooden church on a remote island with a white cross on its bell tower|a single red brick church with a tall dark roof rising from flat farmland
wide clouds|a broad countryside view of a church with a slender spire under great white clouds|a wide view towards an isolated hilltop church beneath rolling layers of gray and gold clouds
"""
_PLATES['city'] = """
rain night|a city street at night between bright glass towers with rain streaks and reflected neon lights|a dense city in heavy rain at night, red and blue window lights mirrored on wet asphalt
fog aerial|an aerial view of a modern city with skyscrapers rising through low morning fog|a city seen above a sea of fog from an aircraft, only the highest towers catching golden light
water summer|a sunny coastal city in summer with white buildings rising around a curved turquoise harbor|a summer city of glass towers and low waterfront blocks along a wide blue inlet
winter snow|a winter city with snow covered rooftops and bright towers rising above white parks|a snowy winter city seen along a broad avenue lined with illuminated apartment buildings
rain storm|a city skyline in a thunderstorm, forked lightning beyond the highest skyscrapers and bands of rain|a coastal city under storm clouds with bright waterfront towers in front of a gray rain curtain
aerial wide|a sweeping aerial city panorama with a grid of blocks around a wide winding river|a wide city seen from an aircraft, tall glass buildings rising from lines of streets extending to the sea
mountains|a city of tall towers backed by massive snowcapped mountains and a strip of dark pine forest|a dense city climbing the sides of a steep mountain valley in sharp afternoon sun
spring blossom|a city skyline framed by pink cherry blossoms across a green park in spring|a city of glass towers and stone bridges rising above a riverside path covered in pink spring blossoms
autumn orange|a high view of city towers surrounding an urban park full of orange autumn trees|a city of red brick blocks and tall office towers framed by brilliant orange autumn maples
desert|a desert city of silver towers on the edge of bright sand dunes in dry morning air|an old desert city of mud brick towers rising above a dry riverbed with mountains beyond
blue sky bright|a bright city skyline under clear blue skies with sunlight mirrored by rows of glass towers|a sunlit city of white apartment towers and blue reflective windows against an open blue sky
closeup|a close telephoto view of a city skyline with layers of windows and distinctive rooftop shapes|a close upward view through a canyon of city skyscrapers, geometric reflections filling the glass facades
"""
_PLATES['temple'] = """
spring blossom|a vermilion Japanese temple among pale pink spring cherry blossoms with a tiled roof|a tiered temple framed by flowering cherry branches beside a spring garden path
forest fog|an ancient stone temple partly veiled by morning fog in a dense tropical forest|a forest temple with tall carved towers emerging through layers of fog and hanging vines
winter snow|a red wooden temple with layered roofs bearing heavy winter snow among frosted pines|a snow covered Buddhist temple on a stone terrace in winter, gold finials shining through flakes
sunset orange|a temple with tall spires silhouetted against an orange sunset over distant hills|a gilded temple glowing deep orange at sunset, columns mirrored in an ornamental pool
aerial|an aerial view of an ancient temple complex with a central stepped sanctuary and stone courtyards|a high aerial photograph of a golden temple enclosed by decorative walls and a square moat
autumn red|a wooden temple with layered tiled roofs among brilliant red autumn maples|a red lacquered temple gate and adjoining temple hall above a staircase covered in autumn leaves
rain|a tropical temple courtyard in monsoon rain, shimmering reflections of ornate towers on wet flagstones|a carved stone temple with rain dripping from tiled eaves onto dark steps
desert|a columned sandstone temple in the desert with a broad avenue leading to a high stone gateway|an ancient rock cut temple in a red desert cliff, tall pillars framing deep entrance shadows
closeup front|a close frontal view of a temple facade with gold carved doors and rows of vermilion pillars|a symmetrical close view of the entrance to an ancient temple with carved stone guardians and reliefs
green summer|a white temple with a graceful gold spire above green rice terraces in summer|a dark timber temple nestled among green bamboo and bright summer foliage
wide many|a panoramic valley of many ancient temple spires catching the first light above low trees|a wide plain of sunlit brick temple towers with several golden stupas in the foreground
city night|a brightly lit temple with a multi tiered roof at night in front of a modern city skyline|a golden temple reflected in a canal through the center of a city twinkling with night lights
"""
_PLATES['desert'] = """
night space|a desert of sculpted sand ridges under a clear night sky filled with the Milky Way|a rocky desert landscape at night with the bright stars of the Milky Way above sandstone towers
aerial red|an aerial photograph of red desert dunes with dark crescent shadows and fine rippled sand|a high aerial view of the red desert, parallel rust colored dune spines winding around white clay pans
storm clouds|a desert plain with a towering wall of dust rolling under charcoal storm clouds|a desert of pale dunes and jagged rocks with lightning falling from a blue black thunderstorm cloud
spring blossom|a desert blooming in spring with sheets of purple flowers around cacti and bare rock|a red desert canyon in spring with bright yellow wildflowers growing among the stones
water green|a bright desert oasis with green palm trees around an emerald pool below bare sand dunes|a ribbon of green reeds beside a freshwater spring deep in a rocky desert canyon
wide mountains|a wide desert basin of cracked earth and pale salt flats beneath jagged mountains|a sweeping panorama of high desert dunes at the foot of a massive mountain range
fog|a coastal desert where dense ocean fog spills between rows of ochre dunes|a fog bank encircling desert rock towers with their orange summits in bright sunlight
winter snow|a cold winter desert of red sandstone arches dusted with snow under deep cobalt skies|a high desert in winter with thin bands of snow lying in the lee of long sand dunes
closeup yellow|a low close view of golden yellow wind ripples on the crest of a desert dune|a close desert view of yellow sand curling over a sharp dune ridge into shadow
blue sky summer|a summer desert under clear blue skies with tall branching cacti and sun bleached rocks|a summer desert of pale gypsum dunes and isolated yucca plants beneath a deep blue sky
rain|a desert plateau under a heavy rain curtain with sunlight reaching the foreground rock|a narrow desert canyon in rare rain, small waterfalls streaking the vertical sandstone
black|a black volcanic desert of loose ash and dark lava pinnacles in grazing light|a desert of black gravel stretching to a jagged basalt ridge beside a pale salt flat
"""
_PLATES['rainbow'] = """
rain storm|a saturated rainbow arch rising from a curtain of rain against a slate storm sky over pasture|a complete rainbow with bright separated colors below a passing rainstorm over dark fields
forest green|a vivid rainbow arc in the spray of a waterfall surrounded by deep green forest|a broad rainbow spanning an emerald rainforest gorge illuminated by sunlight after a shower
autumn field|a bright rainbow arch against dark autumn clouds above a harvested field and yellow leaves|a clear rainbow over an autumn field of hay bales edged by scarlet maples
desert|a brilliant rainbow sweeping over red desert mesas and sunlit cactus spines|a full rainbow on a charcoal sky over a desert of golden sand ridges after rain
summer field|a full rainbow above a golden wheat field with a line of trees in bright summer sunlight|a vivid rainbow touching a green summer meadow after a passing shower
wide many|a wide landscape under a double rainbow, two distinct concentric arcs above rolling farmland|a panoramic view of multiple parallel rainbow bands crossing a dark sky over low hills
aerial clouds|a rainbow over a layer of storm clouds seen from a high aerial vantage above a valley|an aerial view of a vivid rainbow spanning scattered rain clouds and emerald farmland far below
winter snow|a luminous rainbow against a dark rain shower beyond a snow covered winter coast|a rainbow touching the edge of a snowy winter hillside with rain falling in a lower valley
sunset|a vivid rainbow opposite the setting sun in a sky with salmon colored sunset clouds|a warm red edged rainbow above an open plain lit by sunset after a shower
spring blossom|a strong rainbow arc spanning rows of bright tulip blossoms in spring sunlight|a rainbow between silver rain clouds above an orchard of white spring blossoms
road|a complete rainbow arch above a winding highway between low grassy hills|a vivid rainbow rising on both sides of a wet country road leading toward a distant village
closeup water|a close view of a brilliant rainbow emerging from dense spray beside a rushing waterfall|a tightly framed rainbow with distinct color bands in ocean spray above bright waves
"""
_PLATES['cave'] = """
winter snow|an arching winter ice cave with blue translucent walls opening onto a snowy glacier|a view inside a frozen cave toward a bright winter valley of snow and craggy rock
forest green|a limestone cave with a broken roof and sunbeams falling on green forest vegetation below|a broad cave mouth seen between mossy walls in lush green jungle, ferns in the opening
desert orange|an orange sandstone cave in the desert with wind polished walls and a bright arched entrance|a curved desert cave glowing orange around a natural opening above distant dunes
night space|a rock cave opening framing the starry Milky Way over low cliffs at night|a broad cave mouth seen from within at night with a band of stars above the silhouetted rim
aerial green|an aerial view of a giant limestone cave opening in a green jungle sinkhole, sunlight entering through the broken roof|a high oblique aerial photograph of a sea cave with a dark arch in a steep green headland
closeup white|a close cave interior of white limestone stalactites with delicate mineral curtains|a close view of a cave wall of gleaming white crystals above an underground chamber
fog|a cave opening high on a forested slope with mist flowing out into a bank of fog|a dark cave mouth framed by gray rock looking toward a deep valley filled with fog
rain|a cave entrance seen from inside with sheets of rain pouring from the overhanging lip|a natural limestone cave sheltering a small pool as heavy rain splashes off the rock outside
wide mountains|a panoramic view from a vast cave mouth across a range of rugged mountains|a broad view of a mountain cave in a vertical cliff with layered peaks visible through the arch
red dark|a dark lava cave with red light cast on jagged walls by a glowing fissure below|a shadowed cave of deep red sandstone with a narrow shaft of light across the chamber
sunset|a high sea cave framing a sunset over the water with warm orange reflections on wet rock|a large desert cave opening onto a purple sunset over distant canyon ridges
summer water|a sea cave flooded by clear summer water with sun patterns dancing on its ceiling|a limestone cave opening into a brilliant blue summer lagoon beside white stone ledges
"""
_PLATES['iceberg'] = """
aurora night|a towering iceberg at night lit by a green aurora in dark arctic water|an iceberg with pale blue ridges and black water reflecting a violet aurora overhead at night
aerial white|a white tabular iceberg from the air with a cliff edge over dark green water|an aerial view of a huge white iceberg with small turquoise pools on its flat top
fog|a jagged iceberg lifting out of gray fog above a still dark fjord|an angular iceberg slowly revealed through pale fog with a glowing blue waterline
storm clouds|a huge iceberg surrounded by breaking waves beneath polar storm clouds|a pointed iceberg rising from rough seas lit by a gap in dark thunderclouds
winter mountains|a huge iceberg floating in a winter fjord below distant snow covered mountain walls|a ridged iceberg drifting past a black mountain range on a clear winter afternoon
pink|an iceberg tinted soft pink by the first light of dawn on a pale mirrored sea|a peaked iceberg glowing rose pink above dark indigo water with a matching reflection
closeup|a close view of a sculpted iceberg wall with flowing grooves and deep blue fractures at the waterline|a close photograph of an iceberg with carved vertical flutes and dripping ice above cold waves
single wide|a wide expanse of empty ocean around a solitary flat topped iceberg under a low horizon|a panoramic polar sea with one towering angular iceberg and its long reflection
summer bright|a bright white iceberg melting in clear summer sun with small blue runnels dripping into the sea|a sunlit iceberg with a translucent turquoise lip surrounded by sparkling summer waves
black|a striped iceberg with thick black layers of volcanic ash trapped in white ice|an iceberg of vivid white ice streaked with black sediment veins above dark water
beach|a bright blue iceberg grounded beside a black sand beach under gray ocean skies|a sculpted iceberg stranded in shallow surf beside a beach of glossy basalt pebbles
rain|a large white iceberg offshore in driving cold rain with streaks visible against its blue face|a blue iceberg in a narrow strait behind slanting rain, the water covered in small splashes
"""
_PLATES['moon'] = """
red space|a close telescopic photograph of the deep red moon in total lunar eclipse against black space|a copper red eclipsed moon with a bright rim, dark lunar plains clearly visible against a star field
aurora night|a bright full moon between sweeping green bands of aurora at night|a sharply defined crescent moon beside an arc of northern lights in a deep blue night sky
city sunset|a large rising moon over a city skyline at sunset with orange light on the glass towers|a pale full moon just above distant rooftops and dark city spires in a pink sunset
closeup white|a close view of a bright white half moon with crisp crater shadows along its terminator|a tightly framed white gibbous moon showing mountain ridges, dark plains and tiny impact craters
aurora winter|a bright moon beside a faint green aurora above a snowy winter plain|a crescent moon surrounded by a sweep of northern lights above a winter fjord
clouds|a full moon shining through a gap between silver edged dark clouds|a yellow moon with thin bands of cloud crossing its face in a deep indigo sky
forest night|a full moon framed by dark branches high above a pine forest at night|a waning moon in a clear night sky over a ragged forest silhouette
desert|a large low moon rising behind a narrow fin of rock in a quiet desert|a bright moon over silver desert sand dunes with deep blue shadows along their crests
wide beach|a broad moonlit beach scene with the rising moon at the horizon above surf|a panoramic coastline under a full moon with a path of light reaching a pale sand beach
blue sky|a sharply visible pale moon high in a clear blue daytime sky above a distant roofline|a white quarter moon alone in a deep blue afternoon sky with its cratered edge in focus
fog|a yellow moon glowing just above silver fog gathered over a dark valley|a bright moon seen beyond thin wisps of fog and black treetops
spring blossom|a large full moon framed by pink spring cherry blossoms against an evening sky|a crescent moon beyond a flowering plum branch with white spring blossoms at dusk
"""
_PLATES['tree'] = """
autumn red|a single crimson maple tree in full autumn color shedding red leaves across a lawn|a large tree with a crown of scarlet autumn foliage against a deep mountain valley
desert single|a solitary umbrella thorn tree with a flat crown on a pale desert plain|one gnarled juniper tree rising from bare red sandstone in a high desert
water fog|a tree growing out of a calm lake with its branches reflected in the fog|a willow tree at the edge of a foggy pond, long branches almost touching the water
storm clouds|a huge windswept tree silhouetted against rolling storm clouds with a bright horizon|a leaning ancient tree on a cliff under dense thunderclouds, branches caught in strong wind
autumn yellow|a broad yellow ginkgo tree in autumn with a carpet of golden leaves under its branches|a tall yellow aspen tree blazing against a dark blue autumn sky
fog winter|a bare winter tree with frost on every twig in dense white fog|a dark leafless tree in a winter field with low gray fog behind its spreading crown
sunset field|a single oak tree silhouetted at sunset on the crest of a grassy field|a broad flat topped tree in a dry field against a vivid red sunset
summer beach|a leaning palm tree reaching over clear water on a white sand beach in summer|a large sea grape tree casting cool shade over a sunny summer beach
rain forest|one massive tree with buttress roots surrounded by dark tropical forest in heavy rain|an ancient moss covered tree in a rainy forest clearing with wet branches outlined in white mist
closeup|a close upward view along the massive trunk of an old redwood tree into its branching crown|a close view of a twisted old olive tree with deep grooves in its trunk and silver leaves overhead
mountains wide|a panoramic highland view with a windswept pine tree on a rock ledge against distant mountains|a large tree on the edge of a cliff overlooking a broad mountain range and a river valley
night space|a great lone tree silhouetted against the glowing Milky Way on a clear night|a bare branching tree reaching into a dark night sky filled with stars and the pale band of the Milky Way
"""
_PLATES['river'] = """
aerial desert|an aerial view of a blue river curving around a horseshoe bend in a red desert canyon|a river winding through the desert below a high overlook, sandbars and steep orange cliffs
autumn orange|a river reflecting orange autumn trees along both banks, stones in clear shallow water|a winding river through an autumn valley of bright orange maples and dark evergreens
fog|a broad river under low dawn fog, rippled bends disappearing between reeds|a quiet river between wooded banks with morning fog floating over the surface
winter snow|a dark flowing river cutting between bright snow banks through a winter pine forest|a partly frozen river in winter with snowy boulders and blue open water
spring blossom|a slow river through a valley of flowering cherry trees with pink petals in the spring current|a shallow river among white spring blossoms and fresh willow leaves reflected in the bends
green summer|a broad emerald river flowing beneath willow trees and green summer pasture|a river with clear green currents over a pale rocky bed in summer sunlight
sunset|a winding river reflecting a vivid orange sunset above a silhouette of distant hills|a slow river in a flat valley with a bright path of sunset light stretching across its surface
wide many|a wide view across a braided river with many channels splitting around pale gravel bars|a panorama of a river delta branching into multiple ribbons of blue water among green islands
rain storm|a swollen river of turbulent brown currents in a rainstorm beneath dark slate clouds|a river coursing around boulders in a gorge as sheets of storm rain pass over the far ridge
night aurora|a dark river at night with green aurora reflected in a broad bend between northern pines|a silver river cutting through a glacial plain below a night sky of violet northern lights
closeup water|a close river view of clear rushing water wrapping around dark smooth boulders|a close upstream photograph of a river pouring over a small rocky step with bright ripples and foam
blue beach|a sky blue river flowing into the sea through a sand beach framed by grassy dunes|a blue river curving past a wide riverbank beach of pale sand below sunlit cliffs
"""
_PLATES['garden'] = """
spring pink|a garden of pink tulips winding around a green lawn and blossoming spring trees|a pink spring garden with flowering azaleas on both sides of a curving garden path
night dark|a courtyard garden lit by warm lanterns at night with a bright stone fountain and clipped shrubs|a night garden with small lights beside flower beds and illuminated leaves around a reflecting pool
autumn orange|a hillside garden in autumn with orange maples around a small timber footbridge|a Japanese garden of orange autumn foliage over raked gravel and carefully pruned trees
aerial many|an aerial view straight down on a garden with many concentric flower beds in contrasting colors|a garden seen from the air with many geometric hedges enclosing striped ribbons of flowers
summer yellow|a summer garden of yellow sunflowers beside neat paths and a timber fence|a sunlit summer garden with golden marigolds massed around a stone birdbath
winter snow|a formal garden in winter with snow outlining the clipped hedges and statue paths|a Japanese garden with snow on pine branches and stone lanterns in cold winter light
rain|a cottage garden in summer rain with wet roses bending over a brick path|a courtyard garden with droplets shining on leaves and rain falling into a stone pool
fog|a terraced garden disappearing into dawn fog with cypress trees on either side of its steps|a quiet garden of rounded shrubs with thin morning fog drifting around a low stone bridge
city|a rooftop garden of flower beds and trees among glass city towers|a walled garden of patterned tiles and citrus trees in a dense historic city center
desert|a desert garden of blue agave plants and tall cacti arranged along a gravel path|a landscaped desert garden with aloe rosettes and red sandstone boulders beside a low adobe wall
purple|a hillside garden of purple lavender borders around a curving boxwood hedge|a lush garden with purple wisteria falling over a long wooden pergola above stone steps
forest green|a green woodland garden of hostas and ferns with a path through dappled forest light|a shaded moss garden with green Japanese maples and carefully placed rocks beneath tall forest trees
"""


# Lens language is selected by the cue. Scene details come entirely from
# the two authored captions, with no runtime text substitutions.
def _medium(tags, label):
    if 'aerial' in tags:
        return 'A crisp aerial color photograph of '
    if 'night' in tags:
        return 'A clear high contrast night photograph of '
    if label == 'moon':
        return 'A sharp telephoto photograph of '
    if 'closeup' in tags:
        return 'A crisp close photograph of '
    if 'wide' in tags:
        return 'A wide landscape photograph of '
    if label in {'castle','church','temple','house','bridge','windmill','lighthouse','city'}:
        return 'A richly detailed architectural photograph of '
    if label == 'balloon':
        return 'A vivid natural color photograph of '
    return 'A vivid natural landscape photograph of '


def pair(label, slot):
    """Return the two offline prompts for one slot, with separate tag lists."""
    if label not in LABELS:
        raise KeyError(label)
    if type(slot) is not int or not 0 <= slot < 16:
        raise ValueError('Scene slot must be an integer from 0 through 15')
    start = 0 if label in _EXTRA else 4
    if slot < start:
        from wide_curriculum import pair as reused
        return reused(label, slot)
    rows = _PLATES[label].strip().splitlines()
    if slot - start >= len(rows):
        raise ValueError('Unassigned scene slot')
    keys, left, right = rows[slot - start].split('|')
    tags = keys.split()
    prefix = _medium(tags, label)
    return [dict(prompt=prefix+view+'.', tags=tags.copy()) for view in (left,right)]


def _check(end=16):
    import re
    from wide_terms import NOUNS, CUES
    from wide_curriculum import pair as reused
    assert set(LABELS) == set(_PLATES) and len(set(LABELS)) == len(LABELS)
    assert set(LABELS) <= set(NOUNS)
    prompts = set()
    counts = {}
    for k in LABELS:
        start = 0 if k in _EXTRA else 4
        if end == 16:
            assert len(_PLATES[k].strip().splitlines()) == 16 - start, k
        for s in range(end):
            rows = pair(k, s)
            assert len(rows) == 2 and rows[0]['tags'] == rows[1]['tags']
            tags = rows[0]['tags']
            assert len(set(tags)) == len(tags) and set(tags) <= set(CUES) | _EXTRA_CUES, (k,s,tags)
            if s < start:
                assert rows == reused(k,s)
                continue
            for cue in tags:
                counts[cue] = counts.get(cue,0)+1
            for r in rows:
                text = r['prompt']
                assert set(r) == {'prompt','tags'} and text not in prompts, (k,s,text)
                assert re.search(r'\b'+k+r's?\b',text,re.I), (k,s,text)
                assert 16 <= len(text.split()) <= 60, (k,s,text)
                prompts.add(text)
    print(len(LABELS), 'labels,', 2*end*len(LABELS), 'entries,', len(prompts), 'new captions')
    print('Slots per cue',dict(sorted(counts.items())))


if __name__ == '__main__':
    _check()
