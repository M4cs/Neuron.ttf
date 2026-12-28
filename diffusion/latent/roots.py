"""Train coarse scene codes independently of caption metadata.

Old and new assignments are also graded against setting and facing AFTER
training. These labels are not supplied to the model. Validation codes
may select an oracle root only for the explicitly conditional score.
"""
from pathlib import Path
import argparse,collections,sys
import numpy as np
from codec import corpus,read,write,digest
def features(bank,n,ny=4,nx=6):
    meta=read(bank/'codec.json')
    k=meta['codes'];b=meta['block']
    z=np.memmap(bank/'codes.u16',mode='r',dtype='<u2',shape=(n,64//b,96//b))
    centers=np.load(bank/'encoder.npz')['centroids']
    rgb=centers.reshape(k,-1,4).mean(1)
    return np.rint(rgb[z].reshape(n,ny,(64//b)//ny,nx,(96//b)//nx,4).mean((2,4))*256).reshape(n,-1)
def lloyd(x,k,rng,restarts=16):
    best=None
    x=x.astype('float32')
    for trial in range(restarts):
        chosen=[rng.integers(len(x))]
        d=np.full(len(x),1e15)
        for i in range(1,k):
            d=np.minimum(d,((x-x[chosen[-1]])**2).sum(1))
            chosen.append(d.argmax() if trial%2==0 else rng.choice(len(x),p=d/d.sum()))
        center=x[chosen]
        a=None
        for _ in range(14):
            errors=((x[:,None]-center)**2).sum(2)
            next=errors.argmin(1)
            if np.array_equal(a,next):break
            a=next
            if len(np.unique(a))!=k:break
            center=np.array([x[a==j].mean(0) for j in range(k)])
        if len(np.unique(a))!=k:continue
        obj=float(errors.min(1).sum())
        if best is None or obj<best[0]:best=(obj,a)
    return best[1]
def purity(rows,g,ids):
    t=collections.defaultdict(collections.Counter)
    for k,i in zip(g,ids):t[int(k)][rows[i]['setting'],rows[i]['facing']]+=1
    return {name:v for name,v in [('rootCount',len(t)),('mixtures',sum(len(q)>1 for q in t.values())),('settingFacingPurity',sum(max(q.values()) for q in t.values())/len(ids))]}
def oracle(rows,bank,locked,ny=4,nx=6):
    x=features(bank,len(rows),ny,nx)
    ids=np.array(locked['ids']);g=np.array(locked['g'])
    y=np.array([r['prompt'] for r in rows])
    chosen=np.full(len(rows),-1,dtype=np.int32)
    for text in sorted(set(y[ids])):
        ix=ids[y[ids]==text];labels=g[y[ids]==text]
        c=np.unique(labels)
        mu=np.array([x[ix[labels==q]].mean(0) for q in c])
        test=np.flatnonzero(y==text)
        chosen[test]=c[((x[test,None]-mu)**2).sum(2).argmin(1)]
    chosen[ids]=g
    assert (chosen>=0).all()
    return chosen
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('folder','bank','out'):p.add_argument(name,type=Path)
    p.add_argument('--grid',type=int,default=2)
    p.add_argument('--states',type=int,default=12)
    p.add_argument('--seed',type=int,default=8162)
    a=p.parse_args()
    rows,train,*_=corpus(a.folder)
    x=features(a.bank,len(rows),4*a.grid,6*a.grid)
    ids=np.flatnonzero(train)
    y=np.array([rows[i]['prompt'] for i in ids])
    g=np.empty(len(ids),np.int64)
    rng=np.random.default_rng(a.seed)
    for k,text in enumerate(dict.fromkeys(y)):
        ix=np.flatnonzero(y==text)
        g[ix]=lloyd(x[ids[ix]],a.states,rng)+k*a.states
    a.out.mkdir(exist_ok=True,parents=True)
    meta=dict(g=g.tolist(),ids=ids.tolist(),records=digest(a.folder/'rows.jsonl'),grid=a.grid,seed=a.seed,states=a.states)
    write(a.out/'global.json',meta)
    stats=purity(rows,g,ids)
    print(stats)
    write(a.out/'structure.json',stats)
