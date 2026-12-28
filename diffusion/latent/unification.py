"""Regress a frozen set of prompts across the native latent programs.

An exact route and an intact output grid do not prove recognizability.
Every unsupported positive and every unexpected control stays visible.
Track tape equivalence only for matching families with identical encodings.
"""
from detail import *
from infer import Sampler
from skycheck import Cascade
from collections import Counter
import uharfbuzz as hb
import gc
SUITE=ROOT.parents[1]/'research/unification-v1.json'
PIN='c36e1ca3b65a3ae57ef8512b442eb0e5aa7ae2daa0114921d01dc531571f8c97'
def loadtest():
    assert digest(SUITE)==PIN
    q=get(SUITE)
    assert len(q['prompts'])==64==len({s['prompt'] for s in q['prompts']})
    assert [seed%32 for seed in q['seeds']]==list(range(10))
    return q
def model(name):
    if name=='first':return Sampler(ROOT/'b4k2048',ROOT/'audit/compare/low')
    if name=='split':return Sampler(BANK,MODEL)
    if name=='context':return Sampler(OUT/'context',OUT/'context',source=MODEL)
    if name.startswith('sky-'):return Cascade(OUT/name)
    return Sampler(OUT/name,OUT/name)
def route(m,p):
    if isinstance(m,Cascade):return str(m.meta['prompts'].index(p)) if p in m.meta['prompts'] else None
    if hasattr(m,'parse'):
        try:
            i,j=m.parse(p)
            c=m.prior['composition']
            noun,place=c['subjects'][i],c['settings'][j%len(c['settings'])]
            return {k:r[k] for r in (noun,place) for k in ('actor','color','action','setting','light','view') if k in r}
        except ValueError:return None
    c=m.prior['prompts']
    z=p if p in c else 'a '+p.removeprefix('the ')
    value=m.meta.get('aliases',{}).get(z,z)
    return value if value in c else None
def audit(name,out):
    m=model(name)
    q=loadtest()
    final=16 if isinstance(m,Cascade) else m.steps
    results=[]
    time_yes=[]
    for task in q['prompts']:
        p=task['prompt']; index=route(m,p)
        cases=[];outputs=set()
        for seed in q['seeds']:
            line=m.text(p,seed)
            rec=dict(seed=seed,line=sha256(line.encode()).hexdigest())
            if index is not None:
                if isinstance(m,Cascade):image=m.test(line,[final]);latent=list(m.frames(line))[-1][1]
                else:latent,image=m.test(line,[final])
                rec['latent']=sha256(latent.astype('<u2').tobytes()).hexdigest()
                rec['pixels']=sha256(image.astype('u1').tobytes()).hexdigest()
                time_yes.append(m.font.times[-1])
                outputs.add(rec['pixels'])
                rec['valid']=True
            else:
                # Capture an unexpected full output even if the independent
                # grammar rejects it. This must never count as an exact route.
                try:
                    image=m.font.shape(line,final)
                except (IndexError,AssertionError,KeyError,ValueError):rec['valid']=False
                else:
                    rec['valid']=True
                    rec['pixels']=sha256(image.astype('u1').tobytes()).hexdigest()
            cases.append(rec)
        results.append(dict(id=task['id'],expect=task['expect'],family=task['family'],prompt=p,route=index,
                            runs=cases,valid=sum(x['valid'] for x in cases),byteDistinct=len(outputs)))
    full=[r for r in results if r['route'] is not None and r['expect']=='positive']
    false=[r['id'] for r in results if r['expect']=='control' and r['valid']]
    partial=[r['id'] for r in results if r['route'] is None and r['valid'] and r['expect']=='positive']
    score=dict(total=len(results),positives=sum(r['expect']=='positive' for r in results),routed=len(full),unexpected=partial,
        acceptedControls=false,families=dict(Counter(r['family'] for r in full)),medianMs=float(np.median(time_yes)) if time_yes else None)
    put(out/(name+'.json'),dict(suite=PIN,model=name,hash=digest(m.font.path),bytes=m.font.path.stat().st_size,
        resolution=[m.font.W,m.font.H],shaper=hb.version_string(),score=score,results=results))
    print(name,score,flush=True)
def pair(a,b,folder):
    x,y=[get(folder/(n+'.json')) for n in (a,b)]
    assert x['suite']==y['suite']==PIN
    n=0;active=0;correct=0
    for u,v in zip(x['results'],y['results'],strict=True):
        assert u['id']==v['id'] and u['route']==v['route']
        for r,s in zip(u['runs'],v['runs'],strict=True):
            assert r['line']==s['line'] and r['valid']==s['valid']
            n+=1
            if u['route'] is None:continue
            active+=1
            correct+=int(r['latent']==s['latent'])
    print(a,b,n,'identical input and route checks',correct,'of',active,'matching final latents',flush=True)
    assert active==correct
    return dict(high=a,other=b,total=n,active=active,matching=correct)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('models',nargs='*',default=['overland','overland96','wide','wide96','cast','cast96','sky-v','sky-loop','first','split','context'])
    p.add_argument('--out',default='inventory-v1')
    p.add_argument('--pair',nargs=2,action='append')
    a=p.parse_args()
    out=OUT/a.out;out.mkdir(parents=True,exist_ok=True)
    for name in a.models:
        audit(name,out)
        gc.collect()
    pairs=a.pair or [('overland','overland96'),('wide','wide96'),('cast','cast96'),('context','split')]
    put(out/'pairs.json',[pair(k,j,out) for k,j in pairs if k in a.models and j in a.models])
