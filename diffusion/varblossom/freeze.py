"""Validate provenance, alignments, indices and matte checksums before freezing a local set."""
from inputs import *
import scipy

artifacts=['alpha.npy','ranked.jsonl','credits.txt']
def verify(p):
    train,x=source()
    rows=list(map(json.loads,(p/'ranked.jsonl').read_bytes().splitlines()))
    alpha=np.load(p/'alpha.npy',mmap_mode='r',allow_pickle=False)
    assert alpha.shape==(len(rows),128,192) and alpha.dtype=='u1'
    assert len({r['index']for r in rows})==len(rows)
    assert (p/'credits.txt').read_text('utf8').splitlines()==[r['credit'] for r in rows]
    cats=collections.Counter()
    last={}
    for i,r in enumerate(rows):
        group=r['category'];cats[group]+=1
        assert r['split']=='train' and r['index'] in train
        a=train[r['index']]
        assert all(a[key]==r[key] for key in ('category','split','license','credit','owner'))
        assert r['keySource']==a['key'] and r['pixelsSHA']==a['resized']==digest(x[r['index']])
        assert r['originalSHA']==a['sha256'] and a['credit'] in (dst/'LICENSE.txt').read_text('utf8')
        assert i==r['maskIndex'] and digest(alpha[i])==r['alphaSHA']
        assert r['rank']==cats[group] and 0<r['score']<=last.get(group,1)
        assert 0<r['cx']<192 and 0<r['cy']<128 and 18<=r['radius']<=73
        assert abs(r['cropScale']*r['radius']-46)<1e-5 and abs(r['theta'])<=np.pi/2
        assert r['problem'] is None and r['reject'] is None
        assert alpha[i].max()>250 and alpha[i].min()==0
        assert ((alpha[i]>8)&(alpha[i]<247)).sum()>50
        assert alpha[i,round(r['cy']),round(r['cx'])]>124
        last[group]=r['score']
    assert len(cats)==5
    return dict(rows=len(rows),categories=dict(cats),mask='uint8 N,128,192 original pixels',formula='dest=(xy-[cx,cy])*cropScale+[95.5,63.5]',
                radius='95th percentile of hard foreground distance to centroid in source pixels',
                theta='radians clockwise from +x in image coordinates, undirected major axis modulo pi',
                owners=len(set(r['owner']for r in rows)),trainOnly=True,
                pythonNumpy=np.__version__,pythonScipy=scipy.__version__,
                sha256={**{k:digest((p/k).read_bytes()) for k in artifacts},'LICENSE.txt':digest((dst/'LICENSE.txt').read_bytes())})
def main():
    p=dst/'final'
    report=verify(p)
    for k in artifacts:
        if (dst/k).exists():assert digest((dst/k).read_bytes())==report['sha256'][k],'Frozen files differ'
    for k in artifacts:
        if not(dst/k).exists():(dst/k).write_bytes((p/k).read_bytes())
    assert verify(dst)==report
    write(dst/'summary.json',report)
    print(report)
if __name__=='__main__':main()
