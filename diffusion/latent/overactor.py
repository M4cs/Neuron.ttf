"""Fit independent aligned part fields and learn partial order from overlaps.

The fields are teachers. The native denoising model only sees clustered
probability vectors. No input image, masks, per-part templates, or original
drawing code are supplied when a caption is rendered.
"""
from overworld import *
import torch.nn as nn
import torch.nn.functional as F
from skyvae import parameters
from collections import Counter,defaultdict
import math

# Local frames, relative positional hints and permitted categorical features.
# Each output is 4 probability vectors (2x2) over 16 inks plus transparency.
# In particular a face, a pair of hands or a tail cannot see the world ID.
SPECS={
 'farFoot':('hip farFoot farFoot','actor color action light'),
 'back':('hip hip hip','action paint pitch light view'),
 'tail':('hip hip hip','tailLift color'),
 'jacket':('hip neck farGrip farElbow','actor color action lean pitch light cloth scarf outfit eyeColor'),
 'controls':('hip hub farGrip nearGrip rodTip float','action paint steering light view bounce'),
 'feet':('hip nearFoot nearFoot','actor color action light'),
 'arm':('hip nearGrip nearElbow','actor color cloth light'),
 'face':('face face face','design color eyeColor light'),
 'hub':('hub nearGrip nearGrip','action light'),
 'hands':('nearGrip farGrip farGrip','actor color grasp'),
 'door':('hip hip hip','paint pitch light view')
}
GROUPS=list(SPECS)
NUM=len(GROUPS)
HIP='hip'
POINTS=sorted({k for v in SPECS.values() for k in v[0].split()})
ATTRS=sorted({k for v in SPECS.values() for k in v[1].split()})
def canon(r):
    x,y=r['cx'],r['cy']
    anchors=r['anchors']
    pts={**anchors,'face':[x+r['hx'],y+r['hy']],'hub':anchors.get('wheelHub',anchors.get('handlebar',[x,y]))}
    a={**r,'cloth':r['coat'][1],'grasp':int(r['action']=='fishing')}
    return [pts.get(k,[x,y]) for k in POINTS],[a[k] for k in ATTRS]
def order(meta,action):
    # Topological ordering of observed overlap evidence per activity.
    # Ties use pooled precedence scores, then the part name.
    d=meta['stats']['train']['depth']
    edges=Counter()
    for v in d.values():edges.update(v)
    weighted=defaultdict(int)
    for k,n in edges.items():
        x,y=k.split('<');weighted[x]-=n;weighted[y]+=n
    e=[tuple(k.split('<')) for k in d[action]]
    q=set(GROUPS);out=[]
    while q:
        ok=q-{y for x,y in e if x in q}
        assert ok,action
        x=min(ok,key=lambda t:(weighted[t],t));out.append(x);q.remove(x)
    return out
def schema(tags):
    meta=get(OVER/'manifest.json')
    assert GROUPS==meta['groups']
    attrs=list(zip(*(canon(r)[1] for r in tags)))
    vocab={k:sorted(set(a)) for k,a in zip(ATTRS,attrs)}
    v=np.memmap(OVER/'train-layers.u8',mode='r',dtype='u1').reshape(len(tags),NUM,-1)
    on=(v.min(-1)<16)
    # Learn when parts can exist from the smallest label subset with
    # consistent outcomes across all training images.
    supports=[]
    for j,key in enumerate(GROUPS):
        for field in ('action','actor'):
            cases=defaultdict(list)
            for k,r in enumerate(tags):cases[r[field]].append(bool(on[k,j]))
            if all(max(x)==min(x) for x in cases.values()):
                supports.append([field,[name for name,x in cases.items() if max(x)]])
                break
        else:raise ValueError(key)
    return dict(vocab=vocab,selection=meta['selection'],supports=supports,
            order={a:order(meta,a) for a in PLAN['actions']},specs=SPECS)
def encode(rows,m):
    n=len(rows);p=[];a=[]
    for r in rows:
        pts,attrs=canon(r)
        p.append(pts)
        a.append([m['vocab'][k].index(val)+1 for k,val in zip(ATTRS,attrs)])
    assert max(map(max,a))<=16
    p=np.array(p);a=np.array(a)
    pp=np.zeros((NUM,n,6,2),'int32');tt=np.zeros((NUM,n,10),'int32')
    for j,(ks,vs) in enumerate(SPECS.values()):
        pt=[POINTS.index(k) for k in ks.split()];at=[ATTRS.index(k) for k in vs.split()]
        pp[j]=p[:,(pt+[pt[0]]*6)[:6]]
        tt[j,:,:len(at)]=a[:,at]
    return pp,tt
class Ensemble(nn.Module):
    def __init__(self,width=112):
        super().__init__()
        # Batched affine experts trained with equal minibatch sizes.
        self.root=nn.Embedding(NUM*(101*101+1),32)
        self.local=nn.Embedding(NUM*5*(37*37+1),12)
        self.attr=nn.Embedding(NUM*10*17,8)
        self.register_buffer('group',torch.arange(NUM)[:,None])
        self.register_buffer('axis',torch.arange(5)[None,None,:])
        self.register_buffer('slots',torch.arange(10)[None,None,:])
        self.W=nn.ParameterList()
        self.B=nn.ParameterList()
        for f,h in [(32+60+80+8,width),(width,width),(width,width),(width,68)]:
            self.W.append(nn.Parameter(torch.randn(NUM,f,h)*math.sqrt(1.6/f)))
            self.B.append(nn.Parameter(torch.zeros(NUM,1,h)))
    @staticmethod
    def index(d,s):
        v=d+s//2
        a,b=v.unbind(-1)
        return torch.where((a<0)|(b<0)|(a>=s)|(b>=s),s*s,a+b*s)
    @staticmethod
    def ray(a,b):
        u=a-b
        z=u.square().sum(-1).clamp_min(1.)
        t=(a*u).sum(-1)/z
        h=(a[...,0]*u[...,1]-a[...,1]*u[...,0])*z.rsqrt()
        return torch.stack([t.clamp(-1,2),h.clamp(-4,4)/2,(h.abs()+.25).reciprocal(),(t-.5).abs().clamp(0,2)],-1)
    def forward(self,xy,pts,attrs):
        d=xy[:,:,None]-pts
        a=self.root(self.index(d[:,:,0],101)+self.group*10202)
        b=self.local(self.index(d[:,:,1:],37)+(self.group[...,None]*5+self.axis)*1370)
        c=self.attr(attrs+(self.group[...,None]*10+self.slots)*17)
        r=d.float()
        # Controls get a pair of continuous rod and dangling line features.
        chain=self.ray(r[:,:,2],r[:,:,4])
        hook=self.ray(r[:,:,4],r[:,:,5])
        x=torch.cat([a,b.flatten(2),c.flatten(2),chain,hook],-1)
        for j,(w,bias) in enumerate(zip(self.W,self.B)):
            z=torch.baddbmm(bias,x,w)
            x=F.silu(z) if j<3 else z
        return x.view(NUM,-1,4,17)
def load(model,m,rows,name,device):
    meta=get(OVER/'manifest.json')
    path=OVER/(name+'-layers.u8')
    assert digest(path)==meta['hashes'][path.name]
    y=np.memmap(path,dtype='u1',mode='r').reshape(len(rows),NUM,64,2,96,2).transpose(1,0,2,4,3,5).reshape(NUM,-1,4)
    v=y.min(-1)<16
    coords=[np.flatnonzero(u).astype('int32') for u in v]
    lens=np.array(list(map(len,coords)))
    indices=torch.tensor(np.concatenate(coords),device=device)
    count=torch.tensor(lens,device=device)[:,None]
    start=torch.tensor(np.cumsum(lens)-lens,device=device)[:,None]
    y=torch.tensor(y,device=device)
    pts,attrs=[torch.tensor(z,device=device) for z in encode(rows,m)]
    keep=torch.tensor([[r[field] in seen for r in rows] for field,seen in m['supports']],device=device)
    assert np.array_equal(keep.cpu().numpy(),v.reshape(NUM,len(rows),-1).any(-1))
    def draw(n):
        ix=indices[start+(torch.rand(NUM,n,device=device)*count).long()]
        # 40% positive, 40% around a positive, 20% uniform.
        xy=torch.stack([ix%96,ix//96%64],2)
        q=n//5
        xy[:,2*q:4*q]+=torch.randint(-7,8,(NUM,2*q,2),device=device,dtype=xy.dtype)
        xy[:,4*q:]=torch.randint(0,96,(NUM,n-4*q,2),device=device,dtype=xy.dtype)
        xy[:,:,0].clamp_(0,95);xy[:,:,1].remainder_(64)
        i=ix//6144;g=model.group
        t=y[g,i*6144+xy[:,:,1]*96+xy[:,:,0]]
        return xy,pts[g,i],attrs[g,i],t.long()
    return draw
def train_shape(a):
    torch.manual_seed(a.seed);torch.set_num_threads(1)
    torch.backends.cuda.matmul.allow_tf32=True
    dev=a.device
    d=OUT/a.name;d.mkdir(exist_ok=True,parents=True)
    tags,_=data_split('train'); cal,_=data_split('calibration')
    m=schema(tags)
    print(m['supports'],m['order'],flush=True)
    put(d/'config.json',dict(version=1,seed=a.seed,width=a.width,steps=a.steps,batch=a.batch,lr=a.lr,
        source=digest(OVER/'manifest.json'),torch=str(torch.__version__),**m))
    net=Ensemble(a.width).to(dev)
    train=load(net,m,tags,'train',dev);test=load(net,m,cal,'calibration',dev)
    opt=torch.optim.AdamW(net.parameters(),lr=a.lr,weight_decay=.002,fused=dev=='cuda')
    sched=torch.optim.lr_scheduler.CosineAnnealingLR(opt,a.steps,eta_min=a.lr*.08)
    start=time.perf_counter();curve=[]
    for i in range(1,a.steps+1):
        xy,p,u,t=train(a.batch)
        opt.zero_grad(set_to_none=True)
        with torch.autocast('cuda',torch.bfloat16,enabled=dev=='cuda'):
            logits=net(xy,p,u)
            loss=F.cross_entropy(logits.flatten(0,2),t.flatten())
        loss.backward()
        nn.utils.clip_grad_norm_(net.parameters(),2.)
        opt.step();sched.step()
        if i==1 or i%500==0 or i==a.steps:
            with torch.no_grad():
                xy,p,u,y=test(6000)
                z=net(xy,p,u)
                pred=z.argmax(-1)
                v=(y!=16)
                fg=((pred==y)&v).sum((1,2))/v.sum((1,2))
                fp=((pred!=16)&~v).sum((1,2))/(~v).sum((1,2))
                r=dict(step=i,ce=float(loss.detach()),evalCE=float(F.cross_entropy(z.flatten(0,2),y.flatten())),
                       fg=fg.tolist(),fp=fp.tolist(),time=time.perf_counter()-start)
                curve.append(r)
                print(i,round(r['ce'],5),round(r['evalCE'],5),[round(float(x),3) for x in r['fg']],round(float(fp.mean()),5),round(r['time'],1),flush=True)
        if i in (a.steps//4,a.steps//2,3*a.steps//4,a.steps):
            path=d/('teacher-'+str(i)+'.npz')
            np.savez_compressed(path,**parameters(net))
            put(path.with_suffix('.json'),dict(config=digest(d/'config.json'),teacher=digest(path),curve=curve))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--name',default='overactor')
    p.add_argument('--device',default='cuda')
    p.add_argument('--steps',type=int,default=12000)
    p.add_argument('--width',type=int,default=128)
    p.add_argument('--batch',type=int,default=5120)
    p.add_argument('--seed',type=int,default=27603)
    p.add_argument('--lr',type=float,default=.004)
    train_shape(p.parse_args())
