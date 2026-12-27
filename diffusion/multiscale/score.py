"""Train and lower a conditional 16-state discrete diffusion network for Max.

A sample is a cross of five clean symbols, corrupted by a time-indexed
uniform-replacement chain. Text activates a learned spatial feature at
the center. The same score network predicts the clean center at every
pixel. Training needs CUDA for speed only. Export and audit run on CPU.
"""
import argparse,json,time,sys,os
from pathlib import Path
import numpy as np
import torch
from torch import nn
import torch.nn.functional as F
D=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(D/'engine'))
from sweep import lower,settings
from finetune import configure

T,C,CONDITIONS,CONTEXTS,BINS=16,16,320,256,32
TEMPERATURE=.565
MASKS=[8,4]*8
root=D/'max/out'
get=lambda folder,key:json.loads((folder/(key+'.json')).read_bytes())
def put(folder,key,data):
    (folder/(key+'.json')).write_bytes((json.dumps(data,separators=(',',':'))+'\n').encode())
def q(a):
    return torch.eye(C)*a+(1-a)/C

class Score(nn.Module):
    def __init__(self):
        super().__init__()
        self.cond=nn.Embedding(CONDITIONS,192)
        self.center=nn.Embedding(C,56)
        self.prior=nn.Sequential(nn.Linear(192,320),nn.SiLU(),nn.Linear(320,192),nn.SiLU(),nn.Linear(192,C))
        self.conv=nn.Sequential(nn.Linear(256,768),nn.SiLU(),nn.Linear(768,896),nn.SiLU(),
                                nn.Linear(896,704),nn.SiLU(),nn.Linear(704,384),nn.SiLU(),nn.Linear(384,C))
        self.register_buffer('hot',torch.eye(C))
    def forward(self,idx,patch,a,ablate=False):
        z=self.cond(idx)
        evidence=torch.log(a*self.hot[patch[:,0]]+(1-a)/C)
        base=self.prior(z)+evidence
        if ablate:return base
        step=torch.cat([a,a.square(),(1-a).sqrt(),1-a],1)
        h=torch.cat([z,self.center(patch[:,0]),patch[:,1:].float()*2-1,step],1)
        return base+a*self.conv(h)

def codes(folder,device):
    m=get(folder,'spec')
    h,w,b=m['h'],m['w'],m['block']
    with np.load(folder/'projection.npz',allow_pickle=False) as f:
        bias=torch.from_numpy(f['bias']).to(device)
        kernel=torch.from_numpy(f['kernel']).to(device).float()
        e=torch.from_numpy(f['embedding']).to(device)
        raw=torch.cat([x.float()@kernel for x in e.split(4096)])+bias
        assert raw.amin()>=m['origin'] and raw.amax()<m['origin']+m['modulus']
        x=raw.reshape(-1,h//b,w//b,b,b).permute(0,1,3,2,4).reshape(-1,h*w)
        return ((x+2)//3).int().clamp(0,31)
class Set:
    def __init__(self,folder,device):
        m=get(folder,'spec')
        n=len(m['subjects'])
        self.d=device
        self.w,self.h=m['w'],m['h']
        self.n=self.w*self.h
        z=codes(folder,device)
        self.fx=z[:n]
        self.bx=z[n:]//4
        self.bx[0]=8+(self.bx[0]>=5).int()
        self.ov=self.read(folder/'object-data.npy')
        self.bv=self.read(folder/'scene-data.npy')
        self.t0=120;self.t1=self.ov.shape[1]
        assert self.bv.shape[1]==self.t1 and self.t1>self.t0
        self.masks=torch.tensor([0]+MASKS[::-1],device=device)
        self.noise=alpha.to(device)
        i=torch.arange(self.n,device=device)
        self.links=torch.stack([i,i-1,i+1,i-self.w,i+self.w],1)
        self.inside=(self.links>=0)&(self.links<self.n)
        self.inside[:,1]&=i%self.w!=0;self.inside[:,2]&=i%self.w!=self.w-1
        self.links.clamp_(0,self.n-1)
    def read(self,path):
        data=torch.from_numpy(np.load(path,mmap_mode='c')).flatten(2)
        if self.d=='cpu':return data
        buf=torch.empty(data.shape,dtype=torch.uint8,device=self.d)
        for k in range(0,len(data),64):buf[k:k+64].copy_(data[k:k+64])
        return buf
    @torch.no_grad()
    def batch(self,n,train=True,only=None):
        d=self.d
        o=torch.randint(1,len(self.fx),(n,),device=d)
        b=torch.randint(1,len(self.bx),(n,),device=d)
        o=torch.where(torch.rand(n,device=d)<.24,0,o)
        b=torch.where(torch.rand(n,device=d)<.15,0,b)
        if only=='scenes':o.zero_()
        if only=='objects':b.zero_()
        p=torch.randint(0,self.n,(n,),device=d)
        u=torch.randint(0 if train else self.t0,self.t0 if train else self.t1,(2,n),device=d)
        indices=self.links[p]
        ink=self.ov[o[:,None],u[0,:,None],indices].long()
        world=self.bv[b[:,None],u[1,:,None],indices].long()
        clean=torch.where(ink!=0,ink+7,world)
        condition=self.fx[o,p]*10+self.bx[b,p]
        t=torch.randint(1,T+1,(n,1),device=d)
        a=self.noise[t]
        random=torch.randint(C,clean.shape,device=d)
        xt=torch.where(torch.rand(clean.shape,device=d)<a,clean,random)
        xt=torch.where(self.inside[p],xt,0)
        xt[:,1:]=((xt[:,1:]&self.masks[t])!=0).long()
        return (condition,xt,a),clean[:,0]

@torch.inference_mode()
def evaluate(net,batch):
    inp,y=batch
    logits=net(*inp)
    base=net(*inp,ablate=True)
    return [float(t) for t in (F.cross_entropy(base,y),F.cross_entropy(logits,y),(logits.argmax(1)==y).float().mean())]

def train(a):
    torch.manual_seed(a.seed)
    torch.backends.cuda.matmul.allow_tf32=False
    folder=a.dir
    net=Score().to(a.device)
    print('Loading training data',a.device,flush=True)
    data=Set(folder,a.device)
    valid=data.batch(65536,False)
    if a.device=='cuda':
        torch.cuda.empty_cache()
        print('Allocated VRAM (MB)',round(torch.cuda.memory_allocated()/1e6,1),flush=True)
    opt=torch.optim.AdamW(net.parameters(),lr=a.lr,weight_decay=.0001,fused=a.device=='cuda')
    sched=torch.optim.lr_scheduler.CosineAnnealingLR(opt,a.updates,eta_min=.000055)
    tic=time.perf_counter()
    for it in range(1,a.updates+1):
        inputs,y=data.batch(a.batch)
        opt.zero_grad(set_to_none=True)
        with torch.autocast('cuda',dtype=torch.bfloat16,enabled=a.device=='cuda'):
            logits=net(*inputs)
            loss=F.cross_entropy(logits,y)
        loss.backward()
        opt.step()
        sched.step()
        if it==1 or it%500==0 or it==a.updates:
            values=evaluate(net,valid)
            print('Step',it,'prior/full loss/accuracy',*[round(t,6) for t in values],round(time.perf_counter()-tic,2),'s',flush=True)
            assert all(np.isfinite(values))
        if it%4000==0 or it==a.updates:
            tensors={k:v.detach().cpu().numpy() for k,v in net.state_dict().items()}
            np.savez_compressed(folder.parent/'score.npz',**tensors)
    proj=get(folder,'projection')
    num=sum(p.numel() for p in net.parameters())
    result={'updates':a.updates,'trainingObservations':a.updates*a.batch,'examplesPerClass':data.t0,
        'validationExamplesPerClass':data.t1-data.t0,'params':proj['spatial']+num,'denoiser':num,
        'classes':[len(data.fx)-1,len(data.bx)-1],'validationDraws':len(valid[1]),'measured':values,
        'seed':a.seed,'batch':a.batch,'lr':a.lr,'residualFit':proj['residualFit'],
        'torch':str(torch.__version__),'device':a.device}
    for key in ('scenes','objects'):result[key]=evaluate(net,data.batch(65536,False,key))
    put(folder,'training',result)
    with np.load(folder/'projection.npz',allow_pickle=False) as pr:
        from pack import save as archive
        archive(folder,tensors,pr)
    print(result,flush=True)

def load(file):
    net=Score()
    with np.load(file,allow_pickle=False) as f:
        net.load_state_dict({k:torch.from_numpy(f[k]) for k in f.files if not k.startswith('projection.')})
    return net.eval()

def export(a):
    folder=a.dir
    m=get(folder,'spec')
    suite=folder.parent/'sweep'
    suite.mkdir(parents=True,exist_ok=True)
    config=settings(TEMPERATURE,T)
    config.update({'mellow':[round(.68-(.68-.36)*(i/(T-1))**2,6) for i in range(T)]})
    if not a.sweep:config={a.sampler:config[a.sampler]}
    net=load(folder/'weights.npz')
    out={k:[] for k in config}
    lower(sys.modules[__name__],net,config,lambda k,i,data:out[k].append(data))
    for name,seq in out.items():
        arr=np.stack(seq)
        assert arr.shape==(T,CONDITIONS,CONTEXTS,C-1)
        arr.tofile(suite/(name+'.u8'))
        if name==a.sampler:
            arr.tofile(folder/'reverse.u8')
            m.update(sampler=name,steps=T,schedule=alpha.tolist(),masks=MASKS,temperatures=config[name])
            put(folder,'spec',m)
            print('Selected',name,'CPU compiled posterior bytes',arr.size,flush=True)
    put(suite,'plans',{'temperatures':config,'steps':T,'masks':MASKS})

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('task',choices=['train','export','all'])
    p.add_argument('--dir',type=Path,default=root)
    p.add_argument('--updates',type=int,default=16000)
    p.add_argument('--batch',type=int,default=6144)
    p.add_argument('--lr',type=float,default=.00165)
    p.add_argument('--seed',type=int,default=230925)
    p.add_argument('--threads',type=int,default=3)
    p.add_argument('--device',default='cuda' if torch.cuda.is_available() else 'cpu')
    p.add_argument('--sampler',default='anneal')
    p.add_argument('--sweep',action='store_true')
    a=p.parse_args()
    torch.set_num_threads(a.threads)
    spec=get(a.dir,'spec')
    configure(sys.modules[__name__],spec['steps'],spec['masks'])
    if a.task in ('train','all'):train(a)
    if a.task in ('export','all'):export(a)
