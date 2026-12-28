"""Offline five-class v-prediction U-Net and its deterministic DDIM sampler.
All paths below are private research locations. No OpenType code here.
"""
from pathlib import Path
import os
ROOT=Path("E:/Glyphs/Neuron-Research")
SRC=ROOT/'flowers'
OUT=ROOT/'petals'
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
CLASSES=('daisy','dandelion','roses','sunflowers','tulips')
HALF_PI=math.pi/2
NULL=len(CLASSES)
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
    def __init__(self,width=64):
        super().__init__()
        a=width;b=2*a;c=3*a
        self.width=a
        self.register_buffer('freq',torch.exp(torch.linspace(math.log(math.pi),math.log(256*math.pi),64)))
        self.cond=nn.Sequential(nn.Linear(128,4*a),nn.SiLU(),nn.Linear(4*a,4*a))
        self.label=nn.Embedding(6,4*a)
        widths=[(a,a),(a,a),(b,b),(b,b),(c,c),(c,c),(c,c),(2*c,c),(c,c),(2*b,b),(b,b),(2*a,a),(a,a)]
        self.widths=[2*y for _,y in widths]
        self.film=nn.Sequential(nn.SiLU(),nn.Linear(4*a,sum(self.widths)))
        self.seq=nn.ModuleList([Block(x,y) for x,y in widths])
        self.stem=C(12,a,3,padding=1)
        self.d1=C(a,b,3,2,1);self.d2=C(b,c,3,2,1)
        self.u1=C(c,b,3,padding=1);self.u2=C(b,a,3,padding=1)
        self.a1=Global(c);self.a2=Global(c)
        self.head=nn.Sequential(unit(a),nn.SiLU(),init(C(a,12,3,padding=1),.2))
    def forward(self,x,t,labels):
        time=self.freq[None]*t[:,None]
        z=self.cond(torch.cat((time.sin(),time.cos()),1))+self.label(labels)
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

def class_id(label):
    if isinstance(label,str):return CLASSES.index(label)
    y=int(label)
    if not 0<=y<=NULL:raise ValueError(y)
    return y
def load(path=OUT/'teacher.pt',device='cuda'):
    data=torch.load(path,map_location='cpu',weights_only=True)
    assert tuple(data['classes'])==CLASSES
    net=Net(data['width'])
    net.load_state_dict(data['ema'])
    return net.to(device=device,memory_format=torch.channels_last).eval().requires_grad_(False)
def initial_noise(seeds,device):
    # Stable CPU random stream per seed. Labels never influence initial noise.
    return torch.stack([torch.randn((3,64,96),generator=torch.Generator().manual_seed(int(s))) for s in seeds]).to(device)
@torch.no_grad()
def draw(net,labels,seeds,steps=40,cfg=1.7,*,returned='u8',callback=None,initial=None):
    """One label (ID or class name), one integer seed per image. Batch manually for large jobs.
    returned='rgb' gives an NCHW float tensor in [-1,1], 'u8' gives NHWC uint8 numpy.
    """
    dev=next(net.parameters()).device
    y=torch.tensor([class_id(i) for i in labels],device=dev)
    assert len(y)==len(seeds)>0 and steps>=2
    x=initial_noise(seeds,dev) if initial is None else initial.float().to(dev)
    assert x.shape==(len(y),3,64,96)
    scale=torch.as_tensor(cfg,dtype=x.dtype,device=dev).view(-1,1,1,1)
    guided=not (isinstance(cfg,(float,int)) and float(cfg)==1.)
    q=torch.cat([torch.full_like(y,NULL),y]) if guided else y
    for k in range(steps,0,-1):
        t=k/steps
        s=math.sin(t*HALF_PI);a=math.cos(t*HALF_PI)
        sp=math.sin((k-1)/steps*HALF_PI);ap=math.cos((k-1)/steps*HALF_PI)
        with torch.autocast(device_type='cuda',dtype=torch.bfloat16,enabled=dev.type=='cuda'):
            v=net(torch.cat((x,x)) if guided else x,torch.full_like(q,t,dtype=torch.float32),q)
        if guided:
            u,v=v.chunk(2)
            v=u+scale*(v-u)
        clean=(a*x-s*v).clamp(-1,1)
        if callback is not None:callback(k,x,clean)
        x=ap*clean+sp*(s*x+a*v)
    if returned=='rgb':return x
    if returned!='u8':raise ValueError(returned)
    return (x.permute(0,2,3,1).clamp(-1,1)*127.5+127.5).round().byte().cpu().numpy()
