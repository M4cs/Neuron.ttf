"""Numerical child priors available before disclosure. Learn on exactly the frozen top-32 support."""
from tables import *
from fit import kmeans,tree,prior,axes,smooth
def group_labels(raw,d,c):
    return np.bincount(raw.astype('int32')*(R*c)+d,minlength=25*R*c).reshape(25,R,c).astype('float64')
def tag(r,z,y,d,role):
    level=1
    c=32;k=12288
    active=y>=0
    expert=r[active].astype('int32')*c+y[active]
    if role=='priorBit':
        labels,groups,radix=neutral(1)
        atlas=np.pad(labels[:,d['support'][:,0]],[(0,0),(0,1)])
        return atlas,labels,groups,radix,[]
    labels,_,radix=codes(1,'edge')
    atlas=np.zeros((4,R+1),'uint8')
    pairs=[]
    diagnostics=[]
    if role=='look':
        palette=np.array(read(SOURCE/'codec.json')['palette'])/255.
        features=np.column_stack([palette,palette@[.24,.62,.14]])
        weights=d['counts']/d['counts'].sum(1,keepdims=True)
        color=(features[book(1)[d['support']]]*weights[:,:,None,None,None]).sum(1)
        counts=np.bincount(r.ravel(),minlength=R).astype('float64')
        for j,side in enumerate(neighborhood(r,R)):
            face=(color[:,:,-1],color[:,:,0],color[:,-1,:],color[:,0,:])[j].reshape(R,-1)
            cls=kmeans(face,counts,24)
            ids=side[active]
            seen=ids<R
            hist=group_labels(cls[ids[seen]],expert[seen],c)[:24]
            parts,diag=tree(hist,[4])
            atlas[j,:R]=1+parts[4][cls]
            diagnostics.append(diag)
    else:
        assert role in ('lookPrior','hybrid')
        atlas[:,:R]=labels[:,d['support'][:,0]]
    left=neighborhood(r,R)
    right=neighborhood(z,k)
    for j in [0,2]:
        a,b=[atlas[n,left[n][active]] for n in (j,j+1)]
        if role=='hybrid':
            aa,bb=[labels[n,right[n][active]] for n in (j,j+1)]
            t=np.arange(8,dtype='float64')/8
            hist=np.zeros((25,R,c),'float64')
            for x,y,w in [(a,b,(1-t)**2),(aa,b,t*(1-t)),(a,bb,(1-t)*t),(aa,bb,t**2)]:
                hist+=w.mean()*group_labels(x+5*y,expert,c)
        else:hist=group_labels(a+5*b,expert,c)
        groups,diag=tree(hist,[9])
        pairs.append(groups[9])
        diagnostics.append(diag)
    return atlas,labels,np.stack(pairs),5,diagnostics
def hist(ids,r,z,rank,atlas,labels,groups,radix,hybrid):
    active=np.zeros(len(r),bool);active[ids]=True
    ok=(rank>=0)&active[:,None,None]
    key=r[ok].astype('int32')*32+rank[ok]
    before=[atlas[j,t[ok]] for j,t in enumerate(neighborhood(r,R))]
    after=[labels[j,t[ok]] for j,t in enumerate(neighborhood(z,12288))] if hybrid else None
    t=np.arange(8,dtype='float64')/8
    total=np.zeros(R*81*32,'float64')
    for n in range(16 if hybrid else 1):
        shown=[after[j] if n&(1<<j) else before[j] for j in range(4)]
        context=pair(groups,radix,shown)
        weight=(t**n.bit_count()*(1-t)**(4-n.bit_count())).mean() if hybrid else 1.
        inds=key*81+context
        total+=weight*np.bincount(inds,minlength=len(total))
    assert total.sum()==ok.sum()
    return total.reshape(R,32,9,9).transpose(0,2,3,1).copy()
def train(role):
    start=time.perf_counter()
    d=training(1)
    parent=np.fromfile(BANK/'train-coarse.u16','<u2').reshape(-1,16,24)
    r,z=d['assignments'],d['z']
    assert np.array_equal(expand(parent),r)
    del parent
    y=ranks(r,z,d['support'],d['counts'],12288)
    atlas,labels,groups,radix,diag=tag(r,z,y,d,role)
    codes=ROOT/f'fine-{role}.npz'
    np.savez_compressed(codes,atlas=atlas,labels=labels,groups=groups,radix=radix)
    check,train=np.split(np.random.default_rng(591734).permutation(len(z)),[1584])
    print(role,'tags',round(time.perf_counter()-start,2),flush=True)
    def histogram(ids):return hist(ids,r,z,y,atlas,labels,groups,radix,role=='hybrid')
    h=histogram(train)
    v=histogram(check)
    p=prior(h,d['counts'])
    def loss(prob):return float(-(v*np.log(np.maximum(prob,1.e-50))).sum()/v.sum())
    candidates=[.25,1,2,4,8,16,32,64,128,256]
    tableA=[(loss(axes(h,p,alpha)),alpha) for alpha in candidates]
    best_a,alpha=min(tableA)
    prior_ax=axes(h,p,alpha)
    tableB=[(loss(smooth(h,prior_ax,beta)),beta) for beta in candidates]
    best_b,beta=min(tableB)
    print(role,'tuning',best_a,best_b,alpha,beta,round(time.perf_counter()-start,1),flush=True)
    h+=v
    assert np.array_equal(h.sum((1,2)),d['counts'])
    weight=smooth(h,axes(h,prior(h,d['counts']),alpha),beta).reshape(R,81,-1)
    del h,v,prior_ax
    dest=OUT/f'fine-{role}-weights.npz'
    np.savez_compressed(dest,probability=weight)
    report=dict(groups=sha(codes),gains=diag,sha256=sha(dest),alpha=alpha,beta=beta,base=lossbase(p,d),factorized=tableA,joint=tableB)
    tr={}
    with np.errstate(divide='ignore'):score=np.log(weight)
    for suffix,temp in [('',.42),('Mode',0.),('Cold',.25),('Warm',.8)]:
        table=quantize(score,d['support'],temp)
        path=tablepath(1,role+suffix)
        np.savez_compressed(path,q=table)
        tr[role+suffix]=sha(path)
    report.update(tables=tr)
    save(ROOT/(role+'-prelook.json'),report)
def lossbase(p,d):
    # Overall marginal evaluated against the full refit counts, descriptive only.
    return float(-(d['counts']*np.log(np.maximum(p[:,0,0],1.e-50))).sum()/d['counts'].sum())
ROLES=['priorBit','lookPrior','look','hybrid']
if __name__=='__main__':
    preflight();style_preflight()
    assert read(folder(1)/'sampler.json')['temperature']==.42
    for role in (sys.argv[1:] or ROLES):train(role)
