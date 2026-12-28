"""Frozen-sample comparisons. CPU only. Scores remain on E beside source credits."""
from gallery import *
from copies import compare_all
import time

def repeated_interval(v,seeds):
    """Fixed-seed cluster bootstrap. Jointly resample all categories sharing each seed."""
    _,k=np.unique(seeds,return_inverse=True)
    totals=np.bincount(k,weights=v)
    n=np.bincount(k)
    rng=np.random.default_rng(707778)
    boot=rng.integers(0,len(n),(2000,len(n)))
    vals=totals[boot].sum(1)/n[boot].sum(1)
    return dict(mean=round(float(np.mean(v)),5),lo=round(float(np.quantile(vals,.025)),5),
                hi=round(float(np.quantile(vals,.975)),5))
def equal_size(q,seeds,g,trx,try_,tey,t_nn):
    """Control for test/reference bank size and class counts. Four disjoint matched banks."""
    want=np.bincount(tey)
    rng=np.random.default_rng(7212)
    groups=[rng.permutation(np.flatnonzero(try_==i)) for i in range(5)]
    assert all(len(ids)>=4*n for ids,n in zip(groups,want))
    values=[];pat=[]
    for r in range(4):
        idx=np.concatenate([group[r*n:(r+1)*n] for group,n in zip(groups,want)])
        assert np.array_equal(want,np.bincount(try_[idx]))
        _,d=exact_rmse(q,trx[idx])
        values.append(d)
        pat.append(sha(idx.astype('<u4')))
    held=t_nn['native'][1];train=np.stack(values).mean(0)
    return dict(bankSize=len(tey),trainingSubsets=pat,
                sign='Positive means lower nearest error to train than to held, after equalizing counts',
                heldMinusTrain={str(h):repeated_interval((held-train)[g==h],seeds[g==h]) for h in np.unique(g)},
                train=summary(train),held=summary(held))
def balanced_interval(y,p,ids):
    _,k=np.unique(ids,return_inverse=True)
    rng=np.random.default_rng(8743)
    weights=np.zeros((max(k)+1,5),dtype=np.int32)
    good=np.zeros_like(weights)
    np.add.at(weights,(k,y),1)
    np.add.at(good,(k,y),y==p)
    draws=rng.integers(0,len(weights),(2000,len(weights)))
    vals=(good[draws].sum(1)/weights[draws].sum(1).clip(min=1)).mean(1)
    return np.round(np.quantile(vals,[.025,.975]),5).tolist()

def paired_probes(x,y,seeds,g,desc,train_labels):
    # Assess the effect of guidance at matched seeds. Do not select a checkpoint by test results.
    p=predict(desc,train_labels,describe(x))
    intervals={};deltas={}
    for k,pred in p.items():
        intervals[k]={};deltas[k]={}
        ref=g==1.
        for h in sorted(np.unique(g)):
            chosen=g==h
            assert np.array_equal(y[ref],y[chosen]) and np.array_equal(seeds[ref],seeds[chosen])
            intervals[k][str(h)]=balanced_interval(y[chosen],pred[chosen],seeds[chosen])
            a=(y[chosen]==pred[chosen]).astype('f')
            b=(y[ref]==pred[ref]).astype('f')
            deltas[k][str(h)]=repeated_interval(a-b,seeds[ref])
    return p,intervals,deltas
def unmatched(x,y,train_labels,tr_desc,held_rows,held_x,held_y):
    out={}
    for key,inputs,labels in [('held',held_x,held_y),('unconditional',x,y)]:
        pred=predict(tr_desc,train_labels,describe(inputs))
        if key=='held':
            clusters=np.array([r['owner'] for r in held_rows])
            out[key]={k:dict(acc(labels,v),ci95=balanced_interval(labels,v,clusters)) for k,v in pred.items()}
        else:
            out[key]={k:dict(counts=np.bincount(v,minlength=5).tolist(),balancedIfReusedForAllLabels=.2)
                      for k,v in pred.items()}
    return out
def save_most_similar(bank,x,y,seeds,g):
    tr,te=bank['train'],bank['test']
    source,labels,refs,nn=tr
    photos=[];captions=[];creditslist=[];details=[]
    for i in range(5):
        ix=np.flatnonzero(y==i)
        for mode in ('thumb','native'):
            indices,errors=nn[mode]
            q=ix[errors[ix].argmin()]
            r=source[indices[q]]
            photos.extend([x[q],refs[indices[q]]])
            captions.extend(['SEED '+str(seeds[q])+' CFG '+str(g[q]),'ID '+str(r['index'])+' RMSE '+str(round(float(errors[q]),2))])
            creditslist.append(('train',r))
            details.extend([dict(kind='generated',seed=int(seeds[q]),cfg=float(g[q]),category=C[i]),
                            dict(mode=mode,index=r['index'],kind='train',rmse=float(errors[q]))])
    name='closest-rgb'
    credits(name,creditslist,details)
    render(board(name,'Petals / most similar outputs per class',CREDIT,
                   ['CLOSEST AT 24','TRAIN 24','CLOSEST AT 96','TRAIN 96'],C,show(np.array(photos)),labels=captions))
def main():
    t0=time.monotonic()
    state=frozen()
    data=read(BASE/'postfit.json')
    assert data['frozen']==state
    print('Frozen',state['step'],state['teacher'],flush=True)
    x,y,seeds,g,steps=load_samples(BASE/'samples.npz')
    with np.load(BASE/'unconditional.npz',allow_pickle=False) as a:u=a['pix']
    assert sha(x)==data['generated']['samples'] and sha(u)==data['generated']['unconditional']
    assert len(x)==960 and set(seeds)==set(range(318100,318164))
    tr,tl,tx=ref('train')
    hr,hl,hx=ref('test')
    assert not set(r['owner'] for r in tr)&set(r['owner'] for r in hr)
    source=np.load(SOURCE/'pixels.npy',mmap_mode='r',allow_pickle=False)
    assert sha(source)==read(SOURCE/'index.json')['pixelHash']
    print('Verified train/held pixels',len(tr),len(hr),flush=True)
    desc=describe(tx)
    pred,ci,delta=paired_probes(x,y,seeds,g,desc,tl)
    calibration=unmatched(u,None,tl,desc,hr,hx,hl)
    print('Proxy controls',calibration['held']['mixed']['balanced'],flush=True)
    bank={'train':(tr,tl,tx,nearest(x,tx)),'test':(hr,hl,hx,nearest(x,hx))}
    h_n=nearest(hx,tx)
    s=summarize(x,y,seeds,g,bank,pred)
    natural=stats(hx,hl,tl,h_n)
    sample_rows=indexed(x,y,seeds,g,bank,pred)
    dump(BASE/'sample-neighbors.json',sample_rows)
    dump(BASE/'held-neighbors.json',[dict(index=r['index'],**{mode:dict(index=tr[ii[i]]['index'],rmse=float(dist[i]))
                                                            for mode,(ii,dist) in h_n.items()}) for i,r in enumerate(hr)])
    reference_sheet('nearest-samples',x,y,seeds,g,bank)
    real_sheet('real-vs-synthetic',x,y,seeds,g,bank)
    save_most_similar(bank,x,y,seeds,g)
    print('RGB and profiles complete',round(time.monotonic()-t0,2),flush=True)
    size=equal_size(x,seeds,g,tx,tl,hl,bank['test'][3])
    search=compare_all(x,y,seeds,g,tx,tr,hx)
    result=dict(teacher=state,count=len(x),seeds=len(np.unique(seeds)),steps=steps,labels=C,proxies=calibration,
                generated=s,proxy95=ci,guidanceMinusOne=delta,heldReal=natural,heldTexture=texture(hx),
                trainTexture=texture(tx),copySearch=search,poolSizeCheck=size,
                timeSeconds=round(time.monotonic()-t0,2))
    dump(BASE/'review.json',result)
    print('Post-fit complete',result['timeSeconds'],flush=True)
    for key,z in s.items():print(key,z['proxy']['mixed']['balanced'],z['proxy']['grayGradient']['balanced'],
        z['nearest']['train']['native']['rmse']['p50'],z['differences']['rgb']['sameSeedOtherClass']['p50'])
    print('Nearest aligned',search['sampleToTrain'])
if __name__=='__main__':main()
