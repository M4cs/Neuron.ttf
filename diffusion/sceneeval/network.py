"""Independent image-only recognition and localization at both native scales."""
from record import *
import sys,time
import torch as t
from torch import nn
from torch.nn import functional as F
def device(seed):
    t.set_num_threads(2); t.manual_seed(seed);np.random.seed(seed)
    if t.cuda.is_available():
        t.cuda.set_per_process_memory_fraction(min(.14,3.4*1024**3/t.cuda.get_device_properties(0).total_memory))
        t.backends.cudnn.allow_tf32=True
        return 'cuda'
    return 'cpu'
def conv(a,b,s=1):
    return nn.Sequential(nn.Conv2d(a,b,3,stride=s,padding=1,bias=False),nn.BatchNorm2d(b),nn.SiLU(inplace=True))
class Geometry(nn.Module):
    def __init__(self,s):
        super().__init__();self.s=s
        self.a=nn.Sequential(conv(16*s*s,32),conv(32,32))
        self.b=nn.Sequential(conv(32,40,2),conv(40,40))
        self.c=nn.Sequential(conv(40,48,2),conv(48,48))
        self.d=nn.Sequential(conv(48,64,2),conv(64,64))
        self.e=conv(112,48); self.f=conv(88,40)
        self.g=nn.Sequential(conv(72,32),nn.Conv2d(32,8*s*s+len(PARTS),1))
    def forward(self,x):
        a=self.a(x);b=self.b(a);c=self.c(b);d=self.d(c)
        join=lambda u,v:t.cat([u,F.interpolate(v,scale_factor=2,mode='nearest')],1)
        c=self.e(join(c,d));b=self.f(join(b,c));y=self.g(join(a,b)).float()
        seg,heat=y.split((8*self.s**2,len(PARTS)),1)
        return (F.pixel_shuffle(seg,self.s) if self.s>1 else seg),heat.flatten(2)
class Reader(nn.Module):
    def __init__(self,c,heads,spatial=False):
        super().__init__()
        self.heads=heads
        self.net=nn.Sequential(conv(c,24),conv(24,32,2),conv(32,32),conv(32,48,2),conv(48,48),conv(48,64,2),
              conv(64,72),nn.AdaptiveAvgPool2d((3,4) if spatial else 1),nn.Flatten(),nn.Linear(72*(12 if spatial else 1),sum(heads)))
    def forward(self,x):return self.net(x.contiguous(memory_format=t.channels_last)).float().split(self.heads,1)
def crop(pix,points,s):
    x,y=points.unbind(-1)
    d=t.arange(-14*s,14*s,device=pix.device)
    col=(s*x[:,None,None]+d[None,None,:]).clamp(0,96*s-1)
    row=(s*y[:,None,None]+d[None,:,None]).clamp(0,64*s-1)
    return pix[t.arange(len(pix),device=pix.device)[:,None,None],row,col]
class Probe(nn.Module):
    def __init__(self,s,vocab):
        super().__init__();self.s=s
        self.geo=Geometry(s)
        widths=[len(vocab[k]) for k in FIELDS]
        self.face=Reader(16*s*s,widths[:3])
        self.actor=Reader(s*s,widths[3:7])
        self.gear=Reader(16,widths[7:9])
        self.scene=Reader(16,widths[9:],True)
        self.register_buffer('table',t.eye(16))
        self.register_buffer('role',t.tensor(ROLES))
        self.register_buffer('weight',t.tensor([1.,2.,2.5,2.,7.,4.,6.,5.]))
        x=t.arange(96)[None,:];y=t.arange(64)[:,None]
        self.register_buffer('outer',((x<19)|(x>=77)|(y<9))[None,None].float())
    def pack(self,x):
        if self.s==2:x=F.pixel_unshuffle(x,2)
        return x.contiguous(memory_format=t.channels_last)
    def hot(self,pix):return self.table[pix.long()].permute(0,3,1,2)
    def heads(self,pix,eyes,mask):
        role=self.role[mask.long()]
        face=self.face(self.pack(self.hot(crop(pix,eyes,self.s))))
        action=self.actor(self.pack((role==1)[:,None].float()))
        source=self.hot(pix)
        equip=self.gear(F.avg_pool2d(source*(role==2)[:,None],self.s))
        world=self.scene(F.avg_pool2d(source,self.s)*self.outer)
        return (*face,*action,*equip,*world)
    def loss(self,pix,mask,labels,points):
        jitter=t.randint(-2,3,(len(pix),2),device=pix.device)
        semantic=self.heads(pix,points[:,0]+jitter,mask)
        seg,heat=self.geo(self.pack(self.hot(pix)))
        location=points[:,:,1]*96+points[:,:,0]
        m=F.cross_entropy(seg,mask.long(),weight=self.weight)
        h=F.cross_entropy(heat.transpose(1,2),location)
        return t.stack([m,h,*[F.cross_entropy(v,labels[:,j]) for j,v in enumerate(semantic)]])
    def predict(self,pix):
        seg,heat=self.geo(self.pack(self.hot(pix)))
        mask=seg.argmax(1);index=heat.argmax(-1)
        points=t.stack([index%96,index//96],-1)
        logits=self.heads(pix,points[:,0],mask)
        return mask.byte(),points.short(),heat.softmax(-1).amax(-1),t.cat([v.softmax(-1) for v in logits],-1)
def fit(s,seed,steps=1550,batch=36):
    dev=device(seed)
    vocab,raw=arrays(s,'train')
    assert vocab==read(ROOT/'protocol.json')['vocab']
    data=[t.from_numpy(a).to(dev) for a in raw]
    net=Probe(s,vocab).to(device=dev,memory_format=t.channels_last)
    opt=t.optim.AdamW(net.parameters(),lr=.002,weight_decay=.01,foreach=True)
    rate=t.optim.lr_scheduler.OneCycleLR(opt,.002,total_steps=steps,pct_start=.08,div_factor=5,final_div_factor=15)
    log=[];start=time.perf_counter()
    for j in range(1,steps+1):
        ix=t.randint(0,len(data[0]),(batch,),device=dev)
        opt.zero_grad(set_to_none=True)
        with t.autocast(device_type=dev,dtype=t.bfloat16,enabled=dev=='cuda'):
            values=net.loss(*(v[ix] for v in data))
            loss=values[0]*2+values[1:].sum()
        loss.backward()
        t.nn.utils.clip_grad_norm_(net.parameters(),5.0)
        opt.step();rate.step()
        if j in (1,500,1000,steps):
            log.append(dict(step=j,losses=values.detach().cpu().tolist()))
            print(s,seed,j,round(float(loss.detach().cpu()),4),round(time.perf_counter()-start,1),flush=True)
    f=ROOT/f'probe-{s}-{seed}.pt'
    t.save(net.state_dict(),f)
    cfg=dict(seed=seed,scale=s,steps=steps,batch=batch,torch=t.__version__,device=dev,checkpoint=sha(f),history=log,
       peak=t.cuda.max_memory_reserved() if dev=='cuda' else 0,protocol=sha(ROOT/'protocol.json'),
       inputs=[hashlib.sha256(r.tobytes()).hexdigest() for r in raw])
    save(f.with_suffix('.json'),cfg)
    print('saved',s,seed,cfg['peak'],flush=True)
if __name__=='__main__':
    if len(sys.argv)>1:fit(*map(int,sys.argv[1:]))
    else:
        for seed in SEEDS:
            for s in (2,1):fit(s,seed)
