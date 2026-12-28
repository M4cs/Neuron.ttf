"""Learn an empirical-Bayes RGB patch table and freeze before touching the held split."""
from local import *
from scipy.spatial import cKDTree
import heapq

def layers(a):return int((np.diff(np.sort(a,axis=1),axis=1)!=0).sum()+K+1)
def solve(count,sums,book,pal):
    # Global ridge-regression shape prior, estimated from training sufficient statistics.
    x=pal[book].astype('f8').reshape(K,12)/255
    x=np.column_stack((x,np.ones(K)))
    xx=x.T@(x*count[:,None])
    ridge=np.eye(13)*.2;ridge[-1,-1]=0
    coef=np.linalg.solve(xx+ridge,x.T@sums.reshape(K,48))
    prior=np.clip((x@coef).reshape(K,16,3),0,255)
    mean=np.divide(sums,np.maximum(count[:,None,None],1),dtype='f8')
    mean[count==0]=prior[count==0]
    return mean,prior,coef

def post(mean,prior,count,weight):
    if weight=='linear':return prior
    if weight==0:return mean
    trust=count[:,None,None]/(count[:,None,None]+weight)
    return mean*trust+prior*(1-trust)

def compress(ids,field,count,pal):
    # Remove the least costly palette layer globally until the COLR v0 limit fits.
    left=layers(ids)-65535
    if left<=0:return ids
    ids=ids.copy()
    def candidate(i):
        p=np.unique(ids[i])
        if len(p)<2:return
        dis=((field[i,:,None]-pal[p])**2).sum(-1)
        nearest=np.argmin(dis,1)
        best=np.min(dis,1)
        dis[np.arange(16),nearest]=np.inf
        loss=np.bincount(nearest,np.min(dis,1)-best,minlength=len(p))
        j=int(loss.argmin())
        heapq.heappush(pool,(float(loss[j])*max(1,count[i]),i,int(p[j])))
    pool=[]
    for i in range(K):candidate(i)
    for _ in range(left):
        _,i,j=heapq.heappop(pool)
        kept=np.unique(ids[i][ids[i]!=j])
        dis=((field[i,:,None]-pal[kept])**2).sum(-1)
        ids[i]=kept[np.argmin(dis,axis=1)]
        candidate(i)
    assert layers(ids)<=65535
    return ids
def error_sq(q,count,total,square):
    out=q.astype('f8')
    sse=float(square+(count[:,None,None]*out**2).sum()-2*(total*out).sum())
    assert sse>0
    return sse/float(count.sum()*48)
def metrics(q,*args):
    e=error_sq(q,*args)
    return dict(mse=e,psnr=10*math.log10(255**2/e))
def fit():
    if (OUT/'locked.json').exists():raise ValueError('Frozen')
    train,_,original,book,pal=load()
    meta=read(OUT/'training.json')
    with np.load(OUT/'training.npz')as data:count,sums,squares=data['count'],data['sums'],data['squares']
    assert sha(sums)==meta['sums'] and sha(count)==meta['count'] and list(squares)==meta['squares']
    tree=cKDTree(pal)
    def project(x,n):
        nearest=tree.query(x.reshape(-1,3))[1].reshape(K,16).astype('u1')
        return compress(nearest,x,n,pal),layers(nearest)
    calibration=(count[1],sums[1],squares[1])
    base=pal[repeated(book)]
    print('Nearest calibration',metrics(base,*calibration),flush=True)
    mean,prior,coeff=solve(count[0],sums[0],book,pal)
    trials=[]
    for weight in [0,1,2,4,8,16,32,64,128,256,1024,'linear']:
        field=post(mean,prior,count[0],weight)
        id0,unrestricted=project(field,count[0])
        r=dict(weight=weight,layers=layers(id0),unrestricted=unrestricted,
               continuous=metrics(field,*calibration),projected=metrics(pal[id0],*calibration))
        print(r,flush=True)
        trials.append(r)
    best=min(trials,key=lambda t:t['projected']['mse'])
    weight=best['weight']
    mass=count.sum(0);total=sums.sum(0)
    mean,prior,coeff=solve(mass,total,book,pal)
    field=post(mean,prior,mass,weight)
    table,unrestricted=project(field,mass)
    assert table.shape==(12288,16) and table.dtype=='u1'
    assert 0<=table.min()and table.max()<255 and layers(table)<=65535
    (OUT/'decoder.u8').write_bytes(table.tobytes())
    np.save(OUT/'mean.npy',field.astype('f4'))
    np.save(OUT/'coefficients.npy',coeff)
    np.save(OUT/'mass.npy',mass)
    full=(mass,total,squares.sum())
    report=dict(chosen=weight,criterion='minimum projected MSE, photographer-disjoint training calibration only',
        baseCalibration=metrics(base,*calibration),trials=trials,allTrain=dict(indexRepeat=metrics(base,*full),
        continuous=metrics(field,*full),projected=metrics(pal[table],*full)),original=original['projection'],projection=sha(table),
        sites=int(mass.sum()),unrestricted=unrestricted,layers=layers(table),colors=int(len(np.unique(table))),
        decoderRowsChanged=int((table!=repeated(book)).any(1).sum()),meanSHA=filehash(OUT/'mean.npy'),
        training=filehash(OUT/'training.json'),evaluationPlan=dict(
            split='all 527 held photos, photographer-disjoint',idRule='nearest integer RGB 2x2 from fixed 192x128 Lanczos source crop, lexicographically smallest code ID on ties',
            controls=['repeated 2x2','Pillow bicubic enlargement of 192x128 decoded tokens','palette constrained bicubic','continuous unquantized TRAIN prediction, diagnostic only','projected 4x4 prediction'],
            primary='mean per-photo RGB PSNR versus Lanczos centered EXIF 384x256 reference and paired delta with 95% photographer bootstrap intervals',
            secondary='luma SSIM 7x7; absolute RGB error; luma gradient error; total and boundary gradient error; separate source-size strata'))
    spec=dict(original,width=384,height=256,block=4,codes=K,latentCodes=K,edition='Neuron Macro',
         source=dict(decoder=original['projection'],ledger=original.get('inputRows')),projection=sha(table),
         method='Conditional 4x4 RGB estimates per Lens token, training-calibrated linear shrinkage and fixed-palette projection',
         train_count=len(train),n_patches=int(mass.sum()),train_sha256=meta['trainMetadata'],samples_sha256=meta['sums'])
    spec.pop('restored',None)
    if 'inputRows'not in original:spec['source'].pop('ledger')
    put(OUT/'codec.json',spec)
    report['codec']=filehash(OUT/'codec.json')
    put(OUT/'locked.json',report)
    print('Frozen',weight,layers(table),report['allTrain'],flush=True)
if __name__=='__main__':fit()
