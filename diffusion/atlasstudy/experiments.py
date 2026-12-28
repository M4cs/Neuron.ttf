"""Local numerical VQ and noun-prior study. No external sprites or trained outputs leave out/."""
from pathlib import Path
import os,hashlib,json,time
for key in ('OMP','OPENBLAS','MKL'):os.environ[key+'_NUM_THREADS']='1'
import numpy as np

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'out'
CAST=ROOT.parent/'caststudy/out2x'
CODEC=ROOT.parent/'latent/detail/cast'
PAL=np.array(json.loads((CAST/'palette.json').read_bytes()),dtype='int16')
d=np.abs(PAL[:,None]-PAL[None]).sum(-1)
LOSS=np.full((17,17),160,'int32')
LOSS[:16,:16]=64*(1-np.eye(16,dtype='int32'))+(d+4)//8
LOSS[16,16]=0
HOT=np.eye(17,dtype='float32')
SEEDS=[191,353,752]
def sha(path):
    with path.open('rb') as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
def save(path,d):path.write_bytes((json.dumps(d,indent=2,sort_keys=True,allow_nan=False)+'\n').encode())
def items(path):return [json.loads(x) for x in path.read_bytes().splitlines()]
def evidence():
    p=json.loads((ROOT/'selected.json').read_bytes())
    assert sha(OUT/'screened.u8')==p['pixelDigest'] and sha(OUT/'screened.jsonl')==p['rowDigest']
    rr=items(OUT/'screened.jsonl')
    assert len(rr)==102 and len({r['row_id'] for r in rr})==102
    rgba=np.fromfile(OUT/'screened.u8','uint8').reshape(p['shape'])
    rgba_ids=np.where(rgba[...,3]>0,np.abs(rgba[...,:3,None].astype('int16')-PAL.T).sum(-2).argmin(-1),16).astype('uint8')
    ok=np.array([r['split']=='train' for r in rr])
    n=np.array([r['subject'] for r in rr])
    assert ok.sum()==86 and len(set(n[~ok]))==16
    assert all(r['source_split']=='train' for r in rr if r['split']=='train')
    return (rgba_ids[ok],n[ok]),(rgba_ids[~ok],n[~ok])
def cast():
    source=json.loads((CAST/'manifest.json').read_bytes())['hashes']
    assert source['scenes.u8']=='c32cf6fb100e04546148a2cdec478aec67776bf97c167d1f2b627de583ad771f'
    assert source['rows.jsonl']=='2889b3c06a2d3b4ec42111c761da3c75437a15623e2220972d97970df2a28bff'
    assert source['masks.u8']=='857e19aceaad4f5f2cf59a310f340708842a1d11bd72248defa5d2ebc99abd21'
    for k,v in source.items():assert sha(CAST/k)==v
    rr=items(CAST/'rows.jsonl')
    assert len(rr)==27648 and all(i==r['id'] for i,r in enumerate(rr))
    x,m=[np.memmap(CAST/f,dtype='uint8',mode='r',shape=(len(rr),128,192)) for f in ('scenes.u8','masks.u8')]
    subset={}
    rng=np.random.default_rng(2267)
    for group in ['train','test_design']:
        by={}
        for r in rr:
            if r['split']==group:by.setdefault((r['actor'],r['action']),[]).append(r['id'])
        assert len(by)==30
        ix=np.concatenate([rng.choice(by[k],4,replace=False) for k in sorted(by)])
        subset[group]=ix
    train,test=subset.values()
    assert not {rr[i]['family'] for i in train}&{rr[i]['family'] for i in test}
    save(ROOT/'cast-split.json',dict(source=source,seed=2267,train=train.tolist(),test=test.tolist()))
    def sample(ix):return x[ix],m[ix],np.array([rr[i]['actor'] for i in ix])
    return sample(train),sample(test)
def sprite(x,m):
    # Source representation used only as training evidence for the old actor prior.
    result=[]
    for pixels,mask in zip(x,m):
        i,j=np.where(mask==1)
        span=max(np.ptp(i),np.ptp(j))+1
        a=(np.arange(16)+.5)*span/16-span/2
        y=np.floor((i.min()+i.max()+1)*.5+a).astype(int)
        z=np.floor((j.min()+j.max()+1)*.5+a).astype(int)
        inside=((y>=0)&(y<128))[:,None]&((z>=0)&(z<192))[None,:]
        take=y[:,None].clip(0,127),z[None,:].clip(0,191)
        result.append(np.where(inside&(mask[take]==1),pixels[take],16))
    return np.stack(result).astype('uint8')
def chunks(x):
    n,h,w=x.shape
    return np.ascontiguousarray(x.reshape(n,h//4,4,w//4,4).transpose(0,1,3,2,4)).reshape(-1,16)
def project(z,shape):
    n,h,w=shape
    return z.reshape(n,h//4,w//4,4,4).transpose(0,1,3,2,4).reshape(n,h,w)
def nearest(points,book):
    bank=np.ascontiguousarray(HOT[book].reshape(len(book),-1).T)
    ids=[];dist=[]
    for ix in range(0,len(points),4096):
        x=LOSS[points[ix:ix+4096]].reshape(-1,272).astype('float32')
        d=x@bank
        a=d.argmin(-1)
        ids.append(a)
        dist.append(d[np.arange(len(a)),a].astype('int32'))
    return np.concatenate(ids),np.concatenate(dist)
def fit_dictionary(h,a,share,seed,k=256,steps=10):
    src=np.concatenate([h,a])
    weight=np.r_[np.full(len(h),(1-share)/max(1,len(h))),np.full(len(a),share/max(1,len(a)))]
    exact,inv=np.unique(src.view('V16').ravel(),return_inverse=True)
    p=exact.view('uint8').reshape(-1,16)
    freq=np.bincount(inv.ravel(),weights=weight)
    p,freq=p[freq>0],freq[freq>0]
    common=np.argsort(-freq,kind='stable')[:k//2]
    b=p[common].copy()
    _,dist=nearest(p,b)
    mass=dist*freq
    random=np.random.default_rng(seed).choice(len(p),size=k-len(b),replace=False,p=mass/mass.sum())
    b=np.vstack([b,p[random]])
    hist=[]
    for t in range(steps+1):
        idx,dist=nearest(p,b)
        hist.append(float(dist@freq/16))
        if t==steps:break
        count=np.empty((k,16,17),'float64')
        for j in range(16):count[:,j]=np.bincount(idx*17+p[:,j],weights=freq,minlength=k*17).reshape(k,17)
        v=count@LOSS
        old=np.take_along_axis(v,b[:,:,None],axis=2).squeeze(-1)
        b=np.where(v.min(2)+1e-13<old,v.argmin(2),b).astype('uint8')
        _,first=np.unique(b,axis=0,return_index=True)
        if len(first)<k:
            replace=np.setdiff1d(np.arange(k),first)
            b[replace]=p[np.argsort(-dist*freq,kind='stable')[:len(replace)]]
    assert all(j<=i+1e-9 for i,j in zip(hist,hist[1:]))
    return b,hist
def encode(x,b):
    raw=chunks(x)
    keys,ix=np.unique(raw.view('V16').ravel(),return_inverse=True)
    code,_=nearest(keys.view('uint8').reshape(-1,16),b)
    return code[ix.ravel()].reshape(len(x),-1)
def compare(x,y):
    assert x.shape==y.shape
    common=(x!=16)&(y!=16)
    foreground=x!=16
    edge=np.zeros(3,dtype='float64')
    for j in (1,2):
        a=np.diff(x,axis=j)!=0
        b=np.diff(y,axis=j)!=0
        edge+=np.array([(a&b).sum(),a.sum(),b.sum()])
    return dict(exact=float(np.mean(x==y)),ink=float(((x==y)&foreground).sum()/foreground.sum()),
        alphaIoU=float(common.sum()/((x!=16)|(y!=16)).sum()),edgeF1=float(2*edge[0]/sum(edge[1:])),
        meanCost=float(LOSS[x,y].mean()))
def reconstruct(x,book,mask=None):
    y=project(book[encode(x,book)],x.shape)
    result=compare(x,y)
    if mask is not None:
        for j,k in [(1,'actor'),(2,'gear')]:
            result[k]=float((x[mask==j]==y[mask==j]).mean())
    return result
def learn_prior(x,labels,b):
    # Conditional categorical estimates over a 4×4 grid of patch IDs. Dirichlet backoff uses training tokens only.
    tokens=encode(x,b)
    n=len(b)
    counts=np.zeros((16,n),dtype='float64')
    for row in tokens:counts[np.arange(16),row]+=1
    empirical=(counts+.05/n)/(len(x)+.05)
    prior={}
    for noun in sorted(set(labels)):
        obs=tokens[labels==noun]
        p=empirical*2.
        for row in obs:p[np.arange(16),row]+=1
        prior[noun]=p/(len(obs)+2.)
    return empirical,prior
def predict(model,names,b):
    fallback,prior=model
    q=np.stack([prior.get(k,fallback) for k in names])
    mode=project(b[q.argmax(-1)],(len(names),16,16))
    # Exact categorical posterior predictive per palette cell for held-image scoring.
    px=q@HOT[b].reshape(len(b),-1)
    px=px.reshape(-1,4,4,4,4,17).transpose(0,1,3,2,4,5).reshape(-1,16,16,17)
    px=.98*px+.02/17
    assert np.allclose(px.sum(-1),1)
    return mode,px
def score_prior(model,test,b,seen):
    x,names=test
    mode,p=predict(model,names,b)
    novel=np.array([k not in seen for k in names])
    assert novel.sum()==11 and (~novel).sum()==5
    out={}
    for desc,ix in [('shared',~novel),('new',novel)]:
        y=x[ix]
        obs=p[ix]
        scores=np.stack([np.take_along_axis(obs,row[None,:,:,None],axis=3).squeeze(-1).mean((1,2)) for row in y])
        nats=np.stack([-np.log(np.take_along_axis(obs,row[None,:,:,None],axis=3).squeeze(-1)).mean((1,2)) for row in y])
        truth=np.diag(nats)
        ranks=(nats<truth[:,None]).sum(1)+.5*((nats==truth[:,None]).sum(1)+1)
        result=compare(y,mode[ix])
        result.update(n=len(y),pixelNats=float(truth.mean()),rank=float(ranks.mean()),rankTop1=int((ranks==1).sum()),
            distinctModes=len(np.unique(mode[ix].reshape(len(y),-1),axis=0)),perSubject={str(k):float(v) for k,v in zip(names[ix],truth)})
        out[desc]=result
    return out,mode
def main():
    t=time.perf_counter()
    (h,m,old),(test,mask,_)=cast()
    (a,new),held=evidence()
    clipped=np.where((m==1)|(m==2),h,16).astype('uint8')
    tiny=sprite(h,m)
    ht=chunks(np.concatenate([h,clipped]))
    at=chunks(a)
    print('Training blocks',ht.shape,at.shape,flush=True)
    report={'seeds':SEEDS,'steps':10,'training':[len(h),len(a)],'test':[len(test),len(held[0])],'fits':{}}
    for seed in SEEDS:
        result={}
        books={}
        for method,share in [('cast',0.),('mixed10',.10),('mixed50',.50),('separate',1.)]:
            b,history=fit_dictionary(ht,at,share,seed,128 if method=='separate' else 256)
            books[method]=b
            high=books['cast'] if method=='separate' else b
            high_metrics=reconstruct(test,high,mask)
            low=reconstruct(held[0],b)
            model=learn_prior(tiny,old,b) if method=='cast' else learn_prior(a,new,b)
            sem,mode=score_prior(model,held,b,set(old))
            fit=dict(objective=history,high=high_metrics,held=low,conditional=sem,book=hashlib.sha256(b.tobytes()).hexdigest())
            if method=='cast':
                # Same frozen dictionary, train new noun distributions only.
                extra,_=score_prior(learn_prior(a,new,b),held,b,set(old))
                fit['newLabelsOnly']=extra
            if method=='separate':assert result['cast']['high']==high_metrics
            result[method]=fit
            np.savez_compressed(OUT/f'local-{method}-{seed}.npz',book=b,mode=mode,
                     backoff=model[0],**{'noun_'+str(k):v for k,v in model[1].items()})
            print(seed,method,'high exact/edge, tiny ink/alpha, unseen nats/rank',
               *[round(float(v),4) for v in [high_metrics['exact'],high_metrics['edgeF1'],low['ink'],low['alphaIoU'],
                 sem['new']['pixelNats'],sem['new']['rank']]],round(time.perf_counter()-t,1),flush=True)
        report['fits'][seed]=result
    save(ROOT/'experiments.json',report)
if __name__=='__main__':main()
