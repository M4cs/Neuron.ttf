"""Separate noun information from the domain shift to tiny sprites. No challenge targets enter fitting."""
from experiments import *

def diagnostic(model,b,held,known):
    x,names=held
    select=np.array([w not in known for w in names])
    mode,p=predict(model,names,b)
    p=p[select]
    nll=np.stack([-np.log(np.take_along_axis(p,y[None,:,:,None],axis=3)).mean((1,2,3)) for y in x[select]])
    rng=np.random.default_rng(1337)
    shuffle=np.argsort(rng.random((10000,len(nll))),axis=1)
    null=nll[np.arange(len(nll))[None,:],shuffle].mean(1)
    return dict(correct=float(nll.diagonal().mean()),shuffleMean=float(null.mean()),shuffleStd=float(null.std()),
            shuffleAsGood=int((null<=nll.diagonal().mean()).sum()),repetitions=len(null))

def run():
    (a,new),held=evidence()
    known={'robot','fox','toad','owl','rabbit','cat'}
    results={}
    for method in ['cast','mixed10','mixed50','separate']:
        for seed in SEEDS:
            path=OUT/f'local-{method}-{seed}.npz'
            with np.load(path,allow_pickle=False) as data:b=data['book']
            model=learn_prior(a,new,b)
            pooled=learn_prior(a,np.array(['pooled']*len(a)),b)
            score,mode=score_prior(model,held,b,known)
            raw,_=score_prior(pooled,held,b,known)
            # Is an apparent new conditional sample an exact or close copy of a training item?
            match=(mode[:,None]==a[None,:]).mean((2,3))
            closest=match.max(1)
            assert not (closest==1).any()
            result=dict(conditional=score,pooled=raw,permutation=diagnostic(model,b,held,known),
                       closestTrainingPixelAgreement=closest.tolist(),meanClosest=float(closest.mean()))
            results.setdefault(method,{})[seed]=result
        for key in ('conditional','pooled'):
            q=[r[key]['new'] for r in results[method].values()]
            print(method,key,*[round(float(np.mean([r[k] for r in q])),4) for k in
                  ('pixelNats','alphaIoU','ink','edgeF1','rank','rankTop1')],flush=True)
    save(ROOT/'controls.json',results)
if __name__=='__main__':run()
