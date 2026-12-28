"""Accumulate conditional statistics from source TRAIN photographs. No evaluation pixels."""
from local import *
def fit():
    if (OUT/'locked.json').exists():raise ValueError('Frozen')
    train,_,spec,book,pal=load()
    tokens=np.load(CAM/'tokens.npy',mmap_mode='r',allow_pickle=False)
    assert tokens.shape==(3125,H,W) and tokens.dtype=='<u2'
    assert sha(tokens)==read(CAM/'corpus.json')['tokens']
    # Pseudo-validation leaves out whole training photographers during hyperparameter choice.
    fold=np.asarray([int(sha(('macro-fit-v1/'+r['owner']).encode())[:8],16)%7==0 for r in train])
    assert not {r['owner'] for r,v in zip(train,fold)if v}&{r['owner']for r,v in zip(train,fold)if not v}
    count=np.zeros((2,K),'i8')
    sums=np.zeros((2,K,16,3),'i8')
    squares=np.zeros(2,'i8')
    begin=time.monotonic()
    manifest=[]
    for j,(i,r,low,hi,size) in enumerate(images(train,'train')):
        z=tokens[i].reshape(-1)
        a=blocks(hi,4)
        p=int(fold[i])
        count[p]+=np.bincount(z,minlength=K)
        np.add.at(sums[p],z,a)
        squares[p]+=np.einsum('ij,ij->',a.reshape(-1,3),a.reshape(-1,3),dtype='i8')
        manifest.append(dict(index=r['index'],subset='calibrate' if p else 'fit',photo=r['sha256'],high=sha(hi),low=sha(low),token=sha(z),size=size,credit=r['credit'],category=r['category']))
        if j%400==399:print(j+1,'TRAIN',round(time.monotonic()-begin,2),'s',flush=True)
    hits=count.sum(0);assert np.all(hits>0) and int(hits.sum())==3125*H*W
    np.savez(OUT/'training.npz',count=count,sums=sums,squares=squares)
    put(OUT/'train-rows.json',manifest)
    (OUT/'TF-FLOWERS-CREDITS.txt').write_bytes((SRC/'LICENSE.txt').read_bytes())
    (OUT/'LICENSE.txt').write_bytes((SRC/'LICENSE.txt').read_bytes())
    report=dict(archive=ARCHIVE,originalTTF=TTF,tokenSHA=sha(tokens),records=len(train),fit=int((~fold).sum()),calibration=int(fold.sum()),
        distinct=int((hits>0).sum()),sites=int(hits.sum()),min=int(hits.min()),median=float(np.median(hits)),max=int(hits.max()),
        trainOwners=len({r['owner']for r in train}),fitOwners=len({r['owner']for r,p in zip(train,fold)if not p}),
        calibrationOwners=len({r['owner']for r,p in zip(train,fold)if p}),pillow=PIL.__version__,numpy=np.__version__,
        sourceSizedOrLarger=sum(min(r['size'][0]/384,r['size'][1]/256)>=1 for r in manifest),
        trainMetadata=filehash(OUT/'train-rows.json'),sums=sha(sums),squares=squares.tolist(),count=sha(count),elapsed=time.monotonic()-begin)
    put(OUT/'training.json',report);print(report,flush=True)
if __name__=='__main__':fit()
