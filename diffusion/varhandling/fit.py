"""Fit a shared translation scorer to centered candidate costs. Grouped validation never sees reserved families."""
from learn import *
from varhandling.correction import *
def costs(y):
    # Complementary tasks. Holding geometry affects all but release. Mouth proxies
    # apply only to eating/drinking. The same predicted object is used for all actions.
    grip=y[:,:,[0,1,2,3,5,6,7]]
    lip=y[:,:,[0,2]]
    release=y[:,:,4]
    failure=(1.-grip[...,0]).mean(-1)
    weak=(1.-grip[...,1]).mean(-1)
    intensity=(1.-grip[...,2]).mean(-1)
    occlusion=grip[...,3].mean(-1)
    blurry=(1.-lip[...,4]).mean(-1)
    gap=lip[...,5].mean(-1)
    high=lip[...,6].mean(-1)
    # Avoiding false contact after release is also a priority.
    return (2*failure+weak+.5*intensity+1.8*occlusion+.33*blurry+.15*gap+.005*high+
           .55*release[...,4]+.12*release[...,7])
def fit(X,y,valid,reg):
    # Relative candidate costs remove mean object difficulty.
    weight=valid/valid.sum(1,keepdims=True)
    x=X-(X*weight[...,None]).sum(1,keepdims=True)
    t=y-(y*weight).sum(1,keepdims=True)
    z=x[valid];rhs=t[valid]
    return np.linalg.solve(z.T@z+np.eye(z.shape[1])*reg,z.T@rhs)
def decide(scores,valid):
    return np.argmin(np.where(valid,scores,np.inf),axis=1)
def ridge():
    predMeta,pred,rows,labels=load()
    data=np.load(ROOT/'correction-scratch.npz')
    used=data['trained'];attr=[r for r,keep in zip(rows,used) if keep]
    assert all(r['noun'] not in RESERVED and r['split']=='train' for r in attr)
    obj=masks(labels[used])
    y=costs(data['costs'])
    x=features(obj);valid=feasible(obj)
    norm=np.square(SHIFTS).sum(1)
    names=sorted(set(r['noun'] for r in attr))
    fold=np.array([names.index(r['noun'])%4 for r in attr])
    pilot={}
    for penalty in [0.,.001,.0025,.005,.01]:
        for reg in [.1,1.,10.,100.]:
            score=np.empty_like(y)
            for k in range(4):
                train=fold!=k
                w=fit(x[train],y[train],valid[train],reg)
                score[~train]=x[~train]@w + penalty*norm
            j=decide(score,valid);i=np.arange(len(j))
            pilot[reg,penalty]=float(y[i,j].mean())
    reg,penalty=min(pilot,key=pilot.get)
    w=fit(x,y,valid,reg)
    save=dict(version=1,reg=reg,penalty=penalty,grid=SHIFTS.tolist(),weights=np.round(w,8).tolist())
    common=np.argmin(np.where(valid,y,y[:,0,None]).mean(0))
    c=dict(constant=SHIFTS[common].tolist(),folds=4,weight=reg,penalty=penalty,bestCost=pilot[reg,penalty],baselineCost=float(y[:,0].mean()),
           tune=[dict(reg=k[0],penalty=k[1],cost=v) for k,v in pilot.items()],
           training=names,held=HELD,objectDigest=hashlib.sha256(labels[used].tobytes()).hexdigest())
    (ROOT/'correction.json').write_bytes((json.dumps(save,separators=(',',':'))+'\n').encode())
    (ROOT/'validation.json').write_bytes((json.dumps(c,indent=2)+'\n').encode())
    print('validation',reg,penalty,c['bestCost'],c['baselineCost'],flush=True)
    print('corrected',np.unique(decide(x@w+penalty*norm,valid),return_counts=True))
if __name__=='__main__':ridge()

