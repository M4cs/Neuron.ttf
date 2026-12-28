"""Public finite native shape grammar. No English text is evaluated by the UI."""
from itertools import product
from pathlib import Path
import json
ACTORS=['robot','fox','toad']
ACTIONS=['fishing','flying','reading','playing guitar']
PLACES=['cherry pond','pine lake','harbor','canal']
LIGHTS=['sunset','moonlight','daylight','dawn']
COLORS=[None,'blue','red','golden','green','purple','silver','rose','bronze']
WORDS={
    'cherry pond':['beneath a cherry blossom tree','under a cherry blossom tree','by a cherry pond','over a cherry blossom pond','by the cherry blossoms','at a cherry pond'],
    'pine lake':['beside a pine forest lake','by the water','beside a lake','by a lake','over a pine forest lake','over a lake','at the lake'],
    'harbor':['in a quiet harbor','over a quiet harbor','above the lighthouse','in the harbor','at the harbor','by a lighthouse'],
    'canal':['beside a city canal','over a city canal','by a canal','in the city','by the canal']}
TIMES={'sunset':['at sunset','at dusk'],'moonlight':['in the moonlight','at night','by moonlight'],'daylight':['on a sunny day','by day','in daylight'],'dawn':['at dawn','at sunrise']}
DEFAULT={
    ('robot','fishing'):('cherry pond','sunset'),('robot','reading'):('pine lake','dawn'),
    ('fox','flying'):('pine lake','moonlight'),('fox','playing guitar'):('harbor','sunset'),
    ('toad','flying'):('canal','moonlight'),('toad','fishing'):('pine lake','daylight'),
    ('fox','reading'):('cherry pond','daylight'),('robot','flying'):('harbor','dawn'),
    ('toad','playing guitar'):('cherry pond','sunset'),('fox','fishing'):('canal','dawn'),
    ('robot','playing guitar'):('pine lake','moonlight'),('toad','reading'):('harbor','daylight')}
BASELIGHT={'pine lake':'daylight','harbor':'daylight','canal':'dawn','cherry pond':'daylight'}
def grammar():
    env=[];subjects=[];defaults={}
    for place,light in product(PLACES,LIGHTS):
        forms=[p+' '+l for p,l in product(WORDS[place],TIMES[light])]
        if BASELIGHT[place]==light:forms+=WORDS[place]
        if place=='cherry pond':forms+=TIMES[light]
        env.append(dict(setting=place,light=light,phrase=forms[0],forms=forms))
    for actor,action,color in product(ACTORS,ACTIONS,COLORS):
        who=(color+' ' if color else '')+actor
        forms=[who+' '+action]
        if action=='flying':
            forms+=[(color+' ' if color else '')+'winged '+actor,'flying '+who,who+' with wings']
            if color:forms+=[color+' '+actor+' flying through the sky']
        if action=='fishing':forms+=['lonely '+who+' fishing',who+' catching fish']
        if action=='reading':forms+=[who+' reading a book',who+' with a book']
        if action=='playing guitar':forms+=[who+' playing a guitar',who+' playing the guitar',who+' strumming a guitar']
        forms=['a '+s for s in forms]
        p,l=DEFAULT[actor,action]
        for f in forms:defaults[f]=PLACES.index(p)*4+LIGHTS.index(l)
        subjects.append(dict(actor=actor,action=action,color=color,phrase=forms[0],forms=forms))
    return dict(subjects=subjects,settings=env,defaults=defaults)
class Parse:
    def __init__(self,metadata):
        c=metadata
        self.flex=None
        if 'loose' in c:
            from varfree import Reader
            self.flex=Reader(c)
        self.width=len(c['settings'])
        self.activity=[c.get('actions',ACTIONS).index(s['action']) for s in c['subjects']]
        self.head={}
        for i,s in enumerate(c['subjects']):
            for f in s['forms']:
                assert f.startswith('a ')
                self.head[f[2:]]=i,c['defaults'][f]
        self.world={f:i for i,s in enumerate(c['settings']) for f in s['forms']}
        assert len(self.world)==sum(len(s['forms']) for s in c['settings'])
    def __call__(self,text):
        if self.flex is not None:return self.flex(text)
        line=text.removeprefix('a ').removeprefix('an ').removeprefix('the ')
        words=line.split(' ')
        for j in range(len(words),0,-1):
            head=self.head.get(' '.join(words[:j]))
            if head:
                p,default=head
                env=default if j==len(words) else self.world.get(' '.join(words[j:]))
                if env is not None:return p,self.activity[p]*self.width+env
        raise ValueError('Unrecognized prompt '+text)
if __name__=='__main__':
    c=grammar();p=Parse(c)
    out=Path('design/grammar.json')
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_bytes((json.dumps(c,indent=2)+'\n').encode())
    q=json.loads(Path('design/fit/pose/prior.json').read_bytes())
    print(len(c['subjects']),len(c['settings']),len(p.head),len(p.world))
    for s in q['prompts']:print(s,p(s))
    for s in q['aliases']:p(s)
