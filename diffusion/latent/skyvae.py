"""Conditional landscape field. All posterior observations stop at training.

This network is an offline teacher for the sampled 24 x 16 categorical prior.
Its stochastic scene styles are quantized to a finite number of global choices
when preparing a font. No continuous tensors are evaluated in a web page.
"""
from skycodec import *
from castdata import PLAN
from torch import nn
import torch.nn.functional as F
import os

def controls(rows):
    categories=['setting','light','action']
    names=[PLAN['settings'],PLAN['lights'],PLAN['actions']]
    tags=np.array([[names[i].index(r[k]) for i,k in enumerate(categories)] for r in rows])
    values=np.array([[r[k] for k in ('sunX','sunY','radius','horizon','floor','cx')] for r in rows])
    return tags,values
def labels(rows,device):
    tags,values=controls(rows)
    return torch.tensor(tags,dtype=torch.long,device=device),torch.tensor(values,dtype=torch.float32,device=device)
class Residual(nn.Module):
    def __init__(self,n):
        super().__init__()
        self.layers=nn.Sequential(nn.GroupNorm(8,n),nn.SiLU(),nn.Conv2d(n,n,3,padding=1),
                                  nn.GroupNorm(8,n),nn.SiLU(),nn.Conv2d(n,n,3,padding=1))
    def forward(self,x):return x+self.layers(x)
class Up(nn.Module):
    def __init__(self,k,n):
        super().__init__()
        self.conv=nn.Conv2d(k,n,3,padding=1)
        self.linear=nn.Linear(96,n*2)
        self.norm=nn.GroupNorm(8,n,affine=False)
        self.res=Residual(n)
    def forward(self,x,label):
        v=self.conv(F.interpolate(x,scale_factor=2,mode='nearest'))
        g,b=self.linear(label).chunk(2,dim=1)
        return self.res(F.silu(self.norm(v)*(1.+g[...,None,None])+b[...,None,None]))
class Teacher(nn.Module):
    def __init__(self):
        super().__init__()
        self.embed=nn.ModuleList(nn.Embedding(n,16) for n in (4,4,6))
        self.ink=nn.Embedding(16,8)
        self.cond=nn.Sequential(nn.Linear(54,128),nn.SiLU(),nn.Linear(128,96),nn.SiLU())
        self.down=nn.Sequential(nn.Conv2d(128,64,3,padding=1),nn.GroupNorm(8,64),nn.SiLU(),
            nn.Conv2d(64,96,4,stride=2,padding=1),Residual(96),nn.Conv2d(96,128,4,stride=2,padding=1),Residual(128))
        self.attr=nn.Linear(96,128)
        self.neck=nn.Sequential(nn.GroupNorm(8,128),nn.SiLU(),nn.Conv2d(128,12,1))
        self.initial=nn.Linear(96,4*6*128)
        self.stages=nn.ModuleList([Up(128,128),Up(128,96),Up(96,64)])
        self.add=nn.Sequential(nn.Conv2d(6,128,1),nn.SiLU(),nn.Conv2d(128,128,3,padding=1))
        self.grid=nn.ParameterList([nn.Parameter(torch.randn(1,w,8<<i,12<<i)*.2) for i,w in enumerate([128,96,64])])
        self.geom=nn.Sequential(nn.Conv2d(11,48,1),nn.SiLU(),nn.Conv2d(48,64,1))
        self.final=nn.Sequential(Residual(64),nn.GroupNorm(8,64),nn.SiLU(),nn.Conv2d(64,256,1),nn.PixelShuffle(4))
        self.register_buffer('gx',torch.arange(48)[None,None,:]*2+.5)
        self.register_buffer('gy',torch.arange(32)[None,:,None]*2+.5)
        self.register_buffer('cent',torch.tensor([[25,14,6,37,49,56]]))
        self.register_buffer('scale',torch.tensor([[12,8,2,3,10,10]]))
    def features(self,tags,v):
        fv=torch.cat([s(tags[:,i]) for i,s in enumerate(self.embed)]+[(v-self.cent)/self.scale],1)
        return self.cond(fv)
    def encode(self,ink,c):
        x=F.pixel_unshuffle(self.ink(ink.long()).permute(0,3,1,2),4)
        mu,lv=self.neck(self.down(x)+self.attr(c)[:,:,None,None]).float().chunk(2,dim=1)
        return mu,lv.clamp(-8,4)
    def decode(self,c,v,style):
        h=self.initial(c).reshape(-1,128,4,6)
        for i,stage in enumerate(self.stages):
            h=stage(h,c)+self.grid[i]
            if i==0:h=h+self.add(style)
        x,y=self.gx,self.gy
        sx,sy,r,z,f,u=v[:,:,None,None].unbind(1)
        dx,dy=x-sx,y-sy
        # Relative distances give the model its coordinate system, never a
        # rendered object, color mask or output image.
        rays=torch.stack(torch.broadcast_tensors(x/48-1,y/32-1,dx/32,dy/32,(y-z)/24,
            (y-f)/16,(x-u)/24,dx.clamp(-12,12)/12,dy.clamp(-12,12)/12,
            (y-f).clamp(-5,5)/5,(y-z).clamp(-5,5)/5),1)
        return self.final(h+self.geom(rays))
def parameters(model):
    return {k:v.detach().cpu().numpy() for k,v in model.state_dict().items()}
def restore(p,device):
    model=Teacher()
    with np.load(p,allow_pickle=False) as f:model.load_state_dict({k:torch.as_tensor(v) for k,v in f.items()})
    return model.eval().to(device)
def edge(y):
    return .5*((y[:,1:]!=y[:,:-1]).float().mean()+(y[:,:,1:]!=y[:,:,:-1]).float().mean())
def train(a,loader=data_split,encoder=labels,selection=SELECTION):
    torch.set_num_threads(1)
    torch.manual_seed(a.seed)
    torch.backends.cuda.matmul.allow_tf32=True;torch.backends.cudnn.allow_tf32=True
    d=OUT/a.name;d.mkdir(exist_ok=True,parents=True)
    device=a.device
    net=Teacher().to(device,memory_format=torch.channels_last)
    def split(name):
        rows,x=loader(name)
        return (*encoder(rows,device),torch.tensor(np.asarray(x[:len(x) if name=='train' else 128]),device=device,dtype=torch.uint8))
    tags,v,x=split('train')
    tt,tv,tx=split('calibration')
    sample=torch.randn(128,6,8,12,device=device)
    opt=torch.optim.AdamW(net.parameters(),lr=a.lr,weight_decay=.004,fused=device=='cuda')
    sched=torch.optim.lr_scheduler.CosineAnnealingLR(opt,a.steps,eta_min=a.lr*.06)
    start=time.perf_counter();history=[]
    for i in range(1,a.steps+1):
        ix=torch.randint(len(x),(a.batch,),device=device)
        opt.zero_grad(set_to_none=True)
        y=x[ix]
        with torch.autocast('cuda',torch.bfloat16,enabled=device=='cuda'):
            c=net.features(tags[ix],v[ix])
            mu,lv=net.encode(y,c)
            style=mu+torch.exp(.5*lv)*torch.randn_like(mu)
            kl=.5*(mu.square()+lv.exp()-1.-lv).sum()/len(ix)
            logits=net.decode(c,v[ix],style)
            ce=F.cross_entropy(logits,y.long())
            beta=a.beta*(.25+.75*min(1,i/(.42*a.steps)))
            loss=ce+beta*kl
        loss.backward()
        nn.utils.clip_grad_norm_(net.parameters(),3)
        opt.step();sched.step()
        if i==1 or i%400==0 or i==a.steps:
            with torch.no_grad(),torch.autocast('cuda',torch.bfloat16,enabled=device=='cuda'):
                c=net.features(tt[:128],tv[:128])
                mu,lv=net.encode(tx,c)
                fitted=net.decode(c,tv[:128],mu).argmax(1)
                draws=net.decode(c,tv[:128],sample).argmax(1)
                expected=net.decode(c,tv[:128],torch.zeros_like(sample)).argmax(1)
                r=dict(step=i,trainCE=float(ce.detach()),trainKL=float(kl.detach()),
                    priorEntropy=float(edge(draws)),targetEntropy=float(edge(tx)),reconstAccuracy=float((tx==fitted).float().mean()),
                    unconditionalStyle=float((tx==draws).float().mean()),styleSensitivity=float((draws!=expected).float().mean()))
                history.append(r);print(r,round(time.perf_counter()-start,1),flush=True)
        if i in [a.steps//3,2*a.steps//3,a.steps]:
            path=d/('teacher-'+str(i)+'.npz')
            np.savez_compressed(path,**parameters(net))
            put(path.with_suffix('.json'),dict(steps=i,seed=a.seed,batch=a.batch,schedule=a.steps,lr=a.lr,beta=a.beta,
                params=sum(x.numel() for x in net.parameters()),selection=selection,torch=str(torch.__version__),
                teacher=digest(path),curve=history))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--device',default='cuda')
    p.add_argument('--name',default='sky-style')
    p.add_argument('--steps',type=int,default=12000)
    p.add_argument('--batch',type=int,default=48)
    p.add_argument('--seed',type=int,default=81022)
    p.add_argument('--beta',type=float,default=.00065)
    p.add_argument('--lr',type=float,default=.002)
    train(p.parse_args())
