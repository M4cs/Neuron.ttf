"""Check visible downward green tracks. Save a training-only cohort and path controls."""
from stems import *
from screen import marks,reject
from segment import markscore

def pack():
    train,x=source();base=dst/'stemstudy'
    rows,A=load(base);B=np.load(base/'bloom.npy',mmap_mode='r')
    selected=[]
    for r in rows:
        j=r['maskIndex'];ix=r['index']
        assert ix in train
        image=x[ix]
        path=np.asarray(r['path']);widths=path[:,2]
        u=path[:,0];y=path[:,1].astype(int)
        x0=int(round(r['attachX']))
        # Checks on contact, scale, shape, movement and width stability.
        ratio=r['diameter']/r['radius']
        rootOffset=(r['attachX']-r['cx'])/r['radius']
        height=(r['attachY']-r['cy'])/r['radius']
        if not(.039<ratio<.172 and abs(rootOffset)<.43 and .59<height<1.065):continue
        if r['score']<.397 or r['flowerScore']<.25:continue
        if r['diameter']>8.1 or r['length']<18 or r['colorStd']>20:continue
        if r['flank']<.51 or r['green']<.82:continue
        if r['flowerSource']!='v2' and r['flowerScore']<.32:continue
        jitter=float(widths.std()/widths.mean())
        if jitter>.225:continue
        if np.percentile(np.abs(np.diff(u)),90)>.74 or (abs(r['slope'])>.30 and ratio>.132):continue
        if A[j,y,np.rint(u).astype('i4')].min()<68:continue
        if markscore(maps(image),B[j]>127)>=5:continue
        marks0=marks(image,B[j])
        if reject({**marks0,'category':r['category']}):continue
        score=r['score']*math.exp(-.82*jitter-abs(rootOffset)*.47)*(.88+.12*min(1,r['length']/39))
        # Get only observed samples at the photometric ridge. Never generate RGB pixels.
        pixels=image[y,np.rint(u).astype('i4')]
        record=dict(r,score=score,rawScore=r['score'],normWidth=ratio,rootX=rootOffset,rootY=height,
                    widthCV=jitter,colors=pixels.tolist(),adjacent=True,
                    quality='core' if score>=.465 else 'extra')
        selected.append((record,A[j],B[j]))
    selected.sort(key=lambda a:-a[0]['score'])
    keep=[a[0] for a in selected]
    for j,r in enumerate(keep):r.update(maskIndex=j,rank=j+1)
    p=dst/'stems';p.mkdir(exist_ok=True)
    if (p/'LOCK.json').exists():raise RuntimeError('Result is frozen')
    np.save(p/'alpha.npy',np.stack([a for r,a,b in selected]))
    np.save(p/'bloom.npy',np.stack([b for r,a,b in selected]))
    (p/'ranked.jsonl').write_bytes(''.join(json.dumps(r)+'\n'for r in keep).encode())
    (p/'credits.txt').write_bytes(''.join(r['credit']+'\n'for r in keep).encode())
    (p/'LICENSE.txt').write_bytes((dst/'LICENSE.txt').read_bytes())
    report=check(p)
    write(p/'summary.json',report);print(report)
def check(p):
    train,x=source();rows,A=load(p);B=np.load(p/'bloom.npy',mmap_mode='r')
    assert len(rows)==len(set(r['index']for r in rows))==len(A)==len(B)
    assert A.dtype==B.dtype==np.uint8
    assert A.shape==B.shape==(len(rows),128,192)
    assert (p/'credits.txt').read_text('utf8').splitlines()==[r['credit']for r in rows]
    assert (p/'LICENSE.txt').read_bytes()==(src/'LICENSE.txt').read_bytes()
    for j,r in enumerate(rows):
        assert r['maskIndex']==j and r['rank']==j+1 and r['split']=='train' and r['index']in train
        a=train[r['index']]
        for k in ('owner','credit','license','category','index'):assert a[k]==r[k]
        assert digest(A[j])==r['alphaSHA'] and digest(B[j])==r['flowerAlphaSHA']
        assert digest(x[r['index']])==r['pixelsSHA']==a['resized']
        assert r['originalSHA']==a['sha256']
        path=np.asarray(r['path'])
        assert (path[:,1]==np.arange(r['attachY'],128)).all() and len(path)==r['length']
        assert np.allclose(x[r['index'],path[:,1].astype(int),np.rint(path[:,0]).astype(int)],r['colors'])
        assert A[j,127].any() and np.any(nd.maximum_filter(B[j],3)[A[j]>100]>110)
        assert not np.any((B[j]>170)&(A[j]>100))
    return dict(count=len(rows),trainOnly=True,quality=collections.Counter(r['quality'] for r in rows),
        categories=collections.Counter(r['category'] for r in rows),backgrounds=collections.Counter(r['backdrop'] for r in rows),
        medians={k:float(np.median([r[k]for r in rows]))for k in ['normWidth','rootX','rootY','diameter','length','slope','green','flank']},
        owners=len({r['owner']for r in rows}),shape='source-aligned [N,128,192] masks; [x,y,width] path, descending y from attachment through bottom',
        sha256={k:digest((p/k).read_bytes())for k in [*artifacts,'LICENSE.txt','bloom.npy']})
if __name__=='__main__':
    if '--freeze' in sys.argv:
        p=dst/'stems';report=check(p)
        assert report==read(p/'summary.json')
        write(p/'LOCK.json',report)
    else:pack()
