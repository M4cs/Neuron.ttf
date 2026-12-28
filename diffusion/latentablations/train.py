"""CPU-only matched reverse controls. Use the frozen training split, never test labels."""
from common import (np, HERE, POSE, training, load_npz, load, save, sha, rankmap, fit_ranks)
import argparse, time
import torch
from torch.nn import functional as F
from denoise import MaskScore
torch.set_num_threads(1)

def shrink_hellinger(d,k=64):
    # Re-quantize the learned 64-D Hellinger fields, weighted by train-only use.
    x=load_npz(POSE/"project.npz")["centers"].astype("float64")
    w=np.bincount(d["assignments"].ravel(),minlength=len(x)).astype("float64")
    rng=np.random.default_rng(13639)
    seeds=[]
    distance=np.ones(len(x))
    for _ in range(k):
        mass=w*distance
        s=rng.choice(len(x),p=mass/mass.sum())
        seeds.append(s)
        squared=((x-x[s])**2).sum(-1)
        distance=squared if len(seeds)==1 else np.minimum(distance,squared)
    centers=x[seeds].copy()
    prev=None
    for _ in range(100):
        cls=(np.sum(centers**2,1)-2*x@centers.T).argmin(1)
        if np.array_equal(prev,cls):
            break
        count=np.bincount(cls,weights=w,minlength=k)
        assert count.min()>0
        centers.fill(0)
        np.add.at(centers,cls,x*w[:,None])
        centers/=count[:,None]
        prev=cls
    return cls.astype("uint16")

def derive(d,weak):
    # Score all 32 retained candidates per original or re-quantized local distribution.
    remap=shrink_hellinger(d) if weak else np.arange(len(d["counts"]),dtype="uint16")
    r=remap[d["assignments"]]
    support,counts=fit_ranks(r,d["z"],int(remap.max())+1)
    if not weak:
        assert np.array_equal(counts,d["counts"]) and np.array_equal(support,d["support"])
    rank=rankmap(support,counts)[r,d["z"]]
    rank[rank<0]=-100
    a=np.empty((*r.shape,6),dtype=np.int16)
    a[...,0]=r
    a[...,1]=rank
    b=np.pad(d["classes"][d["z"]],[(0,0),(1,1),(1,1)])
    a[...,2]=b[:,1:-1,:-2]
    a[...,3]=b[:,1:-1,2:]
    a[...,4]=b[:,:-2,1:-1]
    a[...,5]=b[:,2:,1:-1]
    return dict(data=torch.from_numpy(a.reshape(-1,6)),remap=remap,support=support,
                counts=counts,classes=d["classes"])
def fit(name,weak,T):
    d=training()
    controls=derive(d,weak)
    train=controls.pop("data")
    original=load(POSE/"fit.json")
    seed,batch,updates=[original[k] for k in ("seed","batch","updates")]
    torch.manual_seed(seed)
    net=MaskScore(dict(R=len(controls["counts"]),top=32),torch.tensor(controls["counts"]))
    opt=torch.optim.AdamW(net.parameters(),lr=.003)
    scheduler=torch.optim.lr_scheduler.CosineAnnealingLR(opt,updates,eta_min=.00018)
    def sample(n):
        row=train[torch.randint(len(train),(n,))].long()
        time=torch.randint(T,(n,5))
        return row[:,0],row[:,1],row[:,2:]*(time[:,1:]<time[:,:1])
    history=[]
    start=time.perf_counter()
    for i in range(1,updates+1):
        r,y,c=sample(batch)
        loss=F.cross_entropy(net(r,c),y)
        opt.zero_grad(set_to_none=True)
        loss.backward()
        opt.step()
        scheduler.step()
        if i==1 or not i%500 or i==updates:
            with torch.no_grad():
                r,y,c=sample(131072)
                row=dict(step=i,empirical=float(F.cross_entropy(net.prior[r],y)),
                         reverse=float(F.cross_entropy(net(r,c),y)))
                print(name,row,round(time.perf_counter()-start,2),"seconds",flush=True)
                history.append(row)
    output={k:v.detach().cpu().numpy() for k,v in net.named_parameters()}
    file=HERE/(name+".npz")
    np.savez_compressed(file,**output,**controls)
    save(file.with_suffix(".json"),dict(training=sha(POSE/"training.npz"),
         project=sha(POSE/"project.npz"),checkpoint=sha(file),seed=seed,batch=batch,
         torch=str(torch.__version__),steps=T,updates=updates,weak=weak,history=history,
         experts=len(controls["counts"]),retained=float(controls["counts"].sum()/len(train)),
         parameters=sum(v.size for v in output.values())))
if __name__=="__main__":
    args=argparse.ArgumentParser()
    args.add_argument("controls",nargs="+",choices=["weak","cpu8","cpu32"])
    for name in args.parse_args().controls:
        fit(name,name=="weak",32 if name=="cpu32" else 8)
