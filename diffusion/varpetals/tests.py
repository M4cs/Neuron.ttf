"""Numerical checks with no test image access, optimization or network calls."""
from metrics import *
from copies import crop,transformed
from review import repeated_interval,balanced_interval,paired_probes
def run():
    # Test identities, rectangular dimensions, nearest search and direct low-resolution integration.
    rng=np.random.default_rng(500)
    x=rng.uniform(0,255,(30,64,96,3)).astype('f')
    q=x[[12,8,2,24]].copy()
    for k,(ix,d) in nearest(q,x).items():
        assert np.array_equal(ix,[12,8,2,24]) and np.max(np.abs(d))==0.
    cf=q[:,:,::-1]
    ix,d=nearest(cf,x)['nativeEither']
    assert np.array_equal(ix,[12,8,2,24]) and np.max(np.abs(d))==0.
    z=pool(q,4)
    assert np.allclose(crop(q,(6,4)),q[:,4:60,6:90].repeat(2,axis=1).repeat(2,axis=2).reshape(4,16,7,24,7,3).mean((2,4)),atol=1.e-4)
    a,b=describe(x)
    assert np.allclose(np.linalg.norm(a,axis=1),1) and np.allclose(np.linalg.norm(b,axis=1),1)
    idx,val,tr,nextbest=transformed(z,x)
    assert np.array_equal(idx,ix) and np.all(val>.99999) and np.all(tr==0) and np.all(nextbest<.5)
    # Balanced categories with the same four paired seeds per stratum.
    y=np.repeat(np.arange(5),4);s=np.tile(np.arange(4),5)
    groups=np.repeat([1.,1.7,2.5],20)
    labels=np.repeat(np.arange(5),6)
    p,ci,delta=paired_probes(np.tile(x[:20],(3,1,1,1)),np.tile(y,3),np.tile(s,3),groups,(a,b),labels)
    assert all(v['2.5']['mean']==0. for v in delta.values())
    assert repeated_interval(np.ones(20),s)=={'mean':1.,'lo':1.,'hi':1.}
    assert balanced_interval(y,y,s)==[1.,1.]
    if not (BASE/'frozen.json').is_file():
        try:ref('test')
        except FileNotFoundError as exc:assert Path(exc.filename).name=='frozen.json'
        else:raise AssertionError('Premature test access')
    print('Synthetic checks passed. No test pixels accessed.')
if __name__=='__main__':run()
