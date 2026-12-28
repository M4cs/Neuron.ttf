"""Explicit training captions. These strings are used offline only."""
from wide_reference import TEXT,exact
TEXT.update({
 'bear':'a brown grizzly bear with small round ears and big paws walking through a shallow mountain stream',
 'bee':'a fuzzy honeybee with yellow and black stripes collecting golden pollen on a single white flower, macro view',
 'bridge':'a red steel suspension bridge spanning a blue bay, twin towers joined by sweeping cables',
 'cactus':'a tall green saguaro cactus with two curved arms in the Arizona desert against blue sky',
 'cake':'a round white layer cake topped with fresh strawberries, one slice removed showing layers of cream',
 'cave':'a view inside a deep rocky cave looking out through the rough arch of its entrance to an emerald forest',
 'city':'a skyline of modern skyscrapers in a busy city by the river, seen from across the water',
 'cow':'a black and white milk cow with a broad pink nose standing on a grassy farm pasture',
 'deer':'a handsome brown stag with tall branching antlers standing in a woodland clearing',
 'desert':'sweeping golden sand dunes with crisp ripples and a clear blue sky in the Sahara desert',
 'fish':'a single orange and white tropical clownfish swimming in profile above a turquoise coral reef',
 'garden':'a winding gravel path through a lush formal garden of pink flowers and neatly trimmed hedges',
 'goat':'a white mountain goat with horns and a pointed beard standing on a rocky slope',
 'grapes':'a ripe bunch of purple grapes with a twisting vine and a broad green leaf in a vineyard',
 'helicopter':'a single red rescue helicopter flying in clear blue sky, showing the cabin, long rotor and tail',
 'horse':'a chestnut horse with a flowing dark mane galloping across a meadow in profile',
 'iceberg':'a massive floating iceberg with white jagged peaks and luminous blue ice at the waterline on a calm polar sea',
 'lion':'a golden male lion with a thick dark mane, powerful muzzle and amber eyes in the savannah',
 'monkey':'a small capuchin monkey with a pale face and dark fur sitting in a tree in the rainforest',
 'river':'a winding blue river with clear curves weaving its way between lush forested hills',
 'sheep':'a woolly white sheep with a dark face and legs standing on a green hillside',
 'snake':'a green tree python in coils on a brown branch with its head resting on top of the coils',
 'squirrel':'a red squirrel with a large bushy tail holding an acorn in its paws in a woodland',
 'temple':'an ornate ancient Japanese Buddhist temple with red pillars and tiered tiled roof surrounded by trees',
 'tram':'a vintage electric tram on steel tracks beneath overhead wires in a European city street',
 'tree':'a single majestic oak tree with a spreading leafy crown and a strong trunk in open grassland',
 'turtle':'a green sea turtle with a detailed patterned shell and wide flippers swimming above a coral reef',
})
from pathlib import Path
def caption_sets(filename):
    data={}
    for line in Path(__file__).with_name(filename).read_text(encoding='utf8').strip().splitlines():
        key,*views=line.split('|')
        assert key in TEXT and key not in data
        data[key]=[view.split(':',1) for view in views]
    assert set(TEXT)==set(data)
    return data
SCENES=caption_sets('wide_scenes.txt')
from wide_originals import BASE
OLD=[]
for line in BASE.splitlines():
    key,subject,*views=line.split('|')
    assert key not in TEXT
    OLD.append(key)
    TEXT[key]=subject
    SCENES[key]=[view.split(':',1) for view in views]
def pair(label,slot):
    if slot==0:return [dict(prompt=exact(label),tags=[]),dict(prompt=exact(label),tags=[])]
    tags,subject=SCENES[label][slot-1]
    cues=tags.split()
    framing=['The subject is easy to see and fills the composition. Sharp detail, true to life proportions.',
             'Fine texture and a clear outline set apart from the background, framed like an editorial photograph.']
    if 'wide' in cues:framing=['Scenic wide panorama with the whole scene in focus.', 'A broad view from a slightly elevated vantage point.']
    elif 'closeup' in cues:framing=['Close portrait with warm light and a softly blurred background.', 'Macro lens photograph with sharp fine detail.']
    elif 'dark' in cues:framing=['High contrast low light photography with a clear silhouette.', 'Rich shadows and points of light.']
    return [dict(prompt='A high quality natural color photograph of '+subject+'. '+v+' No lettering or people.',tags=cues) for v in framing]
