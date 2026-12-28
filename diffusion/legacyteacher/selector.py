"""Cross-check retained nouns and authored placements in both compiled native selectors."""
from teacher import *
from readout import DEFAULTS
from actual import hb,font,text_buffer
from collections import Counter
import argparse
KINDS={'ground':'driving','table':'playing keys','water':'fishing','sky':'flying'}
NEGATIVES=['a blue bird','a blue gem','a blue gem stone','a person mage','a star','a crane bird','a star fruit','a blue toad driving a car','a red apple','a flurb','a fox not driving a car','a cow jumping over the moon']
def route(f,spec,alphabet,words,r):
    b=text_buffer(words+'|'+alphabet[r]);hb.shape(f,b)
    return [v.codepoint-spec['first'] for v in b.glyph_infos]
def check(name):
    folder=BANK.parent/name;low=BANK.parent/(name+'96')
    dest=HOME/'results'/name;dest.mkdir(exist_ok=True,parents=True)
    g=read(folder/'Latent.json')['composition']
    assert g==read(low/'Latent.json')['composition']
    alphabet=read(folder/'Latent.json')['alphabet'];assert alphabet==read(low/'Latent.json')['alphabet']
    specs=[read(p/'Selector.json') for p in [folder,low]]
    assert specs[0]==specs[1]
    spec=specs[0]
    fonts=[font(p/'Selector.ttf') for p in [folder,low]]
    # Labels and control slots originate in the physical teacher rows, not parse().
    entries=rows(HOME/'out/rows.jsonl')
    first=spec['a']-len(entries)
    matrix=g['routing'];settings=g['settings'];width=len(settings)
    assert matrix['direct'] and matrix['slots']==10 and matrix['worlds']==3
    source={q['noun']:q for q in g['subjects'] if 'noun' in q}
    assert len(source)==len(entries)
    locations={(q['setting'],q['light'],q['view']):j for j,q in enumerate(settings)}
    assert len(locations)==width
    failures=[];count=Counter();signature=hashlib.sha256()
    start=time.perf_counter();j=0
    for e in entries:
        i=e['id'];k=e['placement'];verb=KINDS[k]
        assert source[i]['actor']==e['name'] and source[i]['action']=='show '+k
        forms=['a '+s for s in e['spellings']]+(['a red apple'] if e['name']=='red-apple' else [])
        assert source[i]['forms']==forms
        slot=g['actions'].index(verb)*width
        default=locations[(*DEFAULTS[k],'profile')]
        for term in forms:
            assert g['defaults'][term]==default
            for scene in range(-len(g['articles']),width):
                r=(j*13+17)%32
                if scene<0:
                    phrase=g['articles'][scene]+term[2:]
                    idx=default
                else:
                    phrase=g['articles'][j%4]+term[2:]+' '+settings[scene]['phrase']
                    idx=scene
                expect=[first+i,spec['a']+matrix['worldIds'][slot+idx][(r//10)%3]]
                got=[route(f,spec,alphabet,phrase,r) for f in fonts]
                count['explicit' if scene>=0 else 'article']+=1
                if any(q!=expect for q in got):
                    failures.append(dict(id=i,s=scene,prompt=phrase,seed=r,expected=expect,observed=got))
                else:count['bothExact']+=1
                signature.update(line([i,phrase,r,*got]))
                j+=1
        if i%250==0:print('checked',name,i,j,len(failures),round(time.perf_counter()-start,2),flush=True)
    controls=[]
    for example in NEGATIVES:
        high,small=[route(f,spec,alphabet,example,0) for f in fonts]
        valid=lambda z:len(z)==2 and 0<=z[0]<spec['a'] and spec['a']<=z[1]<spec['a']+spec['w']
        noun=entries[high[0]-first]['name'] if valid(high) and high[0]>=first else None
        controls.append(dict(prompt=example,noun=noun,validHigh=valid(high),validSmall=valid(small),high=high,small=small))
    hashes=lambda name:[sha(path/name) for path in [folder,low]]
    save(dest/'selectors.json',dict(source=sha(HOME/'out/rows.jsonl'),programs=hashes('Latent.ttf'),selectors=hashes('Selector.ttf'),
        gsub=[digest(f.face.reference_table('GSUB').data) for f in fonts],run=signature.hexdigest(),observations=j,
        nativeShapes=2*j,counts=dict(count),failures=len(failures),firstFailures=failures[:40],controls=controls))
    print('native selectors',name,j,len(failures),round(time.perf_counter()-start,2),flush=True)
    assert not failures,failures[:3]
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('name',nargs='?',default='lextrial')
    check(p.parse_args().name)
