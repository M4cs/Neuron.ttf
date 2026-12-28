"""Two spatial scales, independent checkpoints. High-res input is a lossless
space-to-depth permutation retaining all four palette indices per cell."""
import os
os.environ['CUBLAS_WORKSPACE_CONFIG']=':4096:8'
from data import *
import torch as t
from torch import nn
from torch.nn import functional as F
import time,sys
def device(seed):
    t.set_num_threads(3)
    np.random.seed(seed); t.manual_seed(seed)
    if t.cuda.is_available():
        t.cuda.set_per_process_memory_fraction(min(0.15,3.6*1024**3/t.cuda.get_device_properties(0).total_memory))
        t.backends.cudnn.allow_tf32=True
        return 'cuda'
    return 'cpu'
def conv(a,b,s=1):
    return nn.Sequential(nn.Conv2d(a,b,3,stride=s,padding=1,bias=False),nn.BatchNorm2d(b),nn.SiLU(inplace=True))
class Geometry(nn.Module):
    def __init__(self,s):
        super().__init__(); self.s=s
        self.start=nn.Sequential(conv(16*s*s,32),conv(32,32))
        self.b=nn.Sequential(conv(32,40,2),conv(40,40))
        self.c=nn.Sequential(conv(40,48,2),conv(48,48))
        self.d=nn.Sequential(conv(48,64,2),conv(64,64))
        self.e=conv(112,48)
        self.f=conv(88,40)
        self.g=nn.Sequential(conv(72,32),nn.Conv2d(32,3*s*s+len(PARTS),1))
    def forward(self,x):
        a=self.start(x);b=self.b(a);c=self.c(b);d=self.d(c)
        join=lambda u,v:t.cat((u,F.interpolate(v,scale_factor=2,mode='nearest')),1)
        c=self.e(join(c,d));b=self.f(join(b,c));y=self.g(join(a,b)).float()
        seg,heat=y.split((3*self.s**2,len(PARTS)),1)
        return (F.pixel_shuffle(seg,self.s) if self.s>1 else seg),heat.flatten(2)
class Reader(nn.Module):
    def __init__(self,c,heads):
        super().__init__()
        self.heads=heads
        self.layers=nn.Sequential(conv(c,24),conv(24,32,2),conv(32,32),conv(32,48,2),
                          conv(48,48),conv(48,64,2),conv(64,80),nn.AdaptiveAvgPool2d(1),
                          nn.Flatten(),nn.Linear(80,sum(heads)))
    def forward(self,x):return self.layers(x).float().split(self.heads,1)
def crop(pix,points,s):
    x,y=points.unbind(-1)
    d=t.arange(-12*s,12*s,device=pix.device)
    col=(s*x[:,None,None]+d[None,None,:]).clamp(0,96*s-1)
    row=(s*y[:,None,None]+d[None,:,None]).clamp(0,64*s-1)
    return pix[t.arange(len(pix),device=pix.device)[:,None,None],row,col]
class Probe(nn.Module):
    def __init__(self,s):
        super().__init__();self.s=s
        self.geo=Geometry(s)
        self.face=Reader(16*s*s,[6,8,18])
        self.posture=Reader(2*s*s,[3,6])
        self.finish=Reader(16,[5])
        self.register_buffer('eye',t.eye(16))
        self.register_buffer('weight',t.tensor([1.0,2.5,4.0]))
    def pack(self,x):
        if self.s==2: x=F.pixel_unshuffle(x,2)
        return x.contiguous(memory_format=t.channels_last)
    def inputs(self,pix):return self.pack(self.eye[pix.long()].permute(0,3,1,2))
    def read(self,pix,eyes,mask):
        face=self.face(self.inputs(crop(pix,eyes,self.s)))
        body=self.posture(self.pack(t.stack([mask==1,mask==2],1).float()))
        gear=self.eye[pix.long()].permute(0,3,1,2)*(mask==2)[:,None,:,:]
        paint=self.finish(F.avg_pool2d(gear,self.s))
        return (*face,*body,*paint)
    def loss(self,pix,mask,labels,points):
        jitter=t.randint(-2,3,(len(pix),2),device=pix.device)
        semantic=self.read(pix,points[:,0]+jitter,mask)
        seg,heat=self.geo(self.inputs(pix))
        where=points[:,:,1]*96+points[:,:,0]
        m=F.cross_entropy(seg,mask.long(),weight=self.weight)
        k=F.cross_entropy(heat.transpose(1,2),where)
        terms=[F.cross_entropy(v,labels[:,j]) for j,v in enumerate(semantic)]
        return t.stack([m,k,*terms])
    def predict(self,pix):
        seg,heat=self.geo(self.inputs(pix))
        masks=seg.argmax(1)
        j=heat.argmax(-1)
        points=t.stack([j%96,j//96],-1)
        logits=self.read(pix,points[:,0],masks)
        return [masks.byte(),points.short(),heat.softmax(-1).amax(-1),t.cat([p.softmax(-1) for p in logits],-1)]
def train(s,seed=3191,steps=2800,batch=48):
    dev=device(seed)
    fit,vocab,arrays=training(s)
    data=[t.from_numpy(a).to(dev) for a in arrays];del arrays
    model=Probe(s).to(device=dev,memory_format=t.channels_last)
    opt=t.optim.AdamW(model.parameters(),lr=.002,weight_decay=.01,foreach=True)
    sched=t.optim.lr_scheduler.OneCycleLR(opt,.002,total_steps=steps,pct_start=.08,div_factor=5,final_div_factor=15)
    log=[]; t0=time.perf_counter()
    for i in range(1,steps+1):
        idx=t.randint(0,len(fit),(batch,),device=dev)
        opt.zero_grad(set_to_none=True)
        with t.autocast(device_type=dev,dtype=t.bfloat16,enabled=dev=='cuda'):
            terms=model.loss(*(a[idx] for a in data))
            loss=terms[0]*2+terms[1:].sum()
        loss.backward()
        t.nn.utils.clip_grad_norm_(model.parameters(),5.0)
        opt.step();sched.step()
        if i%400==0 or i==1 or i==steps:
            item={'step':i,'losses':terms.detach().cpu().tolist()}
            print(s,seed,i,[round(x,4) for x in item['losses']],round(time.perf_counter()-t0,1),flush=True)
            log.append(item)
    output=ROOT/f'probe-{s}-{seed}.pt'
    t.save(model.state_dict(),output)
    store(ROOT/f'run-{s}-{seed}.json',dict(seed=seed,batch=batch,steps=steps,scale=s,
          train_id_sha256=hashlib.sha256(fit.astype('<u4').tobytes()).hexdigest(),
          vocab=vocab,torch=t.__version__,device=dev,
          peak_reserved_bytes=t.cuda.max_memory_reserved() if dev=='cuda' else 0,
          checkpoint=digest(output),params=sum(p.numel() for p in model.parameters()),
          source=read(folder(s)/'manifest.json')['hashes'],history=log))
if __name__=='__main__':train(*map(int,sys.argv[1:]))
