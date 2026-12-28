"""CPU-only image encoding control. No generation, prompt, or target-dependent font."""
import os, sys, hashlib, json, time, shutil
from pathlib import Path
for key in ('MKL_NUM_THREADS','OMP_NUM_THREADS','OPENBLAS_NUM_THREADS'):
    os.environ[key]='1'
os.environ['CUDA_VISIBLE_DEVICES']=''
import numpy as np
from scipy.spatial import cKDTree
HERE=Path(__file__).resolve().parent
BASE=HERE.parent
CACHE=BASE/'varphoto'/'cache'
RIDER=BASE/'photostudy'
OUT=HERE/'out'
BASIS=BASE/'latent'/'detail'/'varfine'
SEED=2051891
COUNT=12288
N_PATCHES=128
sha=lambda a:hashlib.sha256(a).hexdigest()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,obj):
    p.write_bytes((json.dumps(obj,indent=2,ensure_ascii=False)+'\n').encode())
def source():
    rows=read(CACHE/'rows.json')
    images=np.load(CACHE/'pixels.npy',mmap_mode='r')
    stamp=read(CACHE/'index.json')
    assert images.shape==(len(rows),128,192,3) and images.dtype==np.uint8
    assert sha(images)==stamp['pixelHash']
    train=[r['index'] for r in rows if r['split']=='train']
    test=[r['index'] for r in rows if r['split']=='test']
    assert len(train)==stamp['fitted']==3125 and len(test)==stamp['reserved']==527
    assert len(train)+len(test)==len(rows)
    assert all(i==r['index'] and sha(images[i])==r['resized'] for i,r in enumerate(rows))
    for key in ('owner','resized','id'):
        assert not {rows[i][key] for i in train}.intersection(rows[i][key] for i in test)
    return images,rows,train,test
def encode(x,code,chunk=512):
    """Exhaustively search RGB SSE in chunks. 48 × 255² and twice that fit float32 exactly."""
    code=np.ascontiguousarray(code,dtype=np.float32)
    norm=(code*code).sum(1)
    tile=np.empty(len(x),np.int32)
    for start in range(0,len(x),chunk):
        y=np.ascontiguousarray(x[start:start+chunk],dtype=np.float32)
        dst=y@code.T
        dst*=-2
        dst+=norm
        tile[start:start+len(y)]=dst.argmin(axis=1)
    return tile
def samples(images,indices,b):
    # Equal number of random aligned tiles from every training frame, without replacement.
    nc=192//b
    rng=np.random.default_rng(SEED+b)
    x=np.empty((len(indices),N_PATCHES,b,b,3),np.uint8)
    coords=np.arange(b)
    for i,j in enumerate(indices):
        cell=rng.choice(nc*(128//b),size=N_PATCHES,replace=False)
        cy,cx=cell//nc*b,cell%nc*b
        x[i]=images[j,cy[:,None,None]+coords[:,None],cx[:,None,None]+coords]
    return x.reshape(-1,b*b*3)
def centers(data,k,weight,rng,steps,lowdim):
    # Squared residual D² initialization and weighted Lloyd updates.
    n,d=data.shape
    c=np.empty((k,d),np.float32)
    score=weight.astype(np.float64)
    dist=np.full(n,np.inf)
    norm=(data*data).sum(1)
    for i in range(k):
        total=score.cumsum()
        j=min(np.searchsorted(total,rng.random()*total[-1],side='right'),n-1) if total[-1] else rng.integers(0,n)
        c[i]=data[j]
        dist=np.minimum(dist,np.maximum(0,norm+norm[j]-2*(data@c[i])))
        score=dist*weight
    for _ in range(steps):
        if lowdim: z=cKDTree(c).query(data)[1]
        else: z=encode(data,c,1024)
        sums=np.bincount(z,weights=weight,minlength=k)
        nz=sums>0
        nxt=c.copy()
        for j in range(d):
            color=np.bincount(z,weights=data[:,j]*weight,minlength=k)
            nxt[nz,j]=color[nz]/sums[nz]
        if np.max(np.abs(nxt-c))<.005: break
        c=nxt
    return c
def palette(samples,n=255):
    raw=samples.reshape(-1,3)
    rgb=raw.astype(np.int32)>>3
    bins=(rgb[:,0]<<10)+(rgb[:,1]<<5)+rgb[:,2]
    h=np.bincount(bins,minlength=32768)
    moments=np.stack([np.bincount(bins,weights=x,minlength=32768) for x in raw.T],axis=1)
    weights=h[h>0]
    grid=np.ascontiguousarray(moments[h>0]/weights[:,None],np.float32)
    c=centers(grid,n,weights,np.random.default_rng(SEED),30,True)
    p=np.rint(c).astype(np.uint8)
    assert len(np.unique(p,axis=0))==n
    return p
def assign_budget(weight,limits,total):
    desired=weight/weight.sum()*total
    take=np.minimum(limits,np.maximum(1,np.floor(desired).astype(np.int32)))
    while take.sum()<total:
        take[np.argmax(np.where(take<limits,desired-take,-1e12))]+=1
    while take.sum()>total:
        take[np.argmin(np.where(take>1,desired-take,1e12))]-=1
    return take
def book(x,pal,b,k):
    rng=np.random.default_rng(SEED+100*b+k)
    tree=cKDTree(pal)
    tiles=x.reshape(-1,b*b,3)
    # Groups by mean RGB are a training acceleration only. The encoder searches every code.
    buckets=tree.query(tiles.mean(axis=1))[1]
    by_color=np.argsort(buckets,kind='stable')
    counts=np.bincount(buckets,minlength=len(pal))
    groups=np.split(by_color,counts.cumsum()[:-1])
    spread=np.array([np.sqrt(1+np.var(x[g],axis=0).mean()) if len(g) else 0 for g in groups])
    budget=assign_budget((counts*spread)**.70,counts,k-len(pal))
    codes=[np.repeat(np.arange(len(pal),dtype=np.uint8)[:,None],b*b,axis=1)]
    for g,num in zip(groups,budget):
        if not num: continue
        data=x[g].astype(np.float32)
        c=centers(data,num,np.ones(len(g)),rng,9,False)
        codes.append(tree.query(c.reshape(-1,3))[1].astype(np.uint8).reshape(len(c),-1))
    candidates=np.concatenate(codes)
    distinct=np.unique(candidates,axis=0)
    # If quantization collapses centers, restore capacity with high-gain observed training patches.
    merged=k-len(distinct)
    if merged:
        raw=tree.query(x.reshape(-1,3))[1].astype(np.uint8).reshape(len(x),-1)
        observed,freq=np.unique(raw,axis=0,return_counts=True)
        key=lambda a: np.ascontiguousarray(a).view(np.dtype((np.void,b*b))).ravel()
        unseen=~np.isin(key(observed),key(distinct))
        # Estimate error to nearest code by tree search (approximate for ranking replacements only).
        idx=np.flatnonzero(unseen)
        cost=cKDTree(pal[distinct].reshape(len(distinct),-1)).query(pal[observed[idx]].reshape(len(idx),-1),eps=1.)[0]
        order=np.argsort(-cost**2*freq[idx],kind='stable')[:merged]
        distinct=np.concatenate((distinct,observed[idx[order]]))
    assert distinct.shape==(k,b*b) and len(np.unique(distinct,axis=0))==k
    return distinct,int(merged)
def write(name,spec,book):
    d=OUT/name
    d.mkdir(exist_ok=True)
    digest=sha(book)
    assert digest==spec.get('projection',digest)
    assert book.size==spec['codes']*spec['block']**2 and book.dtype==np.uint8
    (d/'decoder.u8').write_bytes(book.tobytes())
    save(d/'codec.json',dict(spec,projection=digest))
    print(name,digest[:20],spec.get('restored'),flush=True)
def main():
    t=time.perf_counter()
    images,rows,train,test=source()
    OUT.mkdir(exist_ok=True)
    shutil.copyfile(CACHE/'LICENSE.txt',OUT/'TF-FLOWERS-CREDITS.txt')
    original=read(BASIS/'codec.json')
    assert original['block']==2 and original['codes']==4096 and len(original['palette'])==16
    write('Fine',original,np.fromfile(BASIS/'decoder.u8',np.uint8))
    sx=samples(images,train,2)
    pal=palette(sx)
    print('Trained shared palette in %.1f s'%(time.perf_counter()-t),flush=True)
    source_sha=sha('\n'.join(rows[j]['resized'] for j in train).encode())
    for b,n,name in [(2,COUNT,'Photo2'),(4,COUNT,'Photo4'),(2,4096,'Photo2Small')]:
        x=sx if b==2 else samples(images,train,b)
        slab,restored=book(x,pal,b,n)
        spec=dict(width=192,height=128,block=b,codes=n,palette=pal.tolist(),seed=SEED,train_sha256=source_sha,
            train_count=len(train),n_patches=len(x),samples_sha256=sha(x),restored=restored,
            method='D2 + local Lloyd on TF Flowers train, integer RGB palette projection, empirical replacement',
            credits=[[0,'Neuron.ttf by Max Bridgland. Offline image reconstruction control.'],
             [13,'Learned on TF Flowers training images. CC BY 2.0, per-image credits in TF-FLOWERS-CREDITS.txt. Training crops resized, colors and tiles quantized. No endorsement.'],
             [14,'https://creativecommons.org/licenses/by/2.0/']])
        write(name,spec,slab)
        print('elapsed %.2f s'%(time.perf_counter()-t),flush=True)
if __name__=='__main__':
    main()

