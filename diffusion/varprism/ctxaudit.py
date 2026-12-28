"""Pair diagnostics against a matched no-context TRAIN fit and native-free ceilings."""
from ctxfit import *

def summary(rows,width):
    groups,idx=np.unique([r['group']for r in rows],return_inverse=True)
    rng=np.random.default_rng(427061)
    draw=rng.integers(0,len(groups),size=(4096,len(groups)),dtype='i4')
    count=np.bincount(idx)[draw].sum(1)
    def summarize(key):
        a=np.array([r['plain'][key]for r in rows])
        b=np.array([r['split'][key]for r in rows])
        dist=np.bincount(idx,weights=b-a)[draw].sum(1)/count
        return dict(plain=float(a.mean()),split=float(b.mean()),delta=float((b-a).mean()),
            interval=np.quantile(dist,[.025,.975]).tolist(),wins=int((b>a if key=='psnr'else b<a).sum()),ties=int((a==b).sum()))
    return dict(n=len(rows),groups=len(groups),changed=float(np.mean([r['changed']for r in rows])),
                trigger=float(np.mean([r['trigger']for r in rows])),
                **{k:summarize(k)for k in ['psnr','mse','mae','horizontalBoundary','verticalBoundary']})

def score(im,reference,b):
    diff=im.astype('i4')-reference
    mse=float(np.mean(diff**2))
    luma=diff@np.array([.299,.587,.114])
    x=np.abs(np.diff(luma,axis=1)[:,b-1::b])
    y=np.abs(np.diff(luma,axis=0)[b-1::b,:])
    return dict(mse=mse,psnr=10*math.log10(255**2/mse),mae=float(np.abs(diff).mean()),
                horizontalBoundary=float(x.mean()),verticalBoundary=float(y.mean()))

def audit(width):
    sub=CTX/str(width);out=sub/'audit.json'
    if out.exists():raise FileExistsError(out)
    result=read(sub/'result.json')
    large=width==384;b=width//W
    tier='large'if large else'small'
    rows,frames,_=batches()
    fit,cal=load_stats(width)
    _,book,pal=loadcode()
    raw,_,events=candidates(fit,book,pal)
    table,branches=choose(raw,events)
    all_ids=np.vstack((raw,events['issue']))
    all_ids[events['root']]=events['fall']
    all_branches=[[0,int(root),j+K,int(events['d'][j]),int(events['code'][j])]for j,root in enumerate(events['root'])]
    nocap=metric(cal,pal,all_ids,all_branches)
    noctx=pal[raw];ctx=pal[table]
    manifest=[d for d in items(TRAIN/(tier+'-pairs.jsonl'))if d['fold']==1]
    ids=np.load(TRAIN/(tier+'-cal.npy'),mmap_mode='r')
    assert len(ids)==len(manifest)==result['calibration']
    tf=np.load(MASTER/'context/train.npy',mmap_mode='r')
    _,u,v,d,a=np.asarray(branches).T
    route=np.full((2,K,17),-1,'i4')
    route[d,u,a]=v
    feats=book>>8
    results=[]
    for rec,z in zip(manifest,ids):
        r=rows[rec['train']]
        assert r['split']=='train' and rec['tokens']==sha(z)and subgroup(r)==(rec['group'],1)
        outids=z.astype('i4')
        for k,(_,dx,pix)in enumerate(FEATURES):
            adjacent=np.roll(feats[z,pix],-dx,axis=1)
            adjacent[:,0 if dx<0 else -1]=16
            branch=route[k,z,adjacent]
            outids=np.where(branch>=0,branch,outids)
        if large:
            if rec['source']=='pd':
                _,truth=fullcommons(r)
            else:truth=np.ascontiguousarray(tf[rec['train']].reshape(H,W,4,4,3).transpose(0,2,1,3,4)).reshape(256,384,3)
            assert sha(truth)==rec['high']
        else:
            truth=frames[int(rec['source']=='pd')][r['index']]
            assert sha(truth)==rec['view']
        aa=render(noctx,z)
        bb=render(ctx,outids)
        results.append(dict(index=rec['train'],source=rec['source'],group=rec['group'],trigger=float((outids!=z).mean()),
            changed=float((aa!=bb).any(2).mean()),plain=score(aa,truth,b),split=score(bb,truth,b)))
    groups={k:summary([r for r in results if k=='all'or r['source']==k],width)for k in ['all','tf','pd']}
    for j,k in [('plain','baseline'),('split','context')]:
        assert abs(groups['all']['mse'][j]-result[k]['mse'])<1e-7
    assert abs(groups['all']['trigger']-result['context']['fraction'])<1e-8
    save(sub/'audit.jsonl',results)
    report=dict(width=width,records=digest(sub/'audit.jsonl'),groups=groups,
        bootstrap='4096 paired resamples of TF owner or Commons group, per-image mean. Seed 427061.',
        nocap=dict(branches=len(all_branches),layers=layers(all_ids),**nocap))
    put(out,report)
    print(width,groups['all'],report['nocap'],flush=True)
if __name__=='__main__':
    for w in (192,384):audit(w)
