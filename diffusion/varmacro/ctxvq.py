"""Cost of a shared palette-limited output dictionary with four 2x2 glyphs per token."""
from ctxquads import *
def fit_dictionary(predictor,palette,defaults,k,steps=5):
    start=time.monotonic()
    rng=np.random.default_rng(4451)
    n=len(predictor)
    palette_tree=cKDTree(palette)
    # Initialize with high-probability centroid support, plus random training residuals.
    k0=min(k,len(defaults))
    centers=np.concatenate([defaults[:k0].astype('f4'),predictor[rng.choice(n,k-k0,replace=False)]],axis=0)
    for it in range(steps):
        dist,id=cKDTree(centers).query(predictor,workers=1)
        mass=np.bincount(id,minlength=k)
        new=np.stack([np.bincount(id,weights=channel,minlength=k)for channel in predictor.T],1)/mass[:,None].clip(min=1.)
        empty=mass==0
        new[empty]=predictor[rng.choice(n,int(empty.sum()),replace=False,p=(dist**2)/(dist**2).sum())]
        centers=new.astype('f4')
        if it==steps-1:print(k,'train VQ',np.mean(dist**2)/12,time.monotonic()-start,flush=True)
    table=palette_tree.query(centers.reshape(-1,3))[1].reshape(k,4).astype('u1')
    return table,centers
def fit():
    z,code,pal,mask,y=train()
    default=pal[code].astype('f4').reshape(K,12)
    sample=np.concatenate([a[(j*5)%64::64,:5]for j,(a,_)in enumerate(batch(z,mask,y))])
    print('Training addresses',len(sample),flush=True)
    model=dict(np.load(CTX/'quadrants.npz'))
    trainPred=predict(sample,model,0).reshape(-1,12)
    # The upper scenario keeps both full adjacent inputs. All routes use the same dictionary.
    table,centers=fit_dictionary(trainPred,pal,default,K,5)
    np.savez(CTX/'qdict.npz',table=table,continuous=centers)
    print('fit done',flush=True)
def score():
    z,code,pal,mask,y=train()
    weights=np.load(CTX/'qdict.npz')
    table=weights['table']
    layers=int(1+K+(np.diff(np.sort(table,1),axis=1)!=0).sum())
    assert layers<=65535
    decoded=pal[table].reshape(-1,12)
    tree=cKDTree(decoded)
    res={}
    for cls in [0,16,4,64]:
        t=time.monotonic()
        model=dict(np.load(CTX/('qf.npz' if cls else 'quadrants.npz')))
        sse=0;px=0;n=0
        for j,(a,b)in enumerate(batch(z,mask,y,False)):
            target=b[j%8::8][:,QUAD].reshape(-1,12)
            p=predict(a[j%8::8],model,cls).reshape(-1,12)
            dist,ids=tree.query(p,workers=1)
            sse+=int(np.square(decoded[ids].astype('i4')-target).sum(dtype='i8'))
            px+=float((dist**2).sum())
            n+=target.size
        res[cls]=dict(positions=n//48,paletteProbe=sse/n,projectionCost=px/n,elapsed=time.monotonic()-t)
        print(cls,res[cls],flush=True)
        put(CTX/'qdict.json',dict(layers=layers,labels=K,unique=int(len(np.unique(table,axis=0))),score=res))
if __name__=='__main__':
    fit();score()
