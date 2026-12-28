"""Fit Lumen projection tables. Calibration and refit see TRAIN rows only."""
from prism import *
import heapq
MAXLAYERS=65520
def layers(a):return int((np.diff(np.sort(a,axis=1),axis=1)!=0).sum()+K+1)
def solve(count,sums,book,pal):
    # Global ridge-regression shape prior, estimated from training sufficient statistics.
    x=pal[book].astype('f8').reshape(K,12)/255
    x=np.column_stack((x,np.ones(K)))
    xx=x.T@(x*count[:,None])
    ridge=np.eye(13)*.2;ridge[-1,-1]=0
    coef=np.linalg.solve(xx+ridge,x.T@sums.reshape(K,-1))
    prior=np.clip((x@coef).reshape(K,-1,3),0,255)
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
    left=layers(ids)-MAXLAYERS
    if left<=0:return ids
    ids=ids.copy()
    def candidate(i):
        p=np.unique(ids[i])
        if len(p)<2:return
        dis=((field[i,:,None]-pal[p])**2).sum(-1)
        nearest=np.argmin(dis,1)
        best=np.min(dis,1)
        dis[np.arange(field.shape[1]),nearest]=np.inf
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
    assert layers(ids)<=MAXLAYERS
    return ids

def scores(y,stats):
    count,total,square=stats
    pred=np.asarray(y,dtype='f8')
    e=float(square+(count[:,None,None]*pred**2).sum()-2*(total*pred).sum())/float(count.sum()*np.prod(y.shape[1:]))
    assert e>0,np.min(y)
    return dict(mse=e,psnr=10*math.log10(255**2/e))

def fit(tier):
    dst=TRAIN/tier
    assert not dst.exists(),dst
    large=tier=='large'; area=16 if large else 1;b=math.isqrt(area)
    factor=1 if large else 4
    original,book,pal=loadcode()
    path=TRAIN/(tier+'-stat.npz')
    with np.load(path)as data:
        n,total,sq=data['n'],data['total']/float(factor),data['sq']/float(factor**2)
    def stats(f=slice(None),s=slice(None)):
        return tuple(a[f,s].reshape(-1,*a.shape[2:]).sum(0)for a in (n,total,sq))
    tree=cKDTree(pal)
    def raw(field):return tree.query(field.reshape(-1,3),workers=1)[1].reshape(K,area).astype('<u2')
    def projected(field,c):
        t=raw(field)
        return compress(t,field,c,pal),layers(t)
    def bysrc(field):
        return {k:scores(field,stats(1,s))for k,s in [('all',slice(None)),('flowers',0),('commons',1)]}
    baseline=pal[book].reshape(K,2,2,3)
    baseline=baseline.repeat(2,1).repeat(2,2).reshape(K,16,3)if large else pal[raw(baseline.mean((1,2)))]
    print(tier,'control',bysrc(baseline),flush=True)
    c,s,_=stats(0);cal=stats(1)
    mean,prior,_=solve(c,s,book,pal)
    trials=[]
    for weight in [0,8,32,128,512,'linear']:
        field=post(mean,prior,c,weight)
        t=raw(field)
        row=dict(shrink=weight,continuous=scores(field,cal),unrestricted=scores(pal[t],cal),layers=layers(t))
        trials.append(row);print(tier,row,flush=True)
    choice=min(trials,key=lambda r:r['unrestricted']['mse'])['shrink']
    field=post(mean,prior,c,choice)
    t,unc=projected(field,c)
    report=dict(tier=tier,basis='TRAIN only. Select shrinkage by minimum pooled group-disjoint calibration MSE before layer pruning. Refit on all eligible TRAIN pairs.',control='nearest-repeat'if large else 'palette-nearest 2x2 dictionary mean',original=BOOK,palette=PALETTE,folds=(n.sum(2)//N).tolist(),missing=int((c==0).sum()),trials=trials,choice=choice,calibration=dict(control=bysrc(baseline),continuous=bysrc(field),unrestricted=bysrc(pal[raw(field)]),projected=bysrc(pal[t]),uncappedLayers=unc,layers=layers(t)))
    print('group calibration',tier,report['calibration'],flush=True)
    mass,s,sqall=stats()
    mean,prior,coeff=solve(mass,s,book,pal)
    final=post(mean,prior,mass,choice)
    table,unc=projected(final,mass)
    assert table.shape==(K,area)and table.dtype==np.dtype('<u2')
    assert table.max()<ALPHA and layers(table)<=MAXLAYERS
    report.update(sites=int(mass.sum()),missingFinal=int((mass==0).sum()),layers=layers(table),uncappedLayers=unc,usedColors=int(np.unique(table).size),projection=sha(table),stats=digest(path),pairs=digest(TRAIN/(tier+'-pairs.jsonl')))
    spec=dict(original,width=W*b,height=H*b,block=b,codes=K,latentCodes=K,source=dict(decoder=BOOK),projection=sha(table),method='TRAIN conditional RGB estimates per Lumen token. Group calibration, linear shrinkage, palette projection and COLR layer budget.',train_count=int(mass.sum()//N),n_patches=int(mass.sum()),train_sha256=report['pairs'],samples_sha256=report['stats'])
    if 'inputRows'in original:spec['source']['ledger']=original['inputRows']
    spec.pop('restored',None)
    dst.mkdir()
    notices(dst)
    np.save(dst/'coefficients.npy',coeff)
    np.save(dst/'mass.npy',mass)
    t.tofile(dst/'calibration.u16')
    table.tofile(dst/'decoder.u16')
    put(dst/'codec.json',spec)
    report['codec']=digest(dst/'codec.json')
    put(dst/'locked.json',report)
    print('Frozen',tier,choice,layers(table),sha(table),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('tier',choices=['small','large'])
    fit(p.parse_args().tier)
