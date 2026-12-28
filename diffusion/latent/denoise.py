"""Absorbing categorical reverse diffusion on learned spatial tokens.

In forward time each site independently becomes MASK in one of T uniform
bins. Sampling the reverse revelation bin up front has the same law as
testing a conditional reveal hazard each step. A network supplies the clean
label probability given the latent prior and visible neighbors. Unrevealed
neighbors all have the same missing symbol, independent of their tape.
"""
from pathlib import Path
import argparse,os,time,hashlib,sys
os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from codec import read,write,digest
BINS=32
def contexts(d,device):
    # 0 = absent or still masked, 1 and 2 are learned-code brightness bins.
    v=torch.arange(81,device=device)
    return torch.stack([v//(3**i)%3 for i in range(4)],1)
class MaskScore(nn.Module):
    def __init__(self,m,counts):
        super().__init__()
        self.r=nn.Embedding(m['R'],48)
        self.net=nn.Sequential(nn.Linear(60,96),nn.SiLU(),nn.Linear(96,96),nn.SiLU(),nn.Linear(96,m['top']))
        # Do not reduce aligned windows of short rows in parallel during
        # initialization. Compute the multinomial log prior once in float64.
        hist=counts.detach().cpu().numpy().astype('float64')
        with np.errstate(divide='ignore'):
            logp=np.log(hist/hist.sum(1,keepdims=True))
        assert np.isfinite(logp).any(1).all()
        self.register_buffer('prior',torch.from_numpy(logp).float())
        self.register_buffer('tokens',torch.eye(3))
    def forward(self,r,c):
        x=torch.cat([self.r(r),self.tokens[c].flatten(1)],1)
        return self.prior[r]+self.net(x)
def random_context(arr,device):
    z=arr['z'].astype(np.int32)
    n,h,w=z.shape
    prior=arr['assignments'][arr['groups']].astype(np.int32)
    cls=np.pad(arr['classes'][z],[(0,0),(1,1),(1,1)])
    around=np.stack([cls[:,1:-1,:-2],cls[:,1:-1,2:],cls[:,:-2,1:-1],cls[:,2:,1:-1]],-1).reshape(-1,4)
    r=prior.ravel()
    # A candidate set limits runtime storage. Do not count an omitted
    # token as a success when evaluating the fitted distribution.
    support=arr['support']
    matches=support[r]==z.ravel()[:,None]
    labels=np.where(matches.any(1),matches.argmax(1),-100)
    x=np.column_stack([r,labels,around])
    return torch.tensor(x,device=device,dtype=torch.long)
def sample(data,count,T):
    row=data[torch.randint(len(data),(count,),device=data.device)]
    r,truth,ctx=row[:,0],row[:,1],row[:,2:]
    random=torch.randint(T,(count,5),device=data.device)
    visible=random[:,1:]<random[:,:1]
    return r,truth,ctx*visible
def load(dir):
    m=read(dir/'prior.json')
    assert digest(dir/'training.npz')==m['training']
    arr=dict(np.load(dir/'training.npz',allow_pickle=False))
    net=MaskScore(m,torch.tensor(arr['counts'],dtype=torch.float32))
    return m,arr,net
def train(a):
    torch.manual_seed(a.seed)
    torch.backends.cuda.matmul.allow_tf32=False
    m,data,net=load(a.dir)
    net=net.to(a.device)
    train=random_context(data,a.device)
    opt=torch.optim.AdamW(net.parameters(),lr=.003,fused=a.device=='cuda')
    scheduler=torch.optim.lr_scheduler.CosineAnnealingLR(opt,a.updates,eta_min=.00018)
    history=[]
    start=time.time()
    for k in range(1,a.updates+1):
        r,z,c=sample(train,a.batch,a.steps)
        logits=net(r,c)
        loss=F.cross_entropy(logits,z)
        opt.zero_grad(set_to_none=True)
        loss.backward()
        opt.step();scheduler.step()
        if k in (1,a.updates) or not k%500:
            with torch.no_grad():
                vr,vz,vc=sample(train,131072,a.steps)
                base=F.cross_entropy(net.prior[vr],vz)
                full=F.cross_entropy(net(vr,vc),vz)
                record={'step':k,'resampledTrain':float(full),'prior':float(base)}
                history.append(record)
                print(record,round(time.time()-start,1),'s',flush=True)
    output={k:v.detach().cpu().numpy() for k,v in net.named_parameters()}
    np.savez_compressed(a.dir/'weights.npz',**output)
    write(a.dir/'fit.json',dict(steps=a.steps,batch=a.batch,updates=a.updates,seed=a.seed,torch=str(torch.__version__),count=sum(v.size for v in output.values()),history=history))
def reload(dir):
    m,data,net=load(dir)
    with np.load(dir/'weights.npz',allow_pickle=False) as weights,torch.no_grad():
        for name,p in net.named_parameters():p.copy_(torch.tensor(weights[name]))
    return m,data,net.eval()

def lower(p,support,levels=BINS):
    # Snap to 40 fractional bits so exact half-bin probabilities computed
    # via log/exp select the same lower address on different CPU libraries.
    cdf=torch.round(p.cumsum(-1)*2**40)/2**40
    cdf[:,-1]=1
    assert BINS%levels==0 and levels>0
    u=((torch.arange(levels,dtype=p.dtype)+.5)/levels).repeat_interleave(BINS//levels).expand(len(p),-1).contiguous()
    rank=torch.searchsorted(cdf.contiguous(),u)
    assert rank.max()<support.shape[-1]
    return support.gather(1,rank).numpy().astype('<u2')
@torch.no_grad()
def export(a):
    torch.set_num_threads(1)
    m,data,net=reload(a.dir)
    net=net.double()
    hist=torch.tensor(data['counts'],dtype=torch.float64)
    net.prior=(hist/hist.sum(1,keepdim=True)).log()
    support=torch.tensor(data['support'].astype('int64'))
    index=torch.arange(m['R'])
    ctx=contexts(m,'cpu')
    levels=getattr(a,'levels',BINS)
    base=lower((net.prior/a.temperature).softmax(1),support,levels)
    rows=[]
    for chunk in index.split(64):
        r=chunk.repeat_interleave(81)
        q=ctx.repeat(len(chunk),1)
        prob=(net(r,q)/a.temperature).softmax(1)
        rows.append(lower(prob,support[r],levels).reshape(len(chunk),81,BINS))
    code=np.concatenate(rows)
    stats=dict(exportPrecision='float64-fixed40',steps=read(a.dir/'fit.json')['steps'],bins=BINS,temperature=a.temperature,shape=list(code.shape),different=float((code!=base[:,None]).mean()),weights=digest(a.dir/'weights.npz'))
    if levels!=BINS:stats['levels']=levels
    print('Export',stats,flush=True)
    if a.check:
        assert (a.dir/'transition.u16').read_bytes()==code.tobytes()
        assert (a.dir/'independent.u16').read_bytes()==base.tobytes()
        return
    code.tofile(a.dir/'transition.u16')
    base.tofile(a.dir/'independent.u16')
    if 'project' not in m:data['assignments'].astype('<u2').tofile(a.dir/'clusters.u16')
    write(a.dir/'sampler.json',stats)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('dir',type=Path)
    p.add_argument('--updates',type=int,default=4000)
    p.add_argument('--batch',type=int,default=4096)
    p.add_argument('--seed',type=int,default=2267)
    p.add_argument('--steps',type=int,default=8)
    p.add_argument('--temperature',type=float,default=1.)
    p.add_argument('--levels',type=int,default=BINS,choices=(4,8,16,32))
    p.add_argument('--export',action='store_true')
    p.add_argument('--check',action='store_true')
    p.add_argument('--device',default='cuda' if torch.cuda.is_available() else 'cpu')
    a=p.parse_args();torch.set_num_threads(1)
    if not a.export and not a.check:train(a)
    export(a)
