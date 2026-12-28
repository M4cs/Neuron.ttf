"""Offline Vista multi-class v-prediction U-Net and its deterministic DDIM sampler.
All paths below are private research locations. No OpenType code here.
"""
from pathlib import Path
import os
ROOT=Path("E:/Glyphs/Neuron-Research")
FLOWERS=ROOT/'flowers'
PETALS=ROOT/'petals'
SOURCE=ROOT/'pd12'/'ready'
OUT=ROOT/'vista'
for k,v in {'TMP':'tmp','TEMP':'tmp','CUDA_CACHE_PATH':'cuda','TORCH_HOME':'torch',
            'TORCHINDUCTOR_CACHE_DIR':'inductor','TRITON_CACHE_DIR':'triton','PYTHONPYCACHEPREFIX':'pycache'}.items():
    os.environ[k]=str(OUT/v)
for k in ('OPENBLAS','MKL','OMP'):os.environ[k+'_NUM_THREADS']='1'
import sys,math,hashlib,json
sys.dont_write_bytecode=True
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
FLOWER_LABELS=('daisy','dandelion','roses','sunflowers','tulips')
HALF_PI=math.pi/2
PARENT_SHA256='193a75f9f756da04ef0a3fa07737c8fa03e8f026d113d27400f22ce105f47952'
TRAITS=('view','setting')
def unique(labels):
    keys=tuple(labels)
    if len(set(keys))!=len(keys) or any(not isinstance(k,str) or not k.strip() or k!=k.strip() for k in keys):
        raise ValueError('Expected unique, nonempty label strings')
    return keys
C=nn.Conv2d
def unit(n):return nn.GroupNorm(8,n,eps=1e-5)
def init(m,gain=0.01):
    with torch.no_grad():
        m.weight.mul_(gain)
        if m.bias is not None:m.bias.zero_()
    return m
class Block(nn.Module):
    def __init__(self,m,n):
        super().__init__()
        self.c1=nn.Sequential(unit(m),nn.SiLU(),C(m,n,3,padding=1))
        self.n=nn.GroupNorm(8,n,eps=1e-5,affine=False)
        self.c2=init(C(n,n,3,padding=1),.15)
        self.skip=C(m,n,1) if m!=n else nn.Identity()
    def forward(self,x,ab):
        y=self.n(self.c1(x))
        a,b=ab[:,:,None,None].chunk(2,1)
        return self.skip(x)+self.c2(F.silu(y*(1+a)+b))
class Global(nn.Module):
    def __init__(self,d):
        super().__init__()
        self.qkv=nn.Sequential(unit(d),C(d,3*d,1))
        self.out=init(C(d,d,1),.15)
    def forward(self,x):
        b,c,h,w=x.shape
        # One head for every 32 channels.
        q,k,v=self.qkv(x).flatten(2).transpose(1,2).reshape(b,h*w,3,c//32,32).permute(2,0,3,1,4).unbind(0)
        r=F.scaled_dot_product_attention(q,k,v)
        return x+self.out(r.transpose(1,2).reshape(b,h,w,c).permute(0,3,1,2))
class Net(nn.Module):
    def __init__(self,width=64,classes=FLOWER_LABELS,attributes=None):
        super().__init__()
        a=width;b=2*a;c=3*a
        self.width=a
        self.register_buffer('freq',torch.exp(torch.linspace(math.log(math.pi),math.log(256*math.pi),64)))
        self.cond=nn.Sequential(nn.Linear(128,4*a),nn.SiLU(),nn.Linear(4*a,4*a))
        self.classes=unique(classes)
        self.null=len(self.classes)
        self.label=nn.Embedding(self.null+1,4*a)
        self.attributes={k:unique(attrs) for k,attrs in (attributes or {}).items() if attrs}
        if not set(self.attributes)<=set(TRAITS):raise ValueError('Unknown attribute')
        self.effects=nn.ModuleDict({k:nn.Embedding(len(v)+1,4*a,padding_idx=0) for k,v in self.attributes.items()})
        for module in self.effects.values():nn.init.zeros_(module.weight)
        widths=[(a,a),(a,a),(b,b),(b,b),(c,c),(c,c),(c,c),(2*c,c),(c,c),(2*b,b),(b,b),(2*a,a),(a,a)]
        self.widths=[2*y for _,y in widths]
        self.film=nn.Sequential(nn.SiLU(),nn.Linear(4*a,sum(self.widths)))
        self.seq=nn.ModuleList([Block(x,y) for x,y in widths])
        self.stem=C(12,a,3,padding=1)
        self.d1=C(a,b,3,2,1);self.d2=C(b,c,3,2,1)
        self.u1=C(c,b,3,padding=1);self.u2=C(b,a,3,padding=1)
        self.a1=Global(c);self.a2=Global(c)
        self.head=nn.Sequential(unit(a),nn.SiLU(),init(C(a,12,3,padding=1),.2))
    def forward(self,x,t,labels,attrs=None):
        time=self.freq[None]*t[:,None]
        z=self.cond(torch.cat((time.sin(),time.cos()),1))+self.label(labels)
        if attrs:
            for name,values in attrs.items():
                z=z+self.effects[name](values)
        p=self.film(z).split(self.widths,1)
        f=self.seq
        x=self.stem(F.pixel_unshuffle(x,2).contiguous(memory_format=torch.channels_last))
        a=f[1](f[0](x,p[0]),p[1])
        b=f[3](f[2](self.d1(a),p[2]),p[3])
        c=f[4](self.d2(b),p[4])
        x=self.a1(f[5](c,p[5]))
        x=self.a2(f[6](x,p[6]))
        x=f[8](f[7](torch.cat([x,c],1),p[7]),p[8])
        x=self.u1(F.interpolate(x,scale_factor=2,mode='nearest'))
        x=f[10](f[9](torch.cat([x,b],1),p[9]),p[10])
        x=self.u2(F.interpolate(x,scale_factor=2,mode='nearest'))
        x=f[12](f[11](torch.cat([x,a],1),p[11]),p[12])
        return F.pixel_shuffle(self.head(x),2).float()


def class_id(label,classes):
    if isinstance(label,str):return classes.index(label)
    y=int(label)
    if not 0<=y<=len(classes):raise ValueError('Unknown class index')
    return y
def load(path=OUT/'teacher.pt',device='cuda'):
    """Load only a trusted model file. No image indexes or scene metadata required."""
    if str(device).split(':')[0]=='cpu':torch.set_num_threads(1)
    data=torch.load(path,map_location='cpu',weights_only=True)
    net=Net(data['width'],data['classes'],data.get('attributes'))
    net.load_state_dict(data['ema'])
    return net.to(device=device,memory_format=torch.channels_last).eval().requires_grad_(False)
def from_petals(classes,attributes=None,*,device='cuda',seed=11435):
    """Copy all shared weights exactly and map existing embeddings by label, never by index."""
    path=PETALS/'teacher.pt'
    if hashlib.sha256(path.read_bytes()).hexdigest()!=PARENT_SHA256:raise RuntimeError('Unexpected Petals checkpoint')
    classes=unique(classes)
    if not set(FLOWER_LABELS)<=set(classes):raise ValueError('Vista retention requires all five base classes')
    base=load(path,device='cpu')
    if base.classes!=FLOWER_LABELS:raise ValueError('Unexpected base classes')
    model=Net(base.width,classes,attributes)
    state=base.state_dict()
    src=state['label.weight']
    mean=src[:-1].mean(0)
    scale=src[:-1].std(0).clamp(.1,2.0)
    rows=[]
    for name in classes:
        if name in base.classes:rows.append(src[base.classes.index(name)])
        else:
            # Independent per-name initialization makes a reordered label list harmless.
            sid=int(hashlib.sha256((str(seed)+'/'+name).encode()).hexdigest()[:15],16)
            z=torch.randn(mean.shape,generator=torch.Generator().manual_seed(sid))
            rows.append(mean+.65*z*scale)
    state['label.weight']=torch.stack(rows+[src[base.null]])
    state.update({k:v for k,v in model.state_dict().items() if k.startswith('effects.')})
    model.load_state_dict(state)
    return tuple(q.to(device=device,memory_format=torch.channels_last) for q in (model,base))
def encode_labels(net,labels,dev):
    if isinstance(labels,torch.Tensor):
        return labels.to(device=dev,dtype=torch.long).flatten()
    if isinstance(labels,(str,int)):labels=[labels]
    return torch.tensor([class_id(i,net.classes) for i in labels],device=dev)
def attributes(net,y,*,view=None,setting=None):
    out={}
    for key,value in (('view',view),('setting',setting)):
        if value is None:continue
        choices=net.attributes.get(key)
        if not choices:raise ValueError('Checkpoint has no '+key+' conditioning')
        if isinstance(value,str):value=[value]*len(y)
        if len(value)!=len(y):raise ValueError('Pass one '+key+' per sample')
        codes=torch.tensor([0 if v in (None,'') else choices.index(v)+1 for v in value],device=y.device)
        out[key]=torch.where(y==net.null,0,codes)
    return out
def batch_cfg(net,y,attrs,cfg):
    guided=not (isinstance(cfg,(float,int)) and float(cfg)==1.)
    q=torch.cat([torch.full_like(y,net.null),y]) if guided else y
    z={k:torch.cat([torch.zeros_like(v),v]) if guided else v for k,v in attrs.items()}
    return q,z,guided
def initial_noise(seeds,device):
    # Stable CPU random stream per seed. Labels never influence initial noise.
    return torch.stack([torch.randn((3,64,96),generator=torch.Generator().manual_seed(int(s))) for s in seeds]).to(device)
@torch.no_grad()
def draw(net,labels,seeds,steps=40,cfg=1.7,*,returned='u8',callback=None,initial=None,view=None,setting=None):
    """One label (ID or class name), one integer seed per image. Batch manually for large jobs.
    returned='rgb' gives an NCHW float tensor in [-1,1], 'u8' gives NHWC uint8 numpy.
    """
    dev=next(net.parameters()).device
    y=encode_labels(net,labels,dev)
    assert len(y)==len(seeds)>0 and steps>=2
    x=initial_noise(seeds,dev) if initial is None else initial.float().to(dev)
    assert x.shape==(len(y),3,64,96)
    scale=torch.as_tensor(cfg,dtype=x.dtype,device=dev).view(-1,1,1,1)
    q,z,guided=batch_cfg(net,y,attributes(net,y,view=view,setting=setting),cfg)
    for k in range(steps,0,-1):
        t=k/steps
        s=math.sin(t*HALF_PI);a=math.cos(t*HALF_PI)
        sp=math.sin((k-1)/steps*HALF_PI);ap=math.cos((k-1)/steps*HALF_PI)
        with torch.autocast(device_type='cuda',dtype=torch.bfloat16,enabled=dev.type=='cuda'):
            v=net(torch.cat((x,x)) if guided else x,torch.full_like(q,t,dtype=torch.float32),q,z)
        if guided:
            u,v=v.chunk(2)
            v=u+scale*(v-u)
        clean=(a*x-s*v).clamp(-1,1)
        if callback is not None:callback(k,x,clean)
        x=ap*clean+sp*(s*x+a*v)
    if returned=='rgb':return x
    if returned!='u8':raise ValueError(returned)
    return (x.permute(0,2,3,1).clamp(-1,1)*127.5+127.5).round().byte().contiguous().cpu().numpy()

@torch.no_grad()
def estimate(net,x,t,labels,cfg=1.,*,clip=True,view=None,setting=None):
    """Return velocity, optionally clipped clean RGB and implied noise for a VP state."""
    dev=next(net.parameters()).device
    x=x.to(device=dev,dtype=torch.float32)
    y=encode_labels(net,labels,dev)
    assert x.shape==(len(y),3,64,96)
    t=torch.as_tensor(t,device=dev,dtype=torch.float32).reshape(-1).expand(len(y))
    q,attrs,guided=batch_cfg(net,y,attributes(net,y,view=view,setting=setting),cfg)
    with torch.autocast(device_type='cuda',dtype=torch.bfloat16,enabled=dev.type=='cuda'):
        v=net(torch.cat([x,x]) if guided else x,torch.cat([t,t]) if guided else t,q,attrs)
    if guided:
        u,v=v.chunk(2)
        v=u+torch.as_tensor(cfg,dtype=torch.float32,device=dev).view(-1,1,1,1)*(v-u)
    phase=t[:,None,None,None]*HALF_PI
    a=phase.cos();s=phase.sin()
    clean=a*x-s*v
    return v,clean.clamp(-1,1) if clip else clean,s*x+a*v
