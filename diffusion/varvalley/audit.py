"""Replay paired rainbow placement with independently substituted arch geometries."""
from pathlib import Path
import sys,json,numpy as np
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent))
import varvalley as v
rows,x=v.load(None)
pairs=list(v.paired(None))
assert len(pairs)==64
assert set(r['source'] for r in rows if r['split']=='train').isdisjoint({r['source'] for r in rows if r['split']!='train'})
for r,a,b in pairs:
    assert np.array_equal(v.apply_rainbow(a,r),b)
    d=v.depth(r)
    assert np.array_equal(d,v.depth(r['pair']))
    assert (d[102:107,64:129]==7).all()
    assert ((v.overlay(r)==16)|(d==0)).all()
    assert set(np.unique(v.bands(r)))==set(range(9))
    for t,_,_ in pairs:
        y=v.apply_rainbow(a,t,sky=d==0)
        assert np.array_equal(y[d!=0],a[d!=0])
        assert ((y!=a)&(d==0)).any()
report=dict(pairs=len(pairs),crossProduct=len(pairs)**2,selection=v.manifest()['selection'],
            margin='All arch changes confined to target sky',transfers='Geometry QA only')
print(report)
(root/'audit.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8',newline='\n')
