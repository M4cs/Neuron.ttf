"""Fit eight-bin directional-pair denoisers on CPU with matched masks and sample order."""
from base import (np,ROOT,POSE,inputs,around,training_labels,sha,save,load,load_npz,check)
import argparse,time
import torch
from torch import nn
from torch.nn import functional as F
torch.set_num_threads(1)
MODELS={"bit9":("binary",9),"edge9":("edge",9),"edge16":("edge",16)}
NAMES=[prefix+name for prefix in ("strong-","weak-") for name in MODELS]
def codebook(model):
    m=load(ROOT/"codes.json")
    check(POSE/"training.npz",m["training"])
    check(ROOT/"codes.npz",m["dictionary"])
    name,k=MODELS[model]
    codes=load_npz(ROOT/"codes.npz")
    if name=="binary":
        return codes[name],np.tile(np.arange(9,dtype="uint8"),(2,1)),3,k
    return codes[name],codes["group"+str(k)],5,k

class PairNet(nn.Module):
    def __init__(self,counts,k):
        super().__init__()
        self.r=nn.Embedding(len(counts),48)
        self.net=nn.Sequential(nn.Linear(48+2*k,96),nn.SiLU(),nn.Linear(96,96),nn.SiLU(),nn.Linear(96,32))
        hist=counts.astype("float64")
        with np.errstate(divide="ignore"):
            prior=np.log(hist/hist.sum(1,keepdims=True))
        self.register_buffer("prior",torch.from_numpy(prior).float())
        self.register_buffer("tokens",torch.eye(k))
    def forward(self,r,xy):
        x=torch.cat([self.r(r),self.tokens[xy].flatten(1)],1)
        return self.prior[r]+self.net(x)

def run(name):
    field,method=name.split("-")
    d=inputs(field=="weak")
    tags,group,radix,k=codebook(method)
    r,y=training_labels(d)
    y[y<0]=-100
    sample_table=np.empty((*r.shape,6),dtype="int16")
    sample_table[...,0]=r
    sample_table[...,1]=y
    for j,src in enumerate(around(d["z"])):
        sample_table[...,2+j]=tags[j,src]
    data=torch.from_numpy(sample_table.reshape(-1,6))
    pair=torch.from_numpy(group.astype("int64"))
    original=load(POSE/"fit.json")
    seed,batch,updates,T=[original[v] for v in ("seed","batch","updates","steps")]
    torch.manual_seed(seed)
    net=PairNet(d["counts"],k)
    opt=torch.optim.AdamW(net.parameters(),lr=.003)
    lr=torch.optim.lr_scheduler.CosineAnnealingLR(opt,updates,eta_min=.00018)
    torch.manual_seed(seed+1)
    def sample(n):
        row=data[torch.randint(len(data),(n,))].long()
        times=torch.randint(T,(n,5))
        side=row[:,2:]*(times[:,1:]<times[:,:1])
        x=pair[0,side[:,0]+radix*side[:,1]]
        y=pair[1,side[:,2]+radix*side[:,3]]
        return row[:,0],row[:,1],torch.stack([x,y],1)
    history=[]
    start=time.perf_counter()
    for i in range(1,updates+1):
        r,y,xy=sample(batch)
        loss=F.cross_entropy(net(r,xy),y)
        opt.zero_grad(set_to_none=True)
        loss.backward()
        opt.step()
        lr.step()
        if i==1 or not i%500 or i==updates:
            with torch.no_grad():
                r,y,xy=sample(131072)
                row=dict(step=i,empirical=float(F.cross_entropy(net.prior[r],y)),
                         reverse=float(F.cross_entropy(net(r,xy),y)))
                print(name,row,round(time.perf_counter()-start,2),flush=True)
                history.append(row)
    path=ROOT/(name+".npz")
    output={k:v.detach().cpu().numpy() for k,v in net.named_parameters()}
    np.savez_compressed(path,**output)
    save(path.with_suffix(".json"),dict(field=field,method=method,steps=T,initialSeed=seed,
         scheduleSeed=seed+1,batch=batch,updates=updates,history=history,weights=sha(path),
         experts=len(d["counts"]),parameters=sum(v.size for v in output.values()),
         training=sha(POSE/"training.npz"),dictionary=sha(ROOT/"codes.npz"),torch=str(torch.__version__)))
if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("names",nargs="*")
    for name in (cli.parse_args().names or NAMES):
        assert name in NAMES
        run(name)
