"""Finite syntax for the six design families. The lexical rules are authored."""
from detail import *
from grammar import grammar,Parse,DEFAULT,LIGHTS,PLACES,TIMES

CAST=ROOT/'cast'
PLAN=get(ROOT.parent/'caststudy/plan.json')
EXAMPLES=[
    'a blue toad driving a car','a cat playing the piano',
    'a robot reading a book beside a pine forest lake at dawn',
    'a fox playing guitar in a quiet harbor at sunset',
    'an owl fishing beside a city canal at dawn',
    'a flying rabbit in the moonlight',
    'a purple winged fox','a lonely robot fishing beneath a cherry blossom tree at sunset',
    'a rose rabbit driving a car by a lake at sunset',
    'a golden owl playing the keyboard at sunrise',
    'a blue cat reading by the water','a green toad playing a guitar by the canal']
ALIASES={'robot':['robot','automaton'],'toad':['toad','frog'],'cat':['cat','kitten'],'fox':['fox'],'owl':['owl'],'rabbit':['rabbit','bunny']}
VERBS={
    'driving':['driving a car','driving','driving a convertible','at the wheel','behind the wheel','steering a car','in a car','drives a car'],
    'playing keys':['playing the piano','playing a keyboard','playing keys','playing piano','playing the keyboard','playing a piano','at the piano','playing an electric keyboard'],
    'reading':['reading a book','reading','with a book','reading a story'],
    'playing guitar':['playing guitar','playing a guitar','playing the guitar','strumming a guitar'],
    'fishing':['fishing','catching fish','fishing with a rod'],
    'flying':['flying','flying through the sky','with wings','soaring','in flight']}
def make():
    settings=grammar()['settings']
    for s in settings:
        if s['setting']=='cherry pond':
            s['forms'].extend('by a cherry blossom pond '+t for t in TIMES[s['light']])
    subjects=[];defaults={}
    for actor,spec in PLAN['actors'].items():
        for k,action in enumerate(PLAN['actions']):
            for color in [None,*spec['colors']]:
                forms=[]
                for noun in ALIASES[actor]:
                    who=((color+' ') if color else '')+noun
                    forms+=['a '+who+' '+verb for verb in VERBS[action]]
                    if action=='fishing':forms.append('a lonely '+who+' fishing')
                    if action=='flying':forms+=['a '+(color+' ' if color else '')+'winged '+noun,'a flying '+who]
                place,light=DEFAULT.get((actor,action),('cherry pond','sunset') if action=='driving' else ('harbor','dawn') if action=='playing keys' else (PLACES[k%4],LIGHTS[k%4]))
                for word in forms:
                    assert word not in defaults
                    defaults[word]=PLACES.index(place)*4+LIGHTS.index(light)
                subjects.append(dict(phrase=forms[0],forms=forms,action=action,color=color,actor=actor))
    c=dict(subjects=subjects,settings=settings,actions=PLAN['actions'],defaults=defaults,articles=['a ','an ','the ',''])
    parser=Parse(c)
    total=sum(len(s['forms']) for s in subjects)*len(c['articles'])*(1+sum(len(v['forms']) for v in settings))
    print(len(subjects),len(settings),total,'spellings',len(subjects)*len(settings),'combinations')
    cases=[]
    for p in EXAMPLES:
        i,j=parser(p)
        focus=subjects[i]
        scene=settings[j%16]
        cases.append(dict(prompt=p,subject=i,world=j,actor=focus['actor'],action=focus['action'],color=focus['color'],
                           setting=scene['setting'],light=scene['light'],heldAction=PLAN['held'][focus['actor']]==focus['action']))
    return c,cases

def template():
    c,cases=make()
    return dict(prompts=EXAMPLES,aliases={},composition=c,structural=True)

if __name__=='__main__':
    CAST.mkdir(exist_ok=True)
    c,cases=make()
    put(CAST/'grammar.json',c)
    put(CAST/'cases.json',cases)
    print('Matched',len(cases),'featured captions,',sum(p['heldAction'] for p in cases),'held-out actions')
