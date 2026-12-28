"""Two edge-aware histogram denoisers on the pinned Sky training support. No target-side information at inference."""
from core import *
import time
sys.path.insert(0,str(ROOT.parent/'latentcontext'))
from dictionary import kmeans,tree

def info(labels,key,n,c):
    return np.bincount(labels.astype('int32')*R*c+key,minlength=n*R*c).reshape(n,R,c).astype('float64')
def learn_edges(i,z,r,y):
    c=[48,32,48][i]
    good=y>=0
    key=r[good].astype('int32')*c+y[good]
    palette=np.array(read(SOURCE/'codec.json')['palette'])/255.
    features=np.column_stack([palette,palette@[.24,.62,.14]])
    color=features[book(i)]
    k=len(color)
    weight=np.bincount(z.ravel(),minlength=k).astype('float64')
    tags=np.zeros((4,k+1),dtype='uint8')
    groups=[];metrics=[]
    for j,e in enumerate(neighborhood(z,k)):
        side=(color[:,:,-1],color[:,:,0],color[:,-1,:],color[:,0,:])[j]
        base=kmeans(side.reshape(k,-1),weight,24)
        ids=e[good]
        seen=ids<k
        h=info(base[ids[seen]],key[seen],24,c)
        tab,diag=tree(h,[4])
        tags[j,:k]=1+tab[4][base]
        groups.append(tags[j,ids])
        metrics.append(diag)
    pairs=[]
    for j in (0,2):
        h=info(groups[j]+5*groups[j+1],key,25,c)
        acc=np.zeros_like(h)
        t=np.arange(T,dtype='float64')/T
        for raw,v in enumerate(h):
            acc[0]+=np.mean((1-t)**2)*v
            acc[raw%5]+=np.mean((1-t)*t)*v
            acc[raw//5*5]+=np.mean(t*(1-t))*v
            acc[raw]+=np.mean(t*t)*v
        assert acc.sum()==h.sum()
        tab,diag=tree(acc,[9],keep_zero=True)
        pairs.append(tab[9])
        metrics.append(diag)
    path=ROOT/f'{LEVELS[i]}-edge.npz'
    np.savez_compressed(path,tags=tags,pairs=np.stack(pairs))
    return dict(sha256=sha(path),gains=metrics)

def histogram(ids,i,z,r,y,role):
    tags,groups,radix=codes(i,role)
    c=[48,32,48][i]
    k=tags.shape[1]-1
    use=np.zeros(len(r),bool)
    use[ids]=True
    good=(y>=0)&use[:,None,None]
    rank=r[good].astype('int32')*c+y[good]
    raw=np.zeros(len(rank),'int32')
    for j,e in enumerate(neighborhood(z,k)):raw+=radix**j*tags[j,e[good]].astype('int32')
    cnt=np.bincount(rank*radix**4+raw)
    keys=np.flatnonzero(cnt)
    freq=cnt[keys]
    del cnt
    ids,side=np.divmod(keys,radix**4)
    expert,label=np.divmod(ids,c)
    notices=[side//radix**j%radix for j in range(4)]
    total=np.zeros(R*81*c,'float64')
    t=np.arange(T,dtype='float64')/T
    for n in range(16):
        visible=[g if n&(1<<j) else np.zeros_like(g) for j,g in enumerate(notices)]
        weight=(t**n.bit_count()*(1-t)**(4-n.bit_count())).mean()
        pairid=pair(groups,radix,visible)
        index=(expert*81+pairid)*c+label
        total+=np.bincount(index,weights=freq*weight,minlength=len(total))
    assert total.sum()==good.sum()
    return total.reshape(R,9,9,c)
def prior(h,counts):
    a=h.sum((1,2))+.5*(counts>0)
    return (a/a.sum(-1,keepdims=True))[:,None,None,:]
def smooth(h,p,alpha):return (h+alpha*p)/(h.sum(-1,keepdims=True)+alpha)
def axes(h,p,alpha):
    f=smooth(h.sum(1,keepdims=True),p,alpha)*smooth(h.sum(2,keepdims=True),p,alpha)/np.where(p>0,p,1.)
    return f/f.sum(-1,keepdims=True)
def fit(i):
    global R
    R=read(folder(i)/'prior.json')['R']
    start=time.perf_counter()
    d=training(i)
    r,z=d['assignments'],d['z']
    y=ranks(r,z,d['support'],d['counts'],len(d['classes']))
    lock=learn_edges(i,z,r,y)
    print(i,'edge dictionary',round(time.perf_counter()-start,1),flush=True)
    check,train=np.split(np.random.default_rng(591734).permutation(len(z)),[1584])
    summary={'edgeDictionary':lock,'training':sha(folder(i)/'training.npz'),'heldInternalRows':len(check),
        'heldOrder':hashlib.sha256(check.astype('<u2').tobytes()).hexdigest(),'retained':float((y>=0).mean())}
    paths=OUT/(LEVELS[i]+'-head.npz')
    np.savez_compressed(paths,support=d['support'],counts=d['counts'])
    for role in ('binary','edge'):
        h=histogram(train,i,z,r,y,role)
        v=histogram(check,i,z,r,y,role)
        p=prior(h,d['counts'])
        def loss(prob):return float(-(v*np.log(np.maximum(prob,1.e-50))).sum()/v.sum())
        baseline=loss(p)
        candidates=[.25,1,2,4,8,16,32,64,128,256]
        ablation=[(loss(axes(h,p,alpha)),alpha) for alpha in candidates]
        best_a,alpha=min(ablation)
        prior_ax=axes(h,p,alpha)
        joint=[(loss(smooth(h,prior_ax,beta)),beta) for beta in candidates]
        best_b,beta=min(joint)
        print(LEVELS[i],role,'calibration within train',baseline,best_a,best_b,alpha,beta,
              round(time.perf_counter()-start,1),flush=True)
        h+=v
        assert np.array_equal(h.sum((1,2)),d['counts'])
        weight=smooth(h,axes(h,prior(h,d['counts']),alpha),beta)
        dest=OUT/f'{LEVELS[i]}-{role}-weights.npz'
        np.savez_compressed(dest,probability=weight.reshape(R,81,-1))
        summary[role]=dict(sha256=sha(dest),alpha=alpha,beta=beta,base=baseline,factorized=ablation,joint=joint)
        del h,v,weight,prior_ax
    save(ROOT/(LEVELS[i]+'-fit.json'),summary)
if __name__=='__main__':
    preflight()
    style_preflight()
    for i in ([int(j) for j in sys.argv[1:]] or [0,1,2]):fit(i)
