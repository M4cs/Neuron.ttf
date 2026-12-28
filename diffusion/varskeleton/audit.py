from pathlib import Path
import hashlib,json,sys
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import varskeleton as v
source=json.loads((ROOT/'js.json').read_bytes())
h=hashlib.sha256();mirrors=0
for r in v.M['rows']:
    p=v.layers(r)
    assert p.anchors==v.geometry(r)
    assert p.neck==[p.face[0],p.face[1]+9]
    assert np.array_equal(v.composite(*(getattr(p,k) for k in v.ORDER)),v.composite(p.back,p.front))
    for k in ['back','front','backParts','frontParts']:
        h.update(getattr(p,k).tobytes())
    if r['color']=='blue':
        other=v.layers(dict(r,facing='right'))
        assert other.anchors=={k:[95-x,y] for k,(x,y) in p.anchors.items()}
        for k in v.ORDER:
            for label in (k,k+'Parts'):
                assert np.array_equal(getattr(other,label),getattr(p,label)[:,::-1])
        mirrors+=1
    if r['action']=='sleeping':
        assert (v.layers(r,mask=False).controls==16).all()
        assert (p.controls!=16).any()
assert h.hexdigest()==source['sha']
print(len(v.M['rows']),'Python matches JS,',mirrors,'mirror geometries and mask opt-out passed.')
