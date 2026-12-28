"""Inspect visible ownership around each physical contact in full-resolution planes."""
from pathlib import Path
import json
import numpy as np
ROOT=Path(__file__).resolve().parent
PLAN=json.loads((ROOT/'plan.json').read_bytes())
IDS={name:i for i,name in enumerate(PLAN['parts'])}

def contact(p,r):
    a=r['anchors'];act=r['action']
    assert p.shape==(128,192)
    tests={}
    def nearby(target,radius):
        x,y=a[target];x=round(x);y=round(y)
        return np.s_[max(0,2*y-radius):min(128,2*y+2+radius),max(0,2*x-radius):min(192,2*x+2+radius)]
    def present(key,label,radius=3):
        return bool(np.any(p[nearby(key,radius)]==IDS[label]))
    def touches(key,one,another,radius=10):
        region=p[nearby(key,radius)]
        left=np.isin(region,[IDS[k] for k in one])
        right=np.isin(region,[IDS[k] for k in another])
        return bool((left[1:]&right[:-1]).any() or (left[:-1]&right[1:]).any() or (left[:,1:]&right[:,:-1]).any() or (left[:,:-1]&right[:,1:]).any())
    tests['collar']=present('neck','collar',4)
    for side in ['near','far']:
        name=side+'Grip'
        tests[side+'Hand']=present(name,side+'Hand',3)
        tests[side+'Grip']=touches(name,[side+'Hand'],[name],10)
    for side in ['front','rear']:
        tests[side+'Wheel']=present(side+'Contact',side+'Tire',5)
    if act=='riding':
        tests['nearFoot']=present('nearFoot','nearFoot')
        tests['footpeg']=touches('nearPeg',['nearFoot'],['footpeg'])
        tests['saddle']=touches('seat',['torso','nearLeg','farLeg','belt','seam'],['seat'],12)
    if act=='driving':
        tests['door']=present('hip','door',6)
        tests['windshield']=present('windshield','windshieldFrame',4)
        tests['bodyBehindDoor']=not present('hip','torso',3)
        tests['wheelHub']=present('wheelHub','controls',2)
    return tests

if __name__=='__main__':
    from collections import Counter
    src=ROOT/('rough' if '--preview' in __import__('sys').argv else 'out2x')
    meta=json.loads((src/'manifest.json').read_bytes())
    rows=list(map(json.loads,(src/'rows.jsonl').read_bytes().splitlines()))
    u,v=[np.memmap(src/(k+'.u8'),mode='r',dtype='u1',shape=tuple(meta['shape'])) for k in ('backParts','frontParts')]
    bad=Counter()
    for r in rows:
        if r['color']!='blue':continue
        i=r['id']
        p=np.where(v[i]!=0,v[i],u[i])
        result=contact(p,r)
        for name,value in result.items():
            if not value:bad[r['action'],r['gesture'],r['design'],name]+=1
    print('Issue counts',sum(bad.values()))
    for k,n in sorted(bad.items()):print(k,n)
