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
        x,y=a[target]
        return np.s_[max(0,2*y-radius):min(128,2*y+2+radius),max(0,2*x-radius):min(192,2*x+2+radius)]
    def present(key,label,radius=3):
        return bool(np.any(p[nearby(key,radius)]==IDS[label]))
    def touches(key,one,another,radius=10):
        region=p[nearby(key,radius)]
        left=np.isin(region,[IDS[k] for k in one])
        right=np.isin(region,[IDS[k] for k in another])
        return bool((left[1:]&right[:-1]).any() or (left[:-1]&right[1:]).any() or (left[:,1:]&right[:,:-1]).any() or (left[:,:-1]&right[:,1:]).any())
    tests['collar']=present('neck','collar',4)
    for s in ['near','far']:
        tests[s+'Hand']=present(s+'Grip',s+'Hand',3)
        tests[s+'Foot']=present(s+'Foot',s+'Foot',3)
        if act in ['snowboarding','skateboarding','surfing']:
            tests[s+'Board']=touches(s+'Contact',[s+'Foot','binding'],['rail','board'])
        if act=='cycling':
            tests[s+'Bar']=touches(s+'Grip',[s+'Hand'],['handlebar'])
            tests[s+'Pedal']=touches(s+'Pedal',[s+'Foot'],[s+'Pedal'])
    if act=='cycling':
        tests['saddle']=touches('saddle',['torso','nearLeg','farLeg','belt','trim'],['saddle'],12)
        tests['frontHub']=present('frontAxle','frontWheel',9)
        tests['rearHub']=present('rearAxle','rearWheel',9)
    if act=='sleeping':
        tests['pillow']=present('pillow','pillow',20)
        tests['cover']=present('hip','blanket',8)
    if act=='skateboarding':
        tests['frontTruck']=touches('frontAxle',['frontWheel'],['truck','board'])
        tests['rearTruck']=touches('rearAxle',['rearWheel'],['truck','board'])
    return tests

if __name__=='__main__':
    from collections import Counter
    src=ROOT/'out2x'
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
            if not value:bad[r['action'],r['gesture'],name]+=1
    print('Issue counts',sum(bad.values()))
    for k,n in sorted(bad.items()):print(k,n)
