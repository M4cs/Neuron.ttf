"""Pixels-only discriminative probes. No font features or prompts are inputs."""
import os
os.environ['CUBLAS_WORKSPACE_CONFIG']=':4096:8'
import numpy as np, torch as t
from torch import nn
from torch.nn import functional as F
from dataset import *

def device(seed):
    t.set_num_threads(3)
    np.random.seed(seed)
    t.manual_seed(seed)
    if t.cuda.is_available():
        t.cuda.set_per_process_memory_fraction(min(0.16,4.0*1024**3/t.cuda.get_device_properties(0).total_memory))
        t.backends.cudnn.allow_tf32=True
        return 'cuda'
    return 'cpu'

def conv(a,b,s=1):
    return nn.Sequential(nn.Conv2d(a,b,3,stride=s,padding=1,bias=False),
                         nn.BatchNorm2d(b),nn.SiLU(inplace=True))

class Geometry(nn.Module):
    def __init__(self):
        super().__init__()
        self.start=nn.Sequential(conv(16,24),conv(24,24))
        self.b=nn.Sequential(conv(24,32,2),conv(32,32))
        self.c=nn.Sequential(conv(32,48,2),conv(48,48))
        self.d=nn.Sequential(conv(48,64,2),conv(64,64))
        self.e=conv(112,48)
        self.f=conv(80,32)
        self.g=nn.Sequential(conv(56,24),nn.Conv2d(24,8,1))
    def forward(self,x):
        a=self.start(x); b=self.b(a); c=self.c(b); d=self.d(c)
        join=lambda u,v:t.cat((u,F.interpolate(v,scale_factor=2,mode='nearest')),1)
        c=self.e(join(c,d)); b=self.f(join(b,c)); y=self.g(join(a,b)).float()
        return y[:,:3],y[:,3:].flatten(2)

class Classifier(nn.Module):
    def __init__(self,c,heads):
        super().__init__()
        self.heads=heads
        self.layers=nn.Sequential(conv(c,24),conv(24,32,2),conv(32,32),conv(32,48,2),
                                  conv(48,48),conv(48,64,2),conv(64,80),nn.AdaptiveAvgPool2d(1),
                                  nn.Flatten(),nn.Linear(80,sum(heads)))
    def forward(self,x): return self.layers(x).float().split(self.heads,1)

def crop(images,eyes):
    n=len(images)
    x,y=eyes.unbind(-1)
    dx=t.arange(-12,12,device=images.device)
    col=(x[:,None,None]+dx[None,None,:]).clamp(0,95)
    row=(y[:,None,None]+dx[None,:,None]).clamp(0,63)
    return images[t.arange(n,device=images.device)[:,None,None],row,col]

class Probes(nn.Module):
    def __init__(self):
        super().__init__()
        self.geo=Geometry()
        self.face=Classifier(16,[3,8,12])
        self.silhouette=Classifier(2,[3,4])
        self.interaction=Classifier(16,[3])
        self.register_buffer('eye',t.eye(16))
        self.register_buffer('weight',t.tensor([1.0,2.0,4.0]))
    def inputs(self,x): return self.eye[x.long()].permute(0,3,1,2)
    def silhouette_inputs(self,m):
        return t.stack((m==1,m==2),1).float().contiguous(memory_format=t.channels_last)
    def loss(self,scenes,masks,targets,keypoints):
        n=len(scenes)
        pix=scenes[:,0]
        # The face reader sees only a local 24x24 crop, jittered on training
        # landmarks. At scoring time its center always comes from Geometry.
        jitter=t.randint(-2,3,(n,2),device=pix.device)
        face=self.face(self.inputs(crop(pix,keypoints[:,0]+jitter)))
        shape=self.silhouette(self.silhouette_inputs(masks))
        seg,heat=self.geo(self.inputs(pix))
        indices=keypoints[:,:,1]*96+keypoints[:,:,0]
        mask_loss=F.cross_entropy(seg,masks.long(),weight=self.weight)
        point_loss=F.cross_entropy(heat.transpose(1,2),indices)
        # Training intervention and clean examples are balanced. The reader
        # never receives landmarks, a target mask or a subject label.
        condition=t.randint(0,3,(n,),device=pix.device)
        contrast=scenes[t.arange(n,device=pix.device),condition]
        fault=self.interaction(self.inputs(contrast))[0]
        cls=sum(F.cross_entropy(p,targets[:,j]) for j,p in enumerate((*face,*shape)))
        bad=F.cross_entropy(fault,condition)
        return t.stack((mask_loss,point_loss,cls,bad))
    def predict(self,pix):
        seg,heat=self.geo(self.inputs(pix))
        masks=seg.argmax(1)
        j=heat.argmax(-1)
        points=t.stack((j%96,j//96),-1)
        face=self.face(self.inputs(crop(pix,points[:,0])))
        shape=self.silhouette(self.silhouette_inputs(masks))
        faults=self.interaction(self.inputs(pix))[0]
        logits=(*face,*shape,faults)
        return [masks.byte(),points.short(),heat.softmax(-1).amax(-1),
                t.cat([p.softmax(-1) for p in logits],-1)]

def train(seed=7162,steps=2200,batch=64):
    import time
    dev=device(seed)
    fit,vocab,arrays=training_data()
    data=[t.from_numpy(a).to(dev) for a in arrays]
    model=Probes().to(device=dev,memory_format=t.channels_last)
    opt=t.optim.AdamW(model.parameters(),lr=.002,weight_decay=.01,foreach=True)
    sched=t.optim.lr_scheduler.OneCycleLR(opt,.002,total_steps=steps,pct_start=.08,div_factor=5,final_div_factor=15)
    log=[]
    t0=time.perf_counter()
    for i in range(1,steps+1):
        idx=t.randint(0,len(fit),(batch,),device=dev)
        opt.zero_grad(set_to_none=True)
        with t.autocast(device_type=dev,dtype=t.bfloat16,enabled=dev=='cuda'):
            losses=model.loss(*(a[idx] for a in data))
            loss=(2*losses[0]+losses[1])+losses[2]+losses[3]
        loss.backward()
        t.nn.utils.clip_grad_norm_(model.parameters(),5.0)
        opt.step(); sched.step()
        if i%200==0 or i==1 or i==steps:
            item={'step':i,'losses':losses.detach().cpu().tolist()}
            print(item,'elapsed',round(time.perf_counter()-t0,1),flush=True)
            log.append(item)
    output=ROOT/('probe-'+str(seed)+'.pt')
    t.save(model.state_dict(),output)
    store('run-'+str(seed)+'.json',dict(seed=seed,batch=batch,steps=steps,
          ids=fit.tolist(),vocab=vocab,torch=t.__version__,device=dev,
          peak_reserved_bytes=t.cuda.max_memory_reserved() if dev=='cuda' else 0,
          checkpoint=digest(output),params=sum(p.numel() for p in model.parameters()),
          controls=read(ROOT/'controls.json'),source=read(SOURCE/'manifest.json')['hashes'],history=log))
if __name__=='__main__':
    import sys
    train(*map(int,sys.argv[1:]))
