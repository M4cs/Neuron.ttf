"""Preserve the first noise symbol while independently drawing two high prefixes.
The editor's seed+64 is an intentional intervention and can exaggerate changes.
"""
from numerical import *
from itertools import combinations
d=PH/'comparisons'/'heldmode'
models=['solis','harbor']
labels=['a cat','a dog']
def dist(x,y):
    def low(a):return a.reshape(-1,8,16,12,16,3).mean((2,4),dtype='f')
    def tone(a):
        gray=(a@np.array([.299,.587,.114],'f')).reshape(len(a),-1)
        v=gray-gray.mean(-1,keepdims=True)
        return v/np.maximum(np.linalg.norm(v,axis=1,keepdims=True),.001)
    a,b=low(x),low(y)
    gap=np.sqrt(np.square(a-b).mean((1,2,3)))
    lum=1-(tone(a)*tone(b)).sum(-1)
    return dict(median=float(np.median(gap)),mean=float(gap.mean()),p10p90=np.percentile(gap,[10,90]).tolist(),
                rmseAbove12=int((gap>12).sum()),toneMedian=float(np.median(lum)),toneAbove05=int((lum>.05).sum()),
                n=len(gap),both=int(((gap>12)&(lum>.05)).sum()))
def run():
    cfg=dict(seed=5320237,shape=[32,2],min=0,maxExclusive=1<<27,approach='Uniform high bits for each pair and each fixed low index, reuse seeds across labels and fonts. No screening.')
    rng=np.random.default_rng(cfg['seed'])
    draw=(rng.integers(0,1<<27,size=(32,2),dtype=np.int64)*32+np.arange(32)[:,None])
    assert (draw>=128).all() and len(np.unique(draw))==64
    plan=d/'random-plan.json'
    guide=dict(**cfg,draw=draw.tolist(),models=models,labels=labels)
    if plan.exists():assert read(plan)==guide
    else:put(plan,guide)
    prior=None
    outcomes={}
    for key in models:
        model=Iris('lumen/'+key,False)
        info=read(d/(key+'.json'))
        assert sha((model.d/'Latent.ttf').read_bytes())==info['font']
        regular=np.load(d/(key+'.npy'))
        assert sha(regular)==info['digest']
        samples=np.empty((2,32,2,128,192,3),'u1')
        provenance=[]
        for i,s in enumerate(labels):
            for j,seeds in enumerate(draw):
                for u,seed in enumerate(seeds):
                    line=model.text(s,int(seed))
                    assert model.alphabet.index(line.split('|')[1][0])==j
                    z=model.font.shape(line,model.steps)
                    ref=list(model.sample(line))[-1][1]
                    assert np.array_equal(z,ref)
                    samples[i,j,u]=model.palette[z]
                    assert model.choices['style']==model.prior['prompts'].index(s)*32+j
                    provenance.append(dict(prompt=s,seed=int(seed),text=sha(line.encode()),choices=model.choices,pixels=sha(samples[i,j,u])))
            print(key,s,len(provenance),'real shapes',flush=True)
        if prior is not None:assert [p['text'] for p in provenance]==prior
        prior=[p['text'] for p in provenance]
        np.save(d/(key+'-random.npy'),samples)
        intact=dist(samples[:,:,0],samples[:,:,1])
        pairs={str(32*i):dist(regular[:,:,0],regular[:,:,i]) for i in (1,2,3)}
        typical=dist(regular.reshape(2,32,4,-1)[:,:,[a for a,b in combinations(range(4),2)]],
                     regular.reshape(2,32,4,-1)[:,:,[b for a,b in combinations(range(4),2)]])
        tilted=dist(regular[:,:,0],np.roll(regular[:,:,0],-1,axis=1))
        choices=np.array([q['choices']['states'] for q in provenance]).reshape(2,32,2,6)
        diff=choices[:,:,0]!=choices[:,:,1]
        outcomes[key]=dict(font=info['font'],digest=sha(samples),cases=provenance,ms=np.percentile(model.font.times,[50,95]).tolist(),
                  fixed=typical,ordinary=pairs,highBits=intact,differentRoot=tilted,center=int(diff[...,2].sum()),allRegions=int(diff.all(-1).sum()))
        print(key,'n+32,64,96',[x['both'] for x in pairs.values()],'random',intact,'center switches',int(diff[...,2].sum()),'changes in root',tilted['both'],flush=True)
    put(d/'random.json',dict(plan=sha(plan.read_bytes()),results=outcomes))
if __name__=='__main__':run()
