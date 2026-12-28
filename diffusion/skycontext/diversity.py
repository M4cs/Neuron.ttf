"""Matched 10-draw interventions on 16 flying skies across all 4 environments and 4 lights."""
from panel import *
from skycheck import Cascade
from scipy.ndimage import label
PROMPTS=list(range(48,64))
NOISE=list(range(0,80,8))
ARMS=['selector','parent','child','both','order','quantile']
CANDIDATES=['mode','independent','netMode','net','binary','edgeMode','edge','edgeCold','edgeWarm']
def lines(m,arm):
    """Interleave public entropy pairs. The letters carry only a fixed selector, reveal order and quantile."""
    lines=[]
    pairs=[]
    for idx in PROMPTS:
        for n,s in enumerate(NOISE):
            baseline=m.text(idx,0)
            moving=m.text(idx,s)
            a0,b0=baseline[:-1].split('|')
            an,bn=moving[:-1].split('|')
            assert a0==an
            z=np.array(list(b0[1:])).reshape(16,120,2)
            v=np.array(list(bn[1:])).reshape(16,120,2)
            mix=z.copy()
            if arm in ['parent','both']:mix[:,:72:3]=v[:,:72:3]
            if arm in ['child','both']:
                mix[:,:72:3]=z[:,:72:3] if arm=='child' else v[:,:72:3]
                mix[:,:72].reshape(16,24,3,2)[:,:,1:]=v[:,:72].reshape(16,24,3,2)[:,:,1:]
                mix[:,72:]=v[:,72:]
            if arm=='order':mix[...,0]=v[...,0]
            if arm=='quantile':mix[...,1]=v[...,1]
            sel=n%8 if arm=='selector' else 0
            lines.append(a0+'|'+m.meta['alphabet'][sel]+''.join(mix.ravel())+'.')
    return lines
def metrics(x,z,p):
    n=len(PROMPTS)
    a,b=np.triu_indices(10,1)
    def contrast(value):
        w=value.reshape(n,10,*value.shape[1:])
        return (w[:,a]!=w[:,b]).reshape(-1,*value.shape[1:])
    d=contrast(x)
    # Pairwise connected changes in the final image. Geometric only, does not infer semantics.
    areas=d.sum((1,2))
    biggest=np.zeros(len(d),int)
    masses=np.zeros(len(d),int)
    for j in np.flatnonzero(areas):
        comp,num=label(d[j])
        hist=np.bincount(comp.ravel())[1:]
        biggest[j]=hist.max()
        masses[j]=hist[hist>=64].sum()
    # A changed 8×8 cell is counted as structural only when at least half its visible cells change.
    broad=d.reshape(-1,16,8,24,8).sum((2,4))>=32
    def statistics(v):
        hashes=np.array([hashlib.sha256(row.tobytes()).hexdigest() for row in v]).reshape(n,10)
        return float(np.mean([len(set(g)) for g in hashes]))
    return dict(visible=float(d.mean()),coarse=float(contrast(p).mean()),child=float(contrast(z).mean()),
                halfChanged8x8=float(broad.mean()),largestConnected=float(biggest.mean()),largeAreaFraction=float(masses.sum()/max(1,areas.sum())),
                distinctPixels=statistics(x),distinctCoarse=statistics(p))
def runstudy(i):
    m=Cascade(STYLE if i==2 else SOURCE,trace=False)
    result={}
    for arm in ARMS:
        samples=lines(m,arm)
        f,a,b=[np.stack(parts).astype('uint16') for parts in zip(*(m.parse(line) for line in samples))]
        ids=np.arange(160).reshape(-1,10)
        def constant(t):return np.array_equal(t[ids],np.repeat(t[ids[:,:1]],10,axis=1))
        assert constant(f)==(arm!='selector')
        assert constant(a)==(arm in ['selector','child'])
        assert constant(b)==(arm in ['selector','parent'])
        reported={}
        for role in CANDIDATES:
            p=generate(i,role,f,a)
            z=generate(1,role,expand(p),b)
            x=image(z)
            d=metrics(x,z,p)
            if role=='net':
                for j in range(0,len(samples),13):m.font.test(samples[j],x[j],16)
            if role=='mode' and arm!='selector':assert d['visible']==0
            if role=='independent' and arm=='order':assert d['visible']==0
            if role in ('netMode','edgeMode') and arm=='quantile':assert d['visible']==0
            if arm=='child':assert d['coarse']==0
            if role in ['net','edge','mode','edgeMode']:
                print(LEVELS[i],arm,role,*(round(d[k],6) for k in ['visible','halfChanged8x8','largestConnected','largeAreaFraction']),flush=True)
            reported[role]=d
        result[arm]=dict(inputs=hashlib.sha256(('\n'.join(samples)+'\n').encode()).hexdigest(),models=reported)
    save(ROOT/(LEVELS[i]+'-diversity.json'),dict(prompts=PROMPTS,seeds=NOISE,pairs=720,shapedPerArm=len(range(0,160,13)),arms=result))
if __name__=='__main__':
    preflight();style_preflight()
    for i in [2,0]:runstudy(i)
