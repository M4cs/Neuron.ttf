"""Finite phrase recognizer and independent actor/world routing for Overland."""
from itertools import product
import json
from pathlib import Path
from grammar import Parse
D=Path(__file__).resolve().parent
PLAN=json.loads((D.parent/'scenestudy/plan.json').read_bytes())
PLACES={'mountains':['through the mountains','in the mountains','past the mountains','in the hills'],
        'cherry grove':['beneath a cherry blossom tree','under cherry blossoms','beneath cherry blossoms','under a cherry blossom tree','in a cherry grove'],
        'sea cliffs':['by the sea cliffs','beside the ocean','by the ocean','along the coast','at the beach'],
        'city':['in the city','through the city','downtown','past the skyline']}
SUN={'sunset':['at sunset','at dusk'],'moonlight':['at night','in the moonlight','under the moon'],'daylight':['in daylight','by day','on a sunny day']}
VIEW={'profile':['','in profile'],'high side':['from above','from a high angle'],'low side':['from below','from a low angle']}
ACTS={'driving':['driving a convertible','driving a car','driving','drives a car','driving the car','behind the wheel','in a car','in a convertible','driving a sports car','steering a car'],
      'riding':['riding a motorbike','riding a motorcycle','riding a bike','riding a motor cycle','riding','on a motorcycle','on a motorbike','racing a motorcycle','riding a scooter'],
      'fishing':['fishing with a rod','fishing','catching fish','angling','fishing with a fishing rod','using a fishing rod','going fishing','casting a line','sitting on a dock fishing']}
NAMES={'fox':['fox','vixen'],'toad':['toad','frog'],'robot':['robot','android']}
FEATURED=[
 'a fox driving a convertible through the mountains at sunset',
 'a blue toad driving a car',
 'a robot riding a motorcycle in the city at night',
 'a toad fishing by the sea cliffs in daylight',
 'a lonely robot fishing beneath a cherry blossom tree at sunset',
 'a purple fox riding a motorbike along the coast at sunset',
 'a red robot driving a sports car through the city at night from below',
 'a green frog on a motorcycle through the mountains in daylight',
 'a golden fox fishing under cherry blossoms in the moonlight from above',
 'a bronze robot fishing in the mountains at sunset',
 'a rose toad driving a convertible in the city at night',
 'a blue fox driving a car under cherry blossoms in daylight']
def dictionary(slots=10,worlds=3):
    settings=[];heads=[];defaults={}
    for place,light,view in product(PLAN['settings'],PLAN['lights'],PLAN['views']):
        forms=[p+' '+l for p,l in product(PLACES[place],SUN[light])]
        if light=='sunset':forms+=PLACES[place]
        if place=='mountains':forms+=SUN[light]
        forms=[(f+' '+v).strip() for f,v in product(forms,VIEW[view])]
        settings.append(dict(phrase=forms[0],setting=place,light=light,view=view,forms=forms))
    for actor,action in product(PLAN['actors'],PLAN['actions']):
        spec=PLAN['actors'][actor]
        for j,color in enumerate(spec['colors']):
            forms=[]
            for prefix,noun in product([color+' ']+([''] if not j else []),NAMES[actor]):
                who=prefix+noun
                forms+=['a '+who+' '+word for word in ACTS[action]]
                if action=='fishing':forms+=['a lonely '+who+' fishing','a '+who+' catching a fish']
            setting,light={'driving':('mountains','sunset'),'riding':('city','moonlight'),'fishing':('cherry grove','sunset')}[action]
            default=next(i for i,s in enumerate(settings) if s['setting']==setting and s['light']==light and s['view']=='profile')
            for f in forms:assert f not in defaults;defaults[f]=default
            heads.append(dict(actor=actor,action=action,color=color,phrase=forms[0],forms=forms))
    g=dict(subjects=heads,settings=settings,defaults=defaults,articles=['a ','an ','the ',''],actions=PLAN['actions'],
           routing=dict(slots=slots,worlds=worlds,climates=len(PLAN['views'])*len(PLAN['lights'])))
    parser=Parse(g)
    for prompt in FEATURED:parser(prompt)
    return g
def select(g,i,v,seed):
    r=g['routing'];s=r['slots']
    if r.get('direct'):
        slot=r['climate'][v%len(g['settings'])]*s+seed%s
        return r['actorIds'][i][slot],r['worldIds'][v][(seed//s)%r['worlds']]
    return (i*r['climates']+v%r['climates'])*s+seed%s,v*r['worlds']+(seed//s)%r['worlds']
def sample(g,i,j):
    h=g['subjects'][i]
    return h['phrase']+' '+g['settings'][j]['phrase']
def template(g):return dict(composition=g,structural=True,prompts=FEATURED,aliases={})
if __name__=='__main__':
    g=dictionary();p=Parse(g)
    test=[p(sample(g,i,j)) for i,j in product(range(len(g['subjects'])),range(len(g['settings'])))]
    assert len(set(test))==1296
    print(len(test),'controls',sum(len(s['forms']) for s in g['subjects'])*4*(1+sum(len(s['forms']) for s in g['settings'])),'spellings')
