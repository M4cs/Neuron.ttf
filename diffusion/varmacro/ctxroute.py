"""Fit a single 12,288-row 4x4 projected decoder and an integer routing table, TRAIN only."""
from ctxedges import *
from projection import compress,layers

def address(model,x,classes):
    c=x[:,0]
    idx=c.astype('i4')
    for d in range(4):
        addr=model['c%d'%d][c]+model['n%d'%d][x[:,d+1]]
        cat=model['lut%d_%d'%(d,classes)][addr]
        idx=idx*classes+cat
    return idx
def regress(m,route,classes):
    center=route//(classes**4)
    p=m['center'][center].copy()
    for d in range(4):
        cat=(route//(classes**(3-d)))%classes
        p+=m['vec%d_%d'%(d,classes)][cat]
    return p.clip(0,255)
def accumulate(classes):
    t=time.monotonic()
    z,code,pal,mask,y=train()
    model=dict(np.load(CTX/'edge.npz'))
    ids=np.concatenate([address(model,a,classes)for a,_ in batch(z,mask,y)])
    sizes=K*classes**4
    mass=np.bincount(ids,minlength=sizes)
    keys=np.flatnonzero(mass)
    inv=np.full(sizes,-1,'i4')
    inv[keys]=np.arange(len(keys),dtype='i4')
    sums=np.zeros((len(keys),48),'u4')
    print('training support',len(keys),sizes,round(time.monotonic()-t,2),flush=True)
    start=0
    for j,(a,b)in enumerate(batch(z,mask,y)):
        idx=inv[ids[start:start+len(a)]]
        np.add.at(sums,idx,b.astype('u4'))
        start+=len(a)
    assert start==len(ids)
    with np.load(OUT/'training.npz')as fit:
        assert np.array_equal(sums.sum(0),fit['sums'][0].sum(0).reshape(-1))
    prior=regress(model,keys,classes)
    np.savez(CTX/('route%d-train.npz'%classes),keys=keys.astype('i4'),mass=mass[keys],target=sums,prior=prior)
    print('moments done',time.monotonic()-t,flush=True)
def pool(x):
    return x.reshape(-1,2,2,2,2,3).sum(axis=(2,4),dtype='f4').reshape(-1,12)*.5
def nearest(q,d):
    # Search 24 low-frequency proposals and choose the nearest original patch.
    tree=cKDTree(pool(d))
    labels=[];covered=0
    for k in range(0,len(q),4096):
        x=q[k:k+4096]
        dist,idx=tree.query(pool(x),k=24,workers=1)
        s=np.square(x[:,None]-d[idx]).sum(2)
        pick=s.argmin(1)
        labels.append(idx[np.arange(len(x)),pick])
        covered+=int((s.min(1)<=dist[:,-1]**2).sum())
    return np.concatenate(labels),covered/len(q)
def score(classes,steps=5):
    t=time.monotonic()
    z,code,pal,mask,y=train()
    table=np.load(CTX/'centers.npy')
    model=dict(np.load(CTX/'edge.npz'))
    ctr=model['center']
    v=np.load(CTX/('route%d-train.npz'%classes))
    keys,mass,total,prior=v['keys'],v['mass'],v['target'],v['prior']
    # Centered shrinkage dampens address means learned from only a few examples.
    target=((total+prior*32)/(mass[:,None]+32)).astype('f4')
    tree=cKDTree(pal)
    info=[]
    # Calibration features and targets enter scoring only. They do not alter the routes or dictionary.
    points=[(address(model,a,classes),b)for a,b in batch(z,mask,y,False)]
    targets=np.concatenate([b for a,b in points])
    order=np.concatenate([a for a,b in points])
    size=K*classes**4
    seen=np.zeros(size,'?');seen[keys]=1
    for j in range(steps+1):
        dec=pal[table].astype('f4').reshape(K,48)
        pick,exact=nearest(target,dec)
        fallback,_=nearest(ctr,dec)
        lut=np.repeat(fallback.astype('<u2'),classes**4)
        lut[keys]=pick
        sse=0;probe=0
        for k in range(0,len(order),65536):
            x=dec[lut[order[k:k+65536]]]
            sse+=int(np.square(x-targets[k:k+65536]).sum(dtype='f8'))
        r=dict(iteration=j,layers=layers(table),mse=sse/targets.size,trainingBestMatchCertified=exact,
               activeOutputs=int(len(np.unique(pick))),override=int((lut[keys]!=fallback[keys//classes**4]).sum()),
               elapsed=time.monotonic()-t)
        print(r,flush=True);info.append(r)
        if j==steps:break
        mm=np.bincount(pick,weights=mass,minlength=K)
        sums=np.stack([np.bincount(pick,weights=mass*c,minlength=K)for c in target.T],1)
        field=((sums+dec*2)/(mm[:,None]+2)).reshape(K,16,3)
        mm1=mm.clip(min=1)
        out=tree.query(field.reshape(-1,3),workers=1)[1].reshape(K,16).astype('u1')
        table=compress(out,field,mm1,pal)
    assert layers(table)<=65535
    layout='route%d'%classes
    np.savez(CTX/(layout+'.npz'),table=table,route=lut.reshape(K,classes**4),fallback=fallback.astype('<u2'),
             **{k:v for k,v in model.items()if k.startswith(('c0','c1','c2','c3','n0','n1','n2','n3'))or k.startswith('lut')and k.endswith('_'+str(classes))})
    put(CTX/(layout+'.json'),dict(calibrationSites=len(order),trainSites=int(mass.sum()),observedAddresses=len(keys),
         fallbackRate=float((~seen[order]).mean()),lookupBytes=lut.nbytes,levels=classes,context=classes**4,
         stages=info,model=filehash(CTX/(layout+'.npz'))))
if __name__=='__main__':
    classes=int(sys.argv[1])if len(sys.argv)>1 else 4
    if '--score-only'not in sys.argv:accumulate(classes)
    score(classes)
