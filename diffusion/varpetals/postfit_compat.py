"""Compatibility shim preserving the predeclared sampler, weights, protocol and scores.
The original in-memory NumPy view may have non-C strides. Hash its canonical NHWC bytes.
"""
import postfit
from metrics import BASE,np,sha,read,dump
from pathlib import Path
import time
def hash_buffer(v):
    return sha(np.ascontiguousarray(v) if isinstance(v,np.ndarray) else v)
def samples():
    result={}
    for name in ('samples','unconditional'):
        loc=BASE/(name+'.npz')
        if loc.exists():
            with np.load(loc,allow_pickle=False) as src:
                result[name]=hash_buffer(src['pix'])
    return result
if __name__=='__main__':
    before=samples()
    stamp=sha(Path(__file__).read_bytes())
    side=BASE/'array-layout.json'
    progress=dict(script=stamp,before=before,heldBefore=(BASE/'denoise.npz').exists(),
             reason='Hash array values as contiguous NHWC bytes when in-memory strides are not C-contiguous')
    dump(side,progress)
    postfit.sha=hash_buffer
    postfit.main()
    after=samples()
    assert all(after[name]==value for name,value in before.items())
    assert all(read(BASE/'postfit.json')['generated'][name]==value for name,value in after.items())
    dump(side,dict(progress,after=after,match=True))
    print('Verified canonical sample hashes',after)
