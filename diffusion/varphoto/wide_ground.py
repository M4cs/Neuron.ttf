"""Unoccupied photographic settings for the private grounded-composition pilot.

The terrain is described first so the model has a clear near plane for the
subject. The words after each pipe describe the more distant environment.
Light is specified in the captions. Measure exposure on the sampled images
before fitting instead of assuming a whole category has one exposure value.
"""

LABELS = [
    'field', 'forest', 'beach', 'mountains', 'city', 'desert', 'snow', 'autumn',
    'sunset', 'blossom', 'night', 'rain', 'fog', 'water', 'rock', 'road',
]

# Four distinct views per cue in slot order. Each near plane is firm ground.
_VIEWS = {
    'field': (
        'short green meadow grass dotted with tiny pale seed heads|A low hedge and a distant line of poplars separate rolling fields beneath bright summer clouds. Soft sunlight from the upper left',
        'golden cut pasture with fine straw stubble and small patches of ochre soil|Beyond the open field, bands of long amber grass run toward a softly wooded hill in warm afternoon light',
        'fresh clover turf and small rounded leaves on a flat green field|A dark hedgerow recedes along the far right edge, beyond it misty layers of blue farmland in cool morning light',
        'low olive grass grazed close to the soil, a few fine blades catching the light|An open highland field gives way to distant purple heath and a bank of white clouds over a long ridge',
    ),
    'forest': (
        'firm brown loam scattered with fine pine needles and patches of moss|Beyond the forest clearing, redwood trunks at the sides recede into layers of forest green. Soft angled sunlight lights the soil',
        'a dense carpet of low velvety moss with tiny scattered brown leaves|A fern lined glade in a beech forest opens onto rows of silvery trunks and luminous green foliage in morning light',
        'smooth dark forest earth with a light dusting of tan leaf fragments|Large tropical leaves rise along the far edges with a humid rainforest canopy and receding blue hills in the distance',
        'level packed dirt with fragments of dry bark and sparse low grass|A clearing in a sunlit birch forest, white trunks at different distances and flickering golden leaves in the upper corners',
    ),
    'beach': (
        'firm pale sand with tiny shells and subtle wind ripples|Beyond a wide dry beach, shallow turquoise waves break along a white line of foam under a bright tropical sky',
        'flat dark volcanic sand speckled with pale mineral grains|A distant curve of black beach ends at a steep green headland, white surf breaking behind the open sand in raking sunlight',
        'dense golden beach sand with shallow parallel ridges|A strip of blue sea far beyond the sandy foreground, grass covered dunes to the left and pale clouds above the horizon',
        'compact rose colored coral sand with tiny white shell fragments|The sandy beach extends to a narrow band of teal water, with palms far to the right and a sunlit island on the horizon',
    ),
    'mountains': (
        'short alpine turf with patches of smooth tan earth|Beyond the broad grassy shelf, a deep green mountain valley rises to a jagged snowcapped ridge under a clear sky',
        'level gray granite gravel and tiny chips of pale stone|A high mountain terrace looks across layers of slate peaks and a distant white glacier in crisp side light',
        'golden mountain grass cropped close to flat soil|A line of dark firs below sweeping mountain slopes and a bare rocky summit lit by warm evening sunlight',
        'springy green grass with low patches of silver alpine herbs|Beyond an empty high meadow rise terraced mountain ridges with thin cloud hugging the distant summits',
    ),
    'city': (
        'broad gray granite paving stones with fine pale joints receding in perspective|An empty city plaza stretches toward glass office towers with sky reflections and street trees along the far edges in daylight',
        'warm terracotta paving bricks laid flat in a subtle herringbone pattern|An unoccupied old city square with pastel facades and shaded arcades beyond the open paving in soft morning light',
        'large square limestone paving slabs with a few faint seams|Across a broad pedestrian plaza, tall city buildings recede along a side avenue with leafy street trees in warm sunlight',
        'flat charcoal cobblestones with worn rounded tops and light mortar lines|A quiet empty city street between rows of red brick buildings and distant stone steps in muted afternoon light',
    ),
    'desert': (
        'firm ochre desert sand with fine ripples and a scattering of small mineral grains|Beyond the flat sandy shelf rise broad sunlit dunes with curved crests and shaded flanks under blue sky',
        'level cracked clay with fine reddish dust in the shallow fissures|A wide desert plain runs to distant rust colored mesas, wiry scrub along the far sides under clear afternoon light',
        'compacted buff desert soil mixed with fine dark gravel|Pale sandstone bluffs in the distance and small stands of cactus off to either side in warm low sunlight',
        'hard pale mineral crust with fine hexagonal cracks|A flat desert salt pan meets a line of distant purple volcanic hills beneath billowing high clouds',
    ),
    'snow': (
        'unbroken firm white snow with fine crystals and shallow wind marks|Across the snowy clearing stand frosted pines at different depths and distant hills under a clear cold sky',
        'flat packed snow with a powdery surface and a few grains catching golden light|Thin silver birch trunks rise far behind the open snowfield, bare branches against a soft peach winter sky',
        'a level crust of bright snow with faint blue hollows|A broad snowy plateau rises in the distance toward steep white ridges and dark granite outcrops in strong winter light',
        'smooth fresh snow with a subtle granular surface|Beyond the clear snow lies a deep evergreen woodland with light flakes visible only against distant dark branches',
    ),
    'autumn': (
        'flat brown soil flecked with small copper and yellow leaves|Tall maples with orange autumn crowns rise behind a sunlit clearing, deep green woodland farther back',
        'short dry grass scattered with a thin layer of golden leaves|An autumn avenue of yellow ginkgo trees begins beyond the open lawn and recedes into warm haze',
        'level tan park gravel with sparse red leaf fragments|A bank of bright red autumn foliage climbs a distant hillside, dark trunks along the outer edges in diffused daylight',
        'low moss and damp earth lightly strewn with russet leaves|A broad woodland opening with layers of bronze autumn oaks and gold birches, cool blue hills in the distance',
    ),
    'sunset': (
        'firm golden grass with short blades edged in soft amber light|Beyond the open field, the orange sunset disk hangs low at the far left over rolling hills beneath streaks of copper cloud',
        'packed warm sand with fine ridges and subtle orange highlights|A glowing pink sunset above the distant sea, thin bands of surf far behind the broad sandy beach',
        'a smooth level shelf of warm brown sandstone with shallow grains|A vivid red sunset lights distant desert buttes from the side, receding purple mesas below the glowing sky',
        'a short green lawn with a faint warm sheen on its fine blades|A sunset sky of violet and peach above a distant city skyline, the low sun between towers near the left edge',
    ),
    'blossom': (
        'flat short grass with scattered pale pink petals|A cherry orchard in full blossom beyond a wide clearing, arching pink branches along the upper edges in spring sunlight',
        'fine buff garden gravel sprinkled with a few white petals|A grove of white apple blossoms on low branching trees recedes along the sides of a garden path in soft daylight',
        'fresh green turf with a thin scattering of rose colored petals|Beyond the open lawn, rows of peach trees in pink blossom lead toward blue hills beneath a clear sky',
        'level pale brown soil with tiny fallen violet flowers|Purple jacaranda trees in full blossom form a soft canopy over a distant park walkway, warm sun reaching the earth',
    ),
    'night': (
        'level slate paving slabs with visible seams and highlights of soft amber light|A quiet empty city plaza at night with warm windows in distant buildings and a deep indigo sky',
        'a low grassy clearing edged with pale silver moonlight|Dark firs stand against a star filled night sky with a faint pale band of the Milky Way above distant hills',
        'smooth pale snow with fine crystals visible in blue moonlight|A dark line of northern pines beneath bright green aurora ribbons on a clear winter night',
        'firm sand with cool silver ripples in bright moonlight|A night beach with faint surf beyond a long stretch of sand, distant headlands outlined against stars over the sea',
    ),
    'rain': (
        'flat dark wet paving stones with narrow seams and small bright beads of rain|An empty avenue of tall city buildings recedes into thin gray rain, distant window lights glowing in the haze',
        'firm dark woodland soil with a few shiny leaf fragments|Rain streaks stand out against deep green forest beyond a clearing, wet fern fronds at the outer edges',
        'dense short meadow grass with fine rain droplets on the blades|A low hedge and a green valley beyond the open grass under a silver curtain of passing rain',
        'level wet asphalt with visible aggregate and a muted sheen|An empty rural road winds away beyond the foreground between trees fading into a soft summer rain shower',
    ),
    'fog': (
        'short bright grass with tiny dew drops in soft morning light|A shallow fog bank gathers beyond the open meadow, dark hedgerows and receding tree silhouettes visible through the mist',
        'a flat carpet of dark pine needles and rich green moss|Parallel rows of forest trunks dissolve into luminous white fog behind the sharply detailed woodland floor',
        'pale packed gravel with a few small ochre stones|A hillside clearing looks over a valley filled with fog, distant mountain ridges emerging in layers above the cloud',
        'even gray cobblestones with crisp joints in diffuse daylight|A quiet empty square recedes toward old brick buildings and dim amber street lamps in thick coastal fog',
    ),
    'water': (
        'flat dry pale shoreline gravel dotted with tiny rounded pebbles|Beyond a wide gravel bank, still lake water mirrors distant pine trees and a sunlit mountain ridge',
        'short dense grass and level dark earth on a broad creek bank|Several meters behind the grass, clear flowing water curves between smooth rocks and softly lit woodland',
        'a flat sandy lake shore with fine tan ripples and tiny grains of quartz|Across the wide dry sand, blue lake water catches the light beside reed beds at the edges and a distant wooded island',
        'a broad dry shelf of smooth light gray stone with small flecks of mica|Farther back, water ripples along a rocky river shore with gold autumn trees reflected between distant bends',
    ),
    'rock': (
        'a broad nearly flat granite rock slab patterned with small specks of quartz|Behind the shelf, layered mountain crags descend toward distant blue ranges in low clear sunlight',
        'solid level red sandstone rock with subtle ochre striations|An open plateau leads back to tall eroded rock walls and a distant desert canyon under warm sunlight',
        'a flat dark basalt rock shelf with tiny pores and pale mineral veins|Off to either side rise columnar rock cliffs with a narrow strip of ocean far beyond the solid stone',
        'an even limestone rock terrace with small shallow fissures|Broken limestone ridges in the distance catch bright afternoon sun among patches of dark mountain pine',
    ),
    'road': (
        'a wide flat surface of light gray asphalt with fine visible aggregate|An empty country road narrows into the distance between green hedges and softly rolling hills under bright clouds',
        'firm beige road dirt with scattered small gravel and faint wheel marks along the sides|A winding unpaved road crosses a dry plateau toward distant red cliffs in warm afternoon light',
        'a level dark asphalt surface showing tiny glints of stone|A quiet mountain road curves beyond the open foreground among tall pines with a snowy ridge in the distance',
        'flat worn stone setts with fine sandy seams|An empty old village road disappears around a bend between low stone walls and leafy trees in soft light',
    ),
}


def pair(label, slot):
    """Return two independent descriptions sharing one ground cue."""
    if label not in _VIEWS:
        raise KeyError(label)
    if type(slot) is not int or slot not in (0, 1):
        raise ValueError('Ground slot must be 0 or 1')
    result = []
    for view in _VIEWS[label][2*slot:2*slot+2]:
        material, surroundings = view.split('|')
        prompt = (
            'A natural color photograph of an unoccupied setting from a low angle just above level ground. '
            'Firm ground fills the lower two fifths from edge to edge. '
            'The clear foreground is ' + material + ', sharply detailed at center. ' + surroundings + '.'
        )
        result.append(dict(prompt=prompt, tags=[label]))
    return result


def _check():
    import re
    assert list(_VIEWS) == LABELS and len(set(LABELS)) == 16
    seen = set()
    for label in LABELS:
        assert len(_VIEWS[label]) == 4
        for slot in (0, 1):
            views = pair(label, slot)
            assert len(views) == 2
            for row in views:
                prompt = row['prompt']
                assert row['tags'] == [label] and prompt not in seen
                assert prompt.count('lower two fifths from edge to edge') == 1
                assert len(prompt.split()) < 90
                assert not re.search(r'\b(?:animals?|people|person|humans?|figures?|portraits?|gallery|fram(?:e|ed|ing)|editorial)\b', prompt, re.I)
                seen.add(prompt)
    assert len(seen) == 64
    print(len(LABELS), 'labels /', len(seen), 'unique ground descriptions')


if __name__ == '__main__':
    _check()
