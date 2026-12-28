"""One conditional split per code. All learned weights and ranking computed on TRAIN only."""
from ctxcollect import *
from fit import solve,post
from functools import lru_cache
LIMIT=65520
WGT=32
MIN=32

def load_stats(width):
    path=CTX/str(width)/'moments.npz'
    result=[]
    with np.load(path) as ar:
        for i in range(2):
            result.append(tuple(ar[k][i] for k in ['count','sums','sq','n','t']))
    return result
def combined(folds):
    return tuple(np.add(a,b)for a,b in zip(*folds))
def colors(q):return (np.diff(np.sort(q,1),axis=1)!=0).sum(1)+1
def layers(q):return int(colors(q).sum())+1

def baseline(stats,book,pal):
    c,s=stats[:2]
    mean,prior,_=solve(c,s.reshape(K,-1,3),book,pal)
    field=post(mean,prior,c,WGT)
    tree=cKDTree(pal)
    raw=tree.query(field.reshape(-1,3),workers=1)[1].reshape(K,-1).astype('<u2')
    return raw,field,tree

def sse(c,s,q):
    v=q.reshape(len(q),-1).astype('f8')
    return float((c[:,None]*(v*v)-2*s*v).sum())
def metric(stats,pal,ids,branches=None):
    c,s,q,n,t=stats
    y=pal[ids].reshape(len(ids),-1)
    e=q+sse(c,s,y[:K]); num=0
    if branches:
        _,u,v,d,a=np.asarray(branches).T
        b=n[d,u,a];z=t[d,u,a]
        e+=sse(b,z,y[v])-sse(b,z,y[u])
        num=int(b.sum())
    mse=float(e)/float(c.sum()*s.shape[1])
    return dict(mse=mse,psnr=10*math.log10(255**2/mse),changes=num,fraction=num/float(c.sum()))

def oracle(stats):
    # Calibration answers only. No fitted or exportable code table.
    c,s,q,n,t=stats
    cols=s.shape[1]
    sumsq=lambda a,b:np.sum(b.astype('f8')**2,axis=-1)/np.maximum(a,1)
    base=sumsq(c,s)
    one=np.zeros(K);every=np.zeros(K)
    for side in [0,1]:
        for start in range(0,K,512):
            sl=slice(start,start+512)
            a=n[side,sl];b=t[side,sl]
            other=c[sl,None]-a
            rest=s[sl,None]-b
            gain=sumsq(a,b)+sumsq(other,rest)-base[sl,None]
            one[sl]=np.maximum(one[sl],gain.max(1))
            all_gain=sumsq(a,b).sum(1)+sumsq(c[sl]-a.sum(1),s[sl]-b.sum(1))-base[sl]
            every[sl]=np.maximum(every[sl],all_gain)
    def score(z):
        v=float((q-z)/(cols*c.sum()))
        return dict(mse=v,psnr=10*math.log10(255**2/v))
    return dict(center=score(base.sum()),one=score(base.sum()+one.sum()),anyBinsOneSide=score(base.sum()+every.sum()))

def candidates(stats,book,pal):
    c,s,q,n,t=stats
    raw,field,tree=baseline(stats,book,pal)
    base=pal[raw].reshape(K,-1).astype('f8')
    def option(n,t,p):
        mean=(t+WGT*p)/(n+WGT)[:,None]
        out=tree.query(mean.reshape(-1,3),workers=1)[1].astype('<u2').reshape(-1,raw.shape[1])
        diff=pal[out].reshape(len(out),-1)-p
        gain=np.sum((2*(t-n[:,None]*p)-(n+WGT)[:,None]*diff)*diff,axis=1)
        return out,gain
    valid=np.nonzero((n>=MIN)&((c[None,:,None]-n)>=MIN))
    d,u,a=valid
    eligible=len(u)
    gains=np.empty(eligible,'f8')
    fallback=np.empty((eligible,raw.shape[1]),'<u2')
    issued=np.empty_like(fallback)
    for i in range(0,eligible,4096):
        sl=slice(i,i+4096)
        x,y,z=d[sl],u[sl],a[sl]
        count=n[x,y,z];sums=t[x,y,z]
        issued[sl],gain=option(count,sums,base[y])
        fallback[sl],back=option(c[y]-count,s[y]-sums,base[y])
        gains[sl]=gain+back
    # Rank the best regularized event on each root, with the cost of updating
    # both its complement and its chosen event. One branch cannot collide.
    cost=colors(fallback)+colors(issued)-colors(raw)[u]
    ix=np.lexsort((a,d,-gains,u))
    ix=ix[np.r_[True,u[ix[1:]]!=u[ix[:-1]]]]
    ix=ix[(gains[ix]>0)&(issued[ix]!=fallback[ix]).any(1)]
    print('Candidates',eligible,len(ix),'addresses',flush=True)
    return raw,field,dict(d=d[ix],root=u[ix],code=a[ix],fall=fallback[ix],issue=issued[ix],gain=gains[ix],cost=cost[ix])

def choose(raw,events):
    budget=LIMIT-layers(raw)
    rank=np.argsort(-events['gain']/np.maximum(1,events['cost']),kind='stable')
    chosen=[]
    for i in rank:
        if events['cost'][i]<=budget and len(chosen)<12000:
            chosen.append(i);budget-=int(events['cost'][i])
    rows=sorted(chosen,key=lambda i:events['root'][i])
    ids=np.concatenate((raw,events['issue'][rows]))
    ids[events['root'][rows]]=events['fall'][rows]
    assert len(ids)==K+len(rows)and layers(ids)==LIMIT-budget
    branches=[[0,int(events['root'][i]),j+K,int(events['d'][i]),int(events['code'][i])]for j,i in enumerate(rows)]
    return ids,branches

def fit(width):
    root=CTX/str(width)
    if (root/'result.json').exists():raise FileExistsError(root)
    orig,book,pal=loadcode()
    folds=load_stats(width);stats,cal=folds
    base,_,events=candidates(stats,book,pal)
    alpha=metric(cal,pal,base)
    obs=oracle(cal)
    print('calibration ceiling',width,obs,flush=True)
    table,branches=choose(base,events)
    score=metric(cal,pal,table,branches)
    if width==384:
        repeat=book.reshape(K,2,2).repeat(2,1).repeat(2,2).reshape(K,16)
        assert np.array_equal(base,np.fromfile(TRAIN/'large/calibration.u16','<u2').reshape(K,16))
    else:repeat=book
    out=dict(width=width,book=BOOK,palette=PALETTE,weight=WGT,threshold=MIN,features=FEATURES,observations=OBS,
             split='Lumen TRAIN only, same TF owner and Commons groups as baseline; no calibration targets used in branch selection',
             samples=(sum(stats[0])//N).item(),calibration=(sum(cal[0])//N).item(),stats=digest(root/'moments.npz'),
             oracle=obs,original=metric(cal,pal,repeat),baseline=alpha,context=score,psnrChange=score['psnr']-alpha['psnr'],
             calibrationFontPlan=dict(baseLayers=layers(base),layers=layers(table),branches=len(branches)))
    print(width,'calibration',out,flush=True)
    put(root/'calibration.json',out)
    allstats=combined(folds)
    base,_,events=candidates(allstats,book,pal)
    table,branches=choose(base,events)
    if width==384:assert np.array_equal(base,np.fromfile(TRAIN/'large/decoder.u16','<u2').reshape(K,16))
    tree=dict(depth=1,features=FEATURES,branches=branches)
    put(root/'tree.json',tree)
    treehash=digest(root/'tree.json')
    source=dict(decoder=BOOK)
    if 'inputRows' in orig:source['ledger']=orig['inputRows']
    spec=dict(orig,width=width,height=width*2//3,block=width//W,codes=len(table),leaves=len(table),latentCodes=K,
              source=source,projection=sha(table),observationStride=8,observations=OBS,context=treehash,
              train_count=int(allstats[0].sum()//N),n_patches=int(allstats[0].sum()),train_sha256=out['stats'],samples_sha256=out['stats'],
              method='One adjacent upper-byte split per selected source code, empirical Bayes patch means, frozen Lumen palette.')
    spec.pop('restored',None)
    put(root/'codec.json',spec)
    base.tofile(root/'base.u16')
    table.tofile(root/'decoder.u16')
    out.update(table=sha(table),tree=treehash,codec=digest(root/'codec.json'),base=sha(base),baseLayers=layers(base),layers=layers(table),branches=len(branches),reached=metric(allstats,pal,table,branches)['fraction'])
    put(root/'result.json',out)
    print(width,'refit',len(branches),'branches',layers(table),'layers',sha(table),flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('width',type=int,choices=[192,384])
    fit(ap.parse_args().width)
