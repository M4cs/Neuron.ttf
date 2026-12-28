"""One finite grammar for the two character teachers and the scenery teacher.

All phrase matching, style and layout selection take place in GSUB. The
reader is authored. No fallback to a different font or name on failure.
"""
from itertools import product
from detail import get,OUT,ROOT
import overgrammar as og
import grammar,castgrammar as cg
from grammar import Parse

# Display-only sentinels. They do not participate in calibration or fitting.
FEATURED=[
 'a silver robot playing guitar under cherry blossoms at night',
 'a green toad reading a book in the mountains at sunset',
 'a blue fox fishing by the canal at dawn',
 'a golden cat driving a convertible in the city at night',
 'a purple rabbit riding a motorbike through the mountains at sunset',
 'a red fox playing the piano by the sea cliffs in daylight',
 'a silver robot riding a motorcycle beside a pine forest lake at dawn',
 'an owl flying through the city at night',
 'a robot riding a motorcycle in the city at night',
 'a cat playing the piano',
 'a blue toad driving a car',
 'a lonely robot fishing beneath a cherry blossom tree at sunset']
def union(*groups):return list(dict.fromkeys(item for group in groups for item in group))

def dictionary(slots=10,worlds=3):
    places=[];settings={};forms={};heads=[];defaults={}
    o=og.dictionary()
    c,_=cg.make()
    sky=get(OUT/'sky-v/coarse/layout.json')['names']
    captions=get(OUT/'sky-v/Sky.json')['prompts']
    assert len(sky)==len(captions)
    for d in o,c:
        for s in d['settings']:
            k=s['setting'],s['light'],s.get('view','profile')
            assert k not in settings
            fs=[f for f in s['forms'] if f not in forms]
            assert fs
            places.append(dict(setting=k[0],light=k[1],view=k[2],forms=fs,phrase=fs[0]))
            settings[k]=len(places)-1
            for t in fs:forms[t]=settings[k]
    for line,(a,s,l) in zip(captions,sky):
        assert line.startswith(a+' ')
        tail=line[len(a)+1:]
        ix=settings[s,l,'profile']
        if tail not in forms:places[ix]['forms'].append(tail);forms[tail]=ix
        else:assert forms[tail]==ix
    actions=union(c['actions'],o['actions'])
    base={'robot':'silver','fox':'red','toad':'blue','rabbit':'blue','owl':'blue','cat':'blue'}
    def add(actor,action,color,variants,ix):
        synonyms=union(variants)
        for f in synonyms:assert f not in defaults,f;defaults[f]=ix
        heads.append(dict(actor=actor,action=action,color=color,forms=synonyms,phrase=synonyms[0]))
    for actor,spec in cg.PLAN['actors'].items():
        ov=og.PLAN['actors'].get(actor,dict(colors=[]))
        for j,act in enumerate(actions):
            names=union(cg.ALIASES[actor],og.NAMES.get(actor,[]))
            verbs=union(cg.VERBS.get(act,[]),og.ACTS.get(act,[]))
            colors=union(spec['colors'],ov['colors'],['purple'] if act=='riding' else [])
            for color in colors:
                variants=[]
                for prefix,noun in product([color+' ']+([''] if color==base[actor] else []),names):
                    who=prefix+noun
                    variants+=['a '+who+' '+verb for verb in verbs]
                    if act=='fishing':variants+=['a lonely '+who+' fishing','a '+who+' catching a fish']
                    if act=='flying':variants+=['a '+prefix+'winged '+noun,'a flying '+who]
                if (actor in og.PLAN['actors'] and act in og.ACTS) or act=='riding':
                    place,light={'driving':('mountains','sunset'),'riding':('city','moonlight'),'fishing':('cherry grove','sunset')}[act]
                else:
                    place,light=grammar.DEFAULT.get((actor,act),('cherry pond','sunset') if act=='driving' else ('harbor','dawn') if act=='playing keys' else (grammar.PLACES[j%4],grammar.LIGHTS[j%4]))
                add(actor,act,color,variants,settings[place,light,'profile'])
    for act in actions:
        add('scene',act,'ambient',['a '+act],settings['cherry pond','sunset','profile'])
    # Camera and light select the shared pose climate. Dawn borrows the
    # daytime foreground lighting on the three-light Overland teacher.
    climates=list(product(og.PLAN['views'],og.PLAN['lights']))
    climate=[climates.index((s['view'],s['light'] if s['light']!='dawn' else 'daylight')) for s in places]
    g=dict(subjects=heads,settings=places,defaults=defaults,articles=c['articles'],actions=actions,
           routing=dict(direct=True,climate=climate,slots=slots,worlds=worlds,climates=len(climates)))
    p=Parse(g)
    for line in FEATURED+og.FEATURED+cg.EXAMPLES+captions:p(line)
    return g
def template(g):return dict(composition=g,structural=True,prompts=FEATURED,aliases={})
if __name__=='__main__':
    g=dictionary();p=Parse(g)
    print(len(g['subjects']),len(g['settings']),len(p.head),len(p.world),4*len(p.head)*(1+len(p.world)))
    for r in get(ROOT.parents[1]/'research/unification-v1.json')['prompts']:
        try: print(r['id'],p(r['prompt']))
        except ValueError: pass
