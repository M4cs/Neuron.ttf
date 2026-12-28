"""Read-only smoke check of the released data contract, not a training job."""
from pathlib import Path
from hashlib import sha256
import json,sys
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import varcast as api

def test():
    assert len({tuple(api.sample_controls(s).values()) for s in range(216)})==216
    assert len(api.TRAIN_PAIRS)==12 and len(api.HELD_PAIRS)==4
    assert all(api.controls({},s)['split']=='train' for s in range(216))
    samples=list(map(json.loads,(HERE/'pilot/selection.jsonl').read_bytes().splitlines()))
    result=sha256()
    try:
        for n,s in enumerate(samples):
            r=s['r'];k=r['robot'],r['bike']
            assert api.split_for(*k)==r['split']
            line=api.controls(r,n,*k)
            x,p,a=api.render(line,n,*k)
            assert a==s['anchors']==api.geometry(line,n,*k)
            assert x.dtype==p.dtype==np.uint8 and x.shape==p.shape==(128,192)
            assert x.max()==16 and p.max()<len(api.PARTS)
            assert np.array_equal(x==16,p==0)
            y,q,b=api.render({**r,'facing':'right'},n+710,*k)
            assert np.array_equal(x[:,::-1],y) and np.array_equal(p[:,::-1],q)
            assert all(b[key]==[95-u,v] for key,(u,v) in a.items())
            result.update(x.tobytes());result.update(p.tobytes())
    finally:api.close()
    print(len(samples),'proofs checked',result.hexdigest())
    return result.hexdigest()
if __name__=='__main__':test()
