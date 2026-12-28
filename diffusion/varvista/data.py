"""Split-aware training corpus validation. Held images never enter this loader."""
from model import FLOWERS,PETALS,SOURCE,FLOWER_LABELS,OUT,torch,np,hashlib,json,os
from pathlib import Path
from collections import Counter

def sha(b):
    return hashlib.sha256(np.ascontiguousarray(b) if isinstance(b,np.ndarray) else b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def dump(p,o):
    f=p.with_suffix(p.suffix+'.tmp')
    f.write_bytes((json.dumps(o,indent=2,sort_keys=True,ensure_ascii=False)+'\n').encode())
    os.replace(f,p)
def verify_records(path,labels,is_base):
    index=read(path/'index.json')
    rows=read(path/'rows.json')
    assert all(r['split'] in ('train','test') for r in rows)
    assert all(j==r['index'] for j,r in enumerate(rows))
    group='owner' if is_base else 'group'
    assert all(r[group] and isinstance(r[group],str) for r in rows)
    if not is_base:
        assert all(r['source']=='Wikimedia Commons' for r in rows)
        assert all(r['category'] in labels for r in rows)
        assert (path/'CREDITS.txt').is_file()
        assert index['license']=='https://creativecommons.org/publicdomain/zero/1.0/'
        assert all(r['license']==index['license'] for r in rows)
        if 'audit' in index:assert sha((path/'audit.json').read_bytes())==index['audit']
    train=[r for r in rows if r['split']=='train']
    test=[r for r in rows if r['split']=='test']
    assert set(r['category'] for r in train)==set(labels)
    for key in (group,'resized'):
        overlap={r[key] for r in train}&{r[key] for r in test}
        if overlap:raise RuntimeError(f'Split conflict in {path.name} for {key}, {len(overlap)} values')
    assert len({r['resized'] for r in train})==len(train),'Duplicate training pixels'
    if not is_base:
        for key in ('owner','session','record','md5','sha256','source192'):
            overlap={r[key] for r in train if r.get(key)}&{r[key] for r in test if r.get(key)}
            if overlap:raise RuntimeError(f'Known overlap in {key}, {len(overlap)} values')
    if is_base:
        prev=read(PETALS/'provenance.json')
        assert len(train)==3125 and len(test)==527
        assert all(sha((path/(n+'.json')).read_bytes())==prev[n] for n in ('rows','index'))
        assert sha((path/'LICENSE.txt').read_bytes())==prev['license']
        assert [r['index'] for r in train]==prev['trainIndices']
    assert len(index['pixelHash'])==64
    summary=dict(path=str(path),categoryCounts=dict(Counter(r['category'] for r in train)),
                 heldCounts=dict(Counter(r['category'] for r in test)),
                 trainGroups=len({r[group] for r in train}),heldGroups=len({r[group] for r in test}),
                 trainIds=[r['index'] for r in train],pixelHashFromSource=index['pixelHash'],
                 rows=sha((path/'rows.json').read_bytes()),index=sha((path/'index.json').read_bytes()))
    return train,test,summary
def retain_credits(path,run):
    notes={}
    for p in path.iterdir():
        if p.is_file() and any(w in p.name.lower() for w in ('credit','attribution','licen','notice','source')) and p.suffix.lower() in ('.txt','.csv','.json','.md','.jsonl'):
            s=p.read_bytes()
            target=run/(('tf-' if path==FLOWERS else 'commons-')+p.name)
            if target.exists() and sha(target.read_bytes())!=sha(s):raise ValueError('Credit record changed since last fit')
            target.write_bytes(s);notes[p.name]=sha(s)
    return notes
def encode(path,rows,test_count,device,meta):
    data=np.load(path/'pixels.npy',allow_pickle=False,mmap_mode='r')
    assert data.shape==(len(rows)+test_count,128,192,3) and data.dtype==np.uint8
    # One integer holds the exact sum of one 2x2 RGB channel. Divide by 510 and subtract 1 during fitting.
    frames=torch.empty((len(rows),64,96,3),device=device,dtype=torch.int16)
    checksum=hashlib.sha256()
    for start in range(0,len(rows),128):
        seq=rows[start:start+128]
        source=data[[r['index'] for r in seq]]
        assert all(sha(px)==r['resized'] for px,r in zip(source,seq))
        checksum.update(source)
        pixels=torch.as_tensor(source,device=device,dtype=torch.int16)
        sums=pixels[:,::2,::2]+pixels[:,1::2,::2]+pixels[:,::2,1::2]+pixels[:,1::2,1::2]
        frames[start:start+len(seq)]=sums
    meta['trainHash']=checksum.hexdigest()
    if path==FLOWERS:assert meta['trainHash']==read(PETALS/'provenance.json')['trainSHA256']
    return frames
def bounded(raw):
    """Normalize preserving relative mass of uncapped images. Reallocate any excess."""
    p=np.zeros_like(raw,dtype='f8')
    cap=min(1.,3./len(p))
    active=np.ones(len(p),dtype=bool)
    while active.any():
        idx=np.flatnonzero(active)
        q=(1-p.sum())*raw[idx]/raw[idx].sum()
        high=q>cap
        if not high.any():p[idx]=q;break
        p[idx[high]]=cap
        active[idx[high]]=False
    assert np.isclose(p.sum(),1.) and 0<p.min() and p.max()<=cap+1.e-12
    return p
def probabilities(rows,labels):
    # Limit the influence of both large groups and singleton images. Use damped class
    # support when there are fewer than 128 observations after capping group mass.
    c=Counter((r['category'],r['group']) for r in rows)
    raw=np.asarray([min(1.,4./c[r['category'],r['group']]) for r in rows],dtype='f8')
    y=np.asarray([labels.index(r['category']) for r in rows])
    total=np.bincount(y,weights=raw,minlength=len(labels))
    assert np.all(total>0)
    weight=np.clip(np.sqrt(total/128.),.20,1.)
    share=weight/weight.sum()
    p=np.zeros(len(rows),dtype='f8')
    detail={}
    for j,k in enumerate(labels):
        ids=np.flatnonzero(y==j)
        groups=np.unique([rows[i]['group'] for i in ids],return_inverse=True)[1]
        before=raw[ids]/total[j]
        after=bounded(raw[ids])
        p[ids]=after*share[j]
        detail[k]=dict(n=len(ids),groups=int(groups.max()+1),cappedCount=round(float(total[j]),6),
             maxImageBefore=float(before.max()),maxImageAfter=float(after.max()),
             maxPermittedWithinClass=min(1.,3./len(ids)),
             maxGroupBefore=float(np.bincount(groups,weights=before).max()),
             maxGroupAfter=float(np.bincount(groups,weights=after).max()),
             relativeWeight=float(weight[j]),commonsMass=float(share[j]),
             maxCommonsMassBefore=float(before.max()/len(labels)),
             maxCommonsMassAfter=float(p[ids].max()))
    assert np.isclose(p.sum(),1.) and np.allclose(np.bincount(y,weights=p),share)
    return p,detail
def schedule(oldN,extra,labels,steps,batch,seed,*,flower_only=False):
    rng=np.random.default_rng(seed)
    frac=min(.35,max(.25,len(FLOWER_LABELS)/len(labels)))
    base=batch if flower_only else round(batch*frac)
    a=rng.integers(0,oldN,(steps,base),dtype=np.int32)
    detail={}
    if not flower_only:
        p,detail=probabilities(extra,labels[len(FLOWER_LABELS):])
        b=rng.choice(len(extra),size=(steps,batch-base),p=p).astype('i')+oldN
        a=np.concatenate([a,b],axis=1)
    return base,a,detail
def prepare(run,*,steps,batch,seed,device='cuda',flower_only=False,smoke_labels=()):
    a,u,flower=verify_records(FLOWERS,FLOWER_LABELS,True)
    b=[];ids=[r['resized'] for r in a];features=tuple(smoke_labels)
    if not flower_only:
        features=tuple(read(SOURCE/'index.json')['classes'])
        assert features and all(isinstance(x,str) and x==x.lower() and x==x.strip() for x in features)
        assert not set(features)&set(FLOWER_LABELS) and len(set(features))==len(features)
        b,v,commons=verify_records(SOURCE,features,False)
        if {r['resized'] for r in a+u}&{r['resized'] for r in b+v}:raise ValueError('Pixel duplicate across datasets')
    labels=FLOWER_LABELS+features
    run.mkdir(exist_ok=True,parents=True)
    flower['credits']=retain_credits(FLOWERS,run)
    frames=encode(FLOWERS,a,len(u),device,flower)
    meta=dict(flowers=flower)
    if not flower_only:
        commons['credits']=retain_credits(SOURCE,run)
        more=encode(SOURCE,b,len(v),device,commons)
        frames=torch.cat([frames,more]);del more
        meta['commons']=commons
    x=frames.permute(0,3,1,2)
    y=torch.tensor([labels.index(r['category']) for r in a+b],device=device)
    base,plan,caps=schedule(len(a),b,labels,steps,batch,seed,flower_only=flower_only)
    exposures=np.bincount(plan.ravel(),minlength=len(a)+len(b))
    for category,detail in caps.items():
        weights=exposures[[len(a)+i for i,r in enumerate(b) if r['category']==category]]
        detail.update(plannedDraws=int(weights.sum()),maxPlannedExposure=int(weights.max()),
                      meanPlannedExposure=float(weights.mean()),seen=int((weights>0).sum()))
    meta.update(classes=list(labels),scheduleHash=sha(plan),baseSlots=base,groupWeights=caps,
               seen=int((exposures>0).sum()),total=len(a)+len(b),
               maxExposures=int(exposures.max()),meanExposures=round(float(exposures.mean()),4))
    return x,y,torch.as_tensor(plan,device=device,dtype=torch.long),base,labels,meta
