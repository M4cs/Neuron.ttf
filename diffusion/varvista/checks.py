"""Synthetic sampler checks. No images or checkpoints are read."""
from data import schedule,probabilities,sha
import numpy as np

def main():
    toy=[dict(group='burst',category='red')]*40+[dict(group='one',category='red'),dict(group='two',category='red')]
    toy+=[dict(group='g'+str(i),category='green') for i in range(70)]
    p,detail=probabilities(toy,['red','green'])
    share=detail['red']['commonsMass']
    assert np.isclose(sum(p[:42]),share) and share<.5
    assert np.isclose(p[:42].max()/share,3./42)
    assert np.isclose(p[40],p[41]) and np.isclose(p[-1],(1-share)/70)
    labels=['a','b','c','d','e','red','green']
    n,plan,caps=schedule(3125,toy,labels,1000,56,616130)
    assert n==20 and caps==detail and plan.shape==(1000,56)
    assert all((plan[:,:n]<3125).ravel()) and np.all(plan[:,n:]>=3125)
    assert np.array_equal(plan,schedule(3125,toy,labels,1000,56,616130)[1])
    p_red=(plan[:,n:]<3125+42).mean()
    assert abs(p_red-share)<.02
    print(dict(planHash=sha(plan),conditionalMass=detail['red']['maxGroupAfter'],fractionRed=p_red))
    heavy=[dict(group='burst',category='rare')]*103+[dict(group='one',category='rare')]
    heavy.extend([dict(group='g'+str(i),category='frequent') for i in range(200)])
    z,detail=probabilities(heavy,['rare','frequent'])
    r=detail['rare']
    assert np.isclose(r['maxImageBefore'],.2) and np.isclose(r['maxImageAfter'],3./104)
    assert np.isclose(r['relativeWeight'],.20) and np.isclose(z[:104].sum(),1/6)
    print(r)
def diagnostics():
    # Fixed numerical fixtures, synthetic matrices only.
    import metrics,postfit,gallery,copies,probe,proof
    rng=np.random.default_rng(123456)
    n=8
    names=tuple('sample-'+str(j) for j in range(n))
    q=rng.integers(0,256,(n*3*4,64,96,3),dtype='u1')
    y=np.tile(np.repeat(np.arange(n),4),3)
    g=np.repeat([1.,1.7,2.5],n*4)
    s=np.tile(np.arange(4),n*3)
    desc=metrics.describe(q)
    scores=metrics.predict(desc,y,desc,k=1)
    assert all(np.array_equal(z,y) for z in scores.values())
    near=metrics.nearest(q,q)
    assert all((d==0).all() for _,d in near.values())
    known,peak,crop,runner=copies.transformed(metrics.pool(q,4),q.astype('f'))
    assert np.array_equal(known,np.arange(len(q))) and peak.min()>.9999 and not crop.any()
    bank={'train':([dict(index=j,dataset='test') for j in range(len(q))],y,q,near)}
    original=gallery.classes
    try:
        gallery.classes=lambda:names
        assert len(gallery.indexed(q,y,s,g,bank,scores))==len(q)
        checks=gallery.summarize(q,y,s,g,bank,scores)
        assert checks['1.7']['proxy']['mixed']['new']==1.
    finally:gallery.classes=original
    repeated=postfit.interval(np.ones(10),np.repeat(np.arange(5),2))
    assert repeated['lo']==repeated['hi']==1
    probe.setup()
    x=probe.base(q[:8]);shuffled=probe.scramble(x)
    assert probe.torch.equal(x.flatten(2).sort().values,shuffled.flatten(2).sort().values)
    print('Synthetic checks passed for 8 classes, 3 guidance values and 4 seeds')
if __name__=='__main__':main();diagnostics()
