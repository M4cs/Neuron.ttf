"""Pin each Sky font, all 768 prompt/selector pairs and every stage of one tape per prompt."""
from core import *
from skycheck import Cascade
import uharfbuzz
def h(x):return hashlib.sha256(x.tobytes()).hexdigest()
def lock(i):
    pin=preflight()
    if i==2:
        style_preflight()
        pin.update(STYLE_PINS)
    name,foldername=('public',SOURCE) if i==0 else ('style',STYLE)
    m=Cascade(foldername,trace=False)
    tests=[(idx,seed) for idx in range(96) for seed in range(8)]
    assert len(m.meta['prompts'])==96
    lines=[m.text(i,s) for i,s in tests]
    fields,a,b=[np.stack(parts).astype('uint16') for parts in zip(*(m.parse(line) for line in lines))]
    assert np.array_equal(fields,m.layout)
    p=run(fields,a,original(i),neutral(i),i)
    z=run(expand(p),b,original(1),neutral(1),1)
    visible=image(z)
    preview=image(original(1)[expand(p),0,8])
    for t,line in enumerate(lines):
        m.font.test(line,visible[t],16)
        if t%8==0:
            m.font.test(line,preview[t],8)
            end=m.test(line)
            assert np.array_equal(visible[t],end)
    data=dict(fields=fields,coarse=a,fine=b,parents=p,children=z)
    np.savez_compressed(OUT/(name+'.npz'),**data)
    delta=float((preview!=visible).mean())
    evidence=dict(pins=pin,prompts=96,seeds=list(range(8)),native=len(lines),mismatches=0,
         lines=hashlib.sha256(('\n'.join(lines)+'\n').encode()).hexdigest(),shaper=uharfbuzz.version_string(),
         step8to16=delta,allStages=96,visible=h(visible),preview=h(preview),hashes={k:h(v) for k,v in data.items()})
    if i==2:
        prior=read(ROOT/'public.json')
        assert all(evidence['hashes'][k]==prior['hashes'][k] for k in ['coarse','fine'])
        assert evidence['lines']==prior['lines']
        x,y=[read(folder(k)/'layout.json') for k in [0,2]]
        assert x['names']==y['names']
        assert all(r[k]==s[k] for r,s in zip(x['poses'],y['poses']) for k in r)
    save(ROOT/(name+'.json'),evidence)
    print(name,'native',len(lines),'step8→16',delta,'per frame',float((preview!=visible).sum()/len(lines)))
if __name__=='__main__':
    for i in [0,2]:lock(i)
