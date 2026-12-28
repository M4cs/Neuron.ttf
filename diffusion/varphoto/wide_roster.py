"""Training corpora and stable natural-language labels for private editions."""
ANIMALS='panda cat dog bird butterfly bear bee cow deer dragonfly elephant fish fox frog giraffe goat horse lion lizard monkey rabbit sheep snail snake squirrel tiger turtle zebra pelican toad wolf owl penguin otter eagle whale shark dolphin duck leopard raccoon'.split()
SCENES='waterfall mountain forest beach sunset bridge castle lake lighthouse windmill house church city temple desert rainbow cave iceberg moon tree river garden volcano balloon'.split()
assert len(ANIMALS)==41 and len(SCENES)==24 and not set(ANIMALS)&set(SCENES)
def family(group):
    if group=='animals':
        import wide_animals as module
        assert list(module.LABELS)==ANIMALS
    elif group=='scenes':
        import wide_places as module
        assert list(module.LABELS)==SCENES
    else:raise ValueError(group)
    return module
def training_pair(label,slot):
    if label.startswith('pose-'):
        import wide_players
        return wide_players.pair(label,slot)
    if label.startswith('plate-'):
        import wide_ground
        return wide_ground.pair(label[6:],slot)
    from wide_curriculum import TEXT,pair
    if slot<4 and label in TEXT:return pair(label,slot)
    group='animals' if label in ANIMALS else 'scenes' if label in SCENES else None
    if group:return family(group).pair(label,slot)
    raise KeyError((label,slot))
def validate(group,max_slots):
    from wide_terms import CUES,EXTRA
    module=family(group)
    labels={}
    catalog=[]
    for name in module.LABELS:
        labels[name]=set()
        for n in range(max_slots):
            pair=training_pair(name,n)
            assert isinstance(pair,list) and len(pair)==2
            assert pair==module.pair(name,n) and pair[0]['tags']==pair[1]['tags']
            for record in pair:
                assert isinstance(record['tags'],list) and isinstance(record['prompt'],str)
                assert set(record['tags'])<=CUES.keys()|EXTRA.keys(),(record['tags'],name)
                catalog.append(record['prompt']);labels[name].update(record['tags'])
    print(group,len(labels),'nouns',len(set(catalog)),'unique captions',sum(map(len,labels.values())),'tagged combinations')
if __name__=='__main__':
    import sys
    validate(sys.argv[1],int(sys.argv[2]))
