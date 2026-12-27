"""Check the supplemental scene IDs, training observations and visibility around an actor."""
from pathlib import Path
import argparse, json, re, time
import numpy as np
from supplement import Backdrop, settings, extra, landscape, sample
from fields import settings as earlier
from proof import contact, out

def vocab_check(base):
    old={q for e in earlier.values() for q in e['aliases']}
    if base is not None:
        old|=set(json.loads(base.read_bytes())['words'])
    used=set()
    assert len(extra)==32 and not set(extra)&set(earlier)
    for k in extra:
        e=settings[k]
        assert e['aliases'][0]==k
        assert e['sky'] in ('default','none','stars','flat')
        assert re.fullmatch(r'[0-9a-f]{6}( [0-9a-f]{6}){7}', e['palette'])
        for q in e['aliases']:
            assert q not in old and q not in used and re.fullmatch(r'[a-z0-9]+( [a-z0-9]+)*',q),q
            used.add(q)
    print(len(used),'disjoint aliases,',len(extra),'additional scenes')

def test(name,w,n):
    h=w*2//3
    j=97+extra.index(name)
    seed=272123+257*j
    rng=np.random.default_rng(26171+j)
    original=landscape(name,seed)
    assert original.shape==(108,192) and 0<=original.min()<=original.max()<=8
    assert original.dtype==np.uint8 and np.array_equal(original,landscape(name,seed))
    obs=np.stack([sample(name,seed+i,w,h,rng) for i in range(n)])
    assert obs.shape==(n,h,w) and obs.dtype==np.uint8 and obs.max()<8
    votes=np.stack([(obs==q).sum(0) for q in range(8)])
    expected=obs.mean(0)
    projection=np.rint(.86*votes.argmax(0)+.14*expected).astype(np.uint8)
    colors=np.array([list(bytes.fromhex(q)) for q in settings[name]['palette'].split()],np.uint8)
    pixels=colors[projection]
    lum=pixels@np.array([.26,.56,.18])
    tops=(np.arange(h)[:,None]+.5)/h<.20
    sides=abs((np.arange(w)+.5)/w-.5)>.40
    edges=sides|tops
    confidence=votes.max(0)/n
    unique=len(np.unique(obs.reshape(n,-1),axis=0))
    stats=dict(seeds=n, distinct=unique, alignment=round(confidence.mean().item(),4),
          unstable=round((confidence<.5).mean().item(),4),contrast=round(lum.std().item(),2),
          surround_contrast=round(lum[edges].std().item(),2),ink_areas=np.bincount(projection.flatten(),minlength=8).tolist())
    print(name,'distinct',unique,'alignment',stats['alignment'],'contrast',stats['contrast'],'surround',stats['surround_contrast'],flush=True)
    return pixels,stats

def run():
    p=argparse.ArgumentParser()
    p.add_argument('--size',type=int,default=72)
    p.add_argument('--count',type=int,default=128)
    p.add_argument('--base',type=Path)
    p.add_argument('--start',type=int,default=0)
    p.add_argument('--end',type=int,default=32)
    p.add_argument('--prefix',default='addition')
    p.add_argument('--strict',action='store_true')
    a=p.parse_args()
    start=time.monotonic()
    vocab_check(a.base)
    names=extra[a.start:a.end]
    records=[(name,*test(name,a.size,a.count)) for name in names]
    target=a.prefix+'-'+str(a.size)
    contact(records,a.size,4).save(out/(target+'.png'))
    metrics={name:s for name,_,s in records}
    (out/(target+'.json')).write_text(json.dumps(metrics,indent=2)+'\n')
    print('Mean agreement',np.mean([s['alignment'] for s in metrics.values()]),'time',round(time.monotonic()-start,2))
    if a.strict:
        assert len(records)==len(extra) and a.count==128
        for name,stats in metrics.items():
            assert stats['alignment']>=.80 and stats['unstable']<.05,(name,stats)
            assert stats['distinct']==a.count,(name,stats)
            assert stats['contrast']>30 and stats['surround_contrast']>27,(name,stats)
if __name__=='__main__':run()
