"""Reproduce body-only corpus, verify registration, and quantify representative occlusion."""
from display import ROOT,h,shape,OBJECTS,stamp,fixture
from scipy.ndimage import label,distance_transform_edt
from hashlib import sha256
import json,numpy as np,sys
def sha(b):return sha256(b).hexdigest()
def digest(r):return sha(json.dumps(r,sort_keys=True,separators=(',',':')).encode())
def write(k,data,check):
    b=(json.dumps(data,sort_keys=True,indent=2)+'\n').encode()
    if check:assert (ROOT/k).read_bytes().replace(b'\r\n',b'\n')==b,k
    else:(ROOT/k).write_bytes(b)
def stats(v):
    if not v:return None
    return dict(n=len(v),low=round(float(min(v)),5),mean=round(float(np.mean(v)),5),high=round(float(max(v)),5),nonzero=int(np.count_nonzero(v)))
def main(check=False):
    rr,z=h.load('all')
    assert z.dtype==np.uint8 and z.shape==(528,2,128,192)
    assert np.array_equal(np.unique(z),np.arange(17))
    assert not np.any(z[:,:,[0,-1]]!=16) and not np.any(z[:,:,:,[0,-1]]!=16)
    digest_styles={k:sha((ROOT/k).read_bytes().replace(b'\r\n',b'\n')) for k in ['pose.py','art.py','ink.py','__init__.py']}
    manifest=dict(generator=digest_styles,palette=h.PALETTE.tolist(),shape=list(z.shape),rows=digest(rr),pixels=sha(z.tobytes()),split={})
    assert len(set(sha(q.tobytes()) for q in z))==528
    for split in ['train','test']:
        subset,x=h.load(split)
        idx=[r['id'] for r in subset]
        assert all(rr[r['id']]==r for r in subset)
        assert np.array_equal(z[idx],x)
        manifest['split'][split]=dict(count=len(subset),rows=digest(subset),pixels=sha(x.tobytes()),gestures=sorted(set(r['gesture'] for r in subset)))
    assert manifest['split']['train']['pixels']=='9c3d2d311bd1122f755f59cc9b8d495bd242097d8e3c754ced3070679785cf77'
    faces=fixture()
    counts=dict(examples=0,primaryLandmarks=0,validFrontContacts=0,released=0)
    metrics={}
    for i,(r,(rear,front)) in enumerate(zip(rr,z)):
        a=r['anchors'];g=r['gesture'];d=r['design'];action=r['action']
        assert i==r['id'] and h.controls(r)==r
        assert (g<5)==(r['split']=='train')
        assert all(t%4==0 for t in r['face']+r['prop'])
        assert 40<=r['face'][0]<=152 and 36<=r['face'][1]<=92
        assert 24<=r['prop'][0]<=168 and 24<=r['prop'][1]<=104
        assert label(rear!=16,np.ones((3,3),bool))[1]==1
        assert rear[tuple(r['contact'][::-1])]!=16
        counts['examples']+=1
        counts['primaryLandmarks']+=1
        if not r['contacts']:
            assert action=='throwing' and not (front!=16).any()
            counts['released']+=1
        else:
            for point in r['contacts']:
                assert front[tuple(point[::-1])]!=16
                counts['validFrontContacts']+=1
            y,x=np.where(front!=16)
            dist=np.min([np.hypot(x-u,y-v) for u,v in r['contacts']],axis=0)
            assert dist.max()<16
        m=metrics.setdefault((action,r['split']),dict(gripDistance=[],lipDistance=[],occludedFraction=[],bodyJoinedToFace=[],contactOverlap=[],maxFingertipRadius=[]))
        if r['contacts']:m['maxFingertipRadius'].append(float(dist.max()))
        prop=np.full_like(rear,16);stamp(prop,shape(OBJECTS[action]),a['prop'],(24,24))
        m['occludedFraction'].append(float(np.mean(front[prop!=16]!=16)))
        gap=distance_transform_edt(prop==16)
        if action in ('eating','drinking'):m['lipDistance'].append(float(gap[tuple(a['mouth'][::-1])]))
        for other in r['contacts']:
            y,x=np.ogrid[:128,:192]
            region=(y-other[1])**2+(x-other[0])**2<=10**2
            m['gripDistance'].append(float(gap[tuple(other[::-1])]))
            m['contactOverlap'].append(int(np.count_nonzero((prop!=16)&(front!=16)&region)))
        for pic in faces[d]:
            image=np.full_like(rear,16);stamp(image,pic,a['face'],(40,36))
            m['bodyJoinedToFace'].append(int(np.any((image!=16)&(rear!=16))))
    summary={f'{key[0]}/{key[1]}':{k:stats(v) for k,v in group.items()} for key,group in metrics.items()}
    total={k:stats([v for group in metrics.values() for v in group[k]]) for k in next(iter(metrics.values()))}
    audit=dict(checked=counts,measured=summary,total=total,objects=OBJECTS,portraits={d:sha(faces[d].tobytes()) for d in h.DESIGNS})
    write('freeze.json',manifest,check);write('audit.json',audit,check)
    print(counts,total)
if __name__=='__main__':main('--check' in sys.argv)

