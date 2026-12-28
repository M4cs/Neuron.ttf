"""Teacher velocity and clean RGB targets for a downstream offline distiller."""
from .model import torch, NULL, class_id, HALF_PI

@torch.no_grad()
def estimate(net,x,t,labels,cfg=1.,*,clip=True):
    """x NCHW noisy RGB, t [0,1] with x(t)=cos(t*pi/2)*clean+sin(t*pi/2)*noise.
    Input clean range [-1,1]. Pass labels 0..4 or class strings, one per image.
    Returns float32 tensors velocity, clean and implied Gaussian noise before clipping.
    """
    dev=next(net.parameters()).device
    x=x.to(device=dev,dtype=torch.float32)
    y=torch.as_tensor(labels,dtype=torch.long,device=dev) if isinstance(labels,torch.Tensor) else torch.tensor([class_id(k) for k in labels],device=dev)
    assert x.shape==(len(y),3,64,96)
    t=torch.as_tensor(t,device=dev,dtype=torch.float32).reshape(-1).expand(len(y))
    guided=not (isinstance(cfg,(float,int)) and float(cfg)==1.)
    with torch.autocast(device_type='cuda',dtype=torch.bfloat16,enabled=dev.type=='cuda'):
        if guided:
            u,v=net(torch.cat([x,x]),torch.cat([t,t]),torch.cat([torch.full_like(y,NULL),y])).chunk(2)
            v=u+torch.as_tensor(cfg,dtype=torch.float32,device=dev).view(-1,1,1,1)*(v-u)
        else:v=net(x,t,y)
    phase=t[:,None,None,None]*HALF_PI
    a=phase.cos();s=phase.sin()
    clean=a*x-s*v
    return v,clean.clamp(-1,1) if clip else clean,s*x+a*v
