"""Build a local specimen. Script prepares a line of text and never draws."""
from compare import *
import sys,math
sys.path.insert(0,str(LAT.parent))
from grammar import Parse
from infer import Sampler
from PIL import Image
import numpy as np
TRIALS=[
('a golden cat playing the piano beside a pine forest lake at dawn',2),
('a blue toad driving a car beneath a cherry blossom tree at sunset',3),
('a blue fox fishing by the canal at dawn',5),
('a red panda in the mountains at sunset',7),
('a whale beside the ocean at sunset',14),
('a red fox playing guitar by the sea cliffs in daylight',7),
('a rocket in the city at night',8),
('a butterfly beneath a cherry blossom tree at sunset',13),
('a penguin beside a pine forest lake at dawn',2),
('a silver robot riding a motorcycle through the mountains at sunset',5),
('a purple winged fox',7),('a duck by the canal at dawn',10)]
WILD=[('a pelican riding a bicycle in a rainbow valley',0),('a fox running in a meadow',1),('a rabbit surfing',2),
      ('a raccoon riding a motorcycle in the city',3),('a red panda eating noodles',1),('a robot pouring coffee into a cup',1),
      ('a wizard holding a glowing crystal',0),('a cat skateboarding by the beach',1),('a purple whale in space',4),
      ('a cow jumping over the moon',0),('a spaceship approaching a planet',4),('a floating medieval castle',4)]
TITLES=['Pelican','Fox','Surf','Motorbike','Noodles','Coffee','Crystal','Skate','Whale','Moon','Orbit','Castle']
LINKED=[('a wizard eating a blackberry',107),('a wizard eating an apple',107),('a wizard eating a pizza',107),
    ('a red panda eating a blackberry',107),('a pelican riding a bicycle in a rainbow valley',0),('a toad drinking a potion in a workshop',0),
    ('a rabbit throwing a strawberry in a meadow',107),('a rabbit catching a strawberry in a meadow',107),('a cat lifting a violin in a forest',1),
    ('a fox running in a meadow',1),('a tiger riding a motorcycle in tokyo',1),('a cow jumping over the moon',0)]
def page(key,title,samples=None):
    samples=samples or TRIALS
    d=LAT/key
    g=get(d/'prior.json')['composition']
    parse=Parse(g); run=Sampler(d,d,trace=False)
    info,woff=transport(key)
    labels=get(LAT/'vardata/nouns/lexicon.json')
    tags={r['name']:r['category'] for r in labels}
    picks=[];cards=[]
    for caption,seed in samples:
        parse(caption)
        tape=run.text(caption,seed)
        pix=run.font.shape(tape,run.steps)
        assert np.array_equal(list(run.sample(tape))[-1][1],pix)
        cards.append(np.uint8(get(d/'codec.json')['palette'])[pix])
        picks.append([caption,seed])
    data=dict(subjects=[[r['phrase'],tags.get(r['actor'],'objects') if 'noun' in r else ('places' if r['actor']=='scene' else 'actions'),r['forms']] for r in g['subjects']],
        places=[[r['phrase'],r['forms']] for r in g['settings']],examples=picks)
    if 'loose' in g:
        d=g['loose']
        data['loose']={k:d[k] for k in ['lex','tags','colors','actions','lights','combine','relamp','empty']}
        data['loose']['colorsEnabled']='dyes' in g
        data['semantic']=[[r['actor'],r['action'],r['color'],g['defaults'][r['phrase']],r.get('secondary')] for r in g['subjects']]
        data['settings']=[[r['setting'],r['light']] for r in g['settings']]
        data['titles']=['Noodles','Coffee','Crystal','Portrait','Whale','Submarine','Tokyo','Castle','Autumn','Owl','Kitten','Fox']
    if 'stencil' in g:
        for attr in ['first','count','motion','groups','bodyTable','relations']:
            if attr in d:data['loose'][attr]=d[attr]
        data['titles']=TITLES
        if d.get('binding'):
            data['loose']['binding']=d['binding']
            data['titles']=['Blackberry','Apple','Pizza','Red panda','Pelican','Potion','Throw','Catch','Violin','Fox','Tokyo','Moon']
        data['privateKeys']=[i for i,r in enumerate(g['subjects']) if r.get('template')]
        data['anatomy']=g['stencil']['custom']
        data['motions']=[k for k in g['stencil']['templates']]
        data['shapes']=[v[0] for v in g['stencil'].get('profiles',[])]
    data['steps']=run.steps
    data['sites']=run.n
    data['size']=info['bytes']
    data['name']=key
    lib=json.dumps(data,separators=(',',':'),ensure_ascii=False)
    assert '<' not in lib and '@@' not in lib
    subs=dict(UI=(HERE/'field.js').read_text(encoding='utf8'),DATA=lib,FONT=b64encode(woff).decode('ascii'),CAPTION=escape(picks[0][0]),SEED=str(picks[0][1]),
              TEXT=escape(run.text(*picks[0])),KB=f'{info["bytes"]/1000000:.2f}',COUNT=f"{g.get('stencil',{}).get('count',len(labels)):,}",
              ACTIONS=str(len({r['action'].replace('painting wizard','painting') for r in g['subjects'] if (r['actor']!='scene' or (r.get('template') and not r['action'].startswith('show '))) and 'noun' not in r and not r.get('noVerb')})),
              PLACES=str(len({r['setting'] for r in g['settings']})),KEY=key,GRID=f'{run.w} × {run.h}',STEPS=str(run.steps),RES=str(run.font.W)+' × '+str(run.font.H))
    out=(HERE/'field.html').read_text(encoding='utf8')
    for k,v in subs.items():out=out.replace('@@'+k+'@@',v)
    assert '@@' not in out and not re.search(r'<(img|svg|canvas|video|iframe|object)\b',out)
    OUT.mkdir(exist_ok=True,parents=True)
    path=OUT/(title+'.html')
    path.write_bytes(out.encode('utf8'))
    save(OUT/(title+'.json'),dict(font=info,page=h(path.read_bytes()),samples=samples))
    np.savez_compressed(OUT/(title+'-frames.npz'),a=np.stack(cards))
    print(path,len(out),flush=True)
if __name__=='__main__':
    g=get(LAT/sys.argv[1]/'prior.json')['composition']
    if 'loose' in g:
        from varcheck import DEMO
        page(sys.argv[1],sys.argv[2],LINKED if 'binding' in g['loose'] else WILD if 'stencil' in g else DEMO)
    else:page(sys.argv[1],sys.argv[2])
