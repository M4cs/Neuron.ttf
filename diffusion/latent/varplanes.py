"""Shared offline conditional teachers for foreground layers and places.

Input is a discrete motif, structure and style, never a frame or a seed image.
Fit only named training controls. Do not interpret fitted accuracy as zero-shot.
"""
from vardata import *
from torch import nn
from torch.nn import functional as F
import torch
def path(name):return DATA/name
def source(name):
    if name in ('motions','motors','feathers','mammals'):
        if name=='motions':import varmotion as m
        elif name=='motors':import varmotor as m
        elif name=='feathers':import varplume as m
        else:import varfur as m
        ds=m.load(verify=True)
        rows=[r for r in ds.rows if r['split']=='train']
        ids=[r['id'] for r in rows]
        x=np.stack([ds.back[ids],ds.front[ids]],1)
        keys=['action','gesture','design','color']
        assert np.array_equal(m.PALETTE,PALETTE)
    elif name=='sages':
        import varsages as m
        rows,v=m.load('train')
        x=np.full((len(rows),1,128,192),16,'u1')
        x[:,0,12:84,56:136]=v
        keys=['name','layout','design','color']
    elif name=='mounts':
        import varmounts as m
        rows,v=m.load('train')
        x=v[:,None]
        keys=['name','layout','design','coat']
        assert np.array_equal(m.PALETTE,PALETTE)
    elif name in ('handling','seat'):
        if name=='seat':import varseat as m
        else:import varhandling as m
        rows,x=m.load('train')
        assert x.shape==(len(rows),2,128,192)
        keys=['action','gesture','design','color']
    elif name in ('seasons','valleys'):
        if name=='seasons':import varweather as m
        else:import varvalley as m
        rows,v=m.load('train')
        x=v[:,None]
        keys=['setting','layout','variant','light']
        assert np.array_equal(m.PALETTE,PALETTE)
    elif name=='muzzles':
        import varmuzzles as m
        rows,x=m.load('train')
        put(path(name)/'tags.json',{r['design']:{k:r[k] for k in ('legacyId','furDesign','furColor')} for r in rows})
        _,closed=m.load('train',sleeping=True)
        x=np.concatenate([x,closed])[:,None]
        rows=[dict(r,variant=0,tone=i) for i in range(2) for r in rows]
        keys=['noun','design','variant','tone']
    elif name=='aviary':
        import varbirds as m
        rows,head,body=m.load('train')
        x=np.stack([head,body],1)
        rows=[dict(r,variant=0,tone=0) for r in rows]
        keys=['noun','design','variant','tone']
    else:raise ValueError(name)
    assert all(r['split']=='train' for r in rows)
    return rows,x,keys
def indexed(rows,keys):
    vocab={k:list(dict.fromkeys(r[k] for r in rows)) for k in keys}
    # First two keys share the principal pose. Design / style changes
    # are lower-resolution corrections decoded through the same head.
    structures=list(dict.fromkeys((r[keys[0]],r[keys[1]]) for r in rows))
    detail=list(dict.fromkeys((r[keys[0]],r[keys[1]],r[keys[2]]) for r in rows))
    d=dict(keys=keys,vocab=vocab,structures=[list(i) for i in structures],detail=[list(i) for i in detail])
    if any('face' in r for r in rows):
        d['faces']=[]
        for trip in detail:
            q=[r['face'] for r in rows if tuple(r[k] for k in keys[:3])==trip]
            d['faces'].append(np.mean(q,axis=0).round().astype(int).tolist())
    return d
def encode(d,rows):
    keys=d['keys']
    out=[]
    for r in rows:
        a=[r[k] for k in keys]
        out.append([d['structures'].index(a[:2]),d['detail'].index(a[:3])]+[d['vocab'][k].index(r[k]) for k in keys])
    return torch.tensor(out,dtype=torch.int32,device='cuda')
class Artwork(nn.Module):
    def __init__(self,d):
        super().__init__()
        self.channels=d['channels'];self.n=d['n']
        self.register_buffer('block',torch.tensor([i//192*48+i%96//2 for i in range(6144)],dtype=torch.int32))
        self.register_buffer('side',torch.tensor([i//96%2*2+i%2 for i in range(6144)],dtype=torch.int32))
        self.register_buffer('offset',torch.tensor([0,128,256,384],dtype=torch.int32))
        self.register_buffer('coords',torch.tensor([[i%96/48.-1,i//96/32.-1] for i in range(6144)]))
        depth=d.get('depth',16)
        self.structure=nn.Embedding(len(d['structures'])*6144,12)
        self.variant=nn.Embedding(len(d['detail'])*1536,depth)
        self.tags=nn.Embedding(512,10)
        self.corner=nn.Embedding(4,10)
        self.head=nn.Sequential(nn.Linear(64+depth,192),nn.SiLU(),nn.Linear(192,192),nn.SiLU(),nn.Linear(192,144),nn.SiLU(),nn.Linear(144,self.n*4*self.channels))
        for e in [self.structure,self.variant,self.tags,self.corner]:nn.init.normal_(e.weight,std=.225)
    def forward(self,t,p):
        a=self.structure(6144*t[:,0]+p)
        b=self.variant(1536*t[:,1]+self.block[p])
        c=self.tags(self.offset+t[:,2:]).flatten(1)
        return self.head(torch.cat([a,b,c,self.corner(self.side[p]),self.coords[p]],1)).view(-1,self.channels*4,self.n)
class Teacher:
    def __init__(self,name):
        folder=path(name)
        self.d=d=get(folder/'fit.json')
        assert d['checkpoint']==digest(folder/'teacher.npz')
        m=Artwork(d)
        with np.load(folder/'teacher.npz') as v:m.load_state_dict({k:torch.as_tensor(v[k]) for k in m.state_dict()})
        self.net=m.cuda().eval()
    def faces(self,items):
        return [self.d['faces'][j] for j in encode(self.d,items)[:,1].tolist()]
    @torch.no_grad()
    def predict(self,items):
        t=encode(self.d,items);n=len(t)
        p=torch.arange(6144,device='cuda',dtype=torch.int32).repeat(n)
        y=self.net(t.repeat_interleave(6144,0),p)
        return y.view(n,64,96,self.d['channels'],2,2,self.d['n']).permute(0,3,1,4,2,5,6).reshape(n,self.d['channels'],128,192,self.d['n']).float().softmax(-1)
def train(name,steps=9000,batch=24576,seed=432109):
    directory=path(name);directory.mkdir(parents=True,exist_ok=True)
    if (directory/'fit.json').is_file():
        t=Teacher(name)
        assert t.d['steps']==steps
        return
    torch.set_num_threads(1);torch.manual_seed(seed);torch.backends.cuda.matmul.allow_tf32=True
    rows,x,keys=source(name)
    d=indexed(rows,keys);size,channels=x.shape[:2];n=int(x.max())+1
    idx=encode(d,rows);assert len({tuple(r) for r in idx.tolist()})==size
    d.update(channels=channels,n=n,steps=steps,batch=batch,seed=seed,corpus=sha256(x.tobytes()).hexdigest(),rowCount=size,split='train',keysHash=hashrow([{k:r[k] for k in keys} for r in rows]))
    if name=='handling':d.update(depth=12)
    net=Artwork(d).cuda()
    num=sum(p.numel() for p in net.parameters())
    y=torch.as_tensor(x,device='cuda',dtype=torch.uint8).view(size,channels,64,2,96,2).permute(0,2,4,1,3,5).reshape(-1,channels*4)
    fg=torch.nonzero((y!=16).any(1),as_tuple=True)[0] if n==17 else None
    opt=torch.optim.AdamW(net.parameters(),lr=.0055,weight_decay=.001,fused=True)
    sched=torch.optim.lr_scheduler.CosineAnnealingLR(opt,steps,eta_min=.00032)
    print('Fitting',name,size,'rows',num,'parameters',steps,'steps',flush=True)
    t=time.monotonic();history=[]
    for j in range(1,steps+1):
        z=torch.randint(len(y),(batch,),device='cuda')
        if fg is not None:z[:batch//2]=fg[torch.randint(len(fg),(batch//2,),device='cuda')]
        opt.zero_grad(set_to_none=True)
        label=y[z].long()
        with torch.autocast('cuda',torch.bfloat16):
            guess=net(idx[z//6144],z%6144)
            loss=F.cross_entropy(guess.flatten(0,1),label.flatten())
        loss.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(),3.)
        opt.step();sched.step()
        if j==1 or not j%1000 or j==steps:
            sel=label!=16
            history.append(dict(step=j,ce=float(loss.detach()),ink=float((guess.detach().argmax(-1)[sel]==label[sel]).float().mean())))
            print(history[-1],round(time.monotonic()-t,1),'s',flush=True)
    seconds=time.monotonic()-t
    torch.backends.cuda.matmul.allow_tf32=False
    np.savez_compressed(directory/'teacher.npz',**{k:v.detach().cpu().numpy() for k,v in net.state_dict().items()})
    d.update(params=num,seconds=seconds,history=history,checkpoint=digest(directory/'teacher.npz'))
    put(directory/'fit.json',d)
    model=Teacher(name)
    pred=np.concatenate([model.predict(rows[j:j+10]).argmax(-1).cpu().numpy().astype('u1') for j in range(0,size,10)])
    active=x!=16
    scores=dict(fitInk=float((x[active]==pred[active]).mean()),fitMask=float(((pred!=16)&active).sum()/((pred!=16)|active).sum()),unique=int(len(set(v.tobytes() for v in pred))))
    put(directory/'fit.json',dict(d,trainingOnly=scores))
    print('Fitted retention',scores,flush=True)
    palette=np.vstack([PALETTE,np.array([[239,225,201]],'u1')])
    pick=np.linspace(0,size-1,16).astype(int) if size<48 else np.arange(0,size,max(1,size//16))[:16]
    p=pred[pick];v=x[pick]
    if channels>1 and name!='aviary':p=np.where(p[:,1]<16,p[:,1],p[:,0]);v=np.where(v[:,1]<16,v[:,1],v[:,0])
    else:p=p[:,0];v=v[:,0]
    sheet=np.concatenate([v,p],2).reshape(-1,4,128,384).transpose(0,2,1,3).reshape(-1,1536)
    Image.fromarray(palette[sheet]).save(directory/'fit.png')
if __name__=='__main__':
    p=argparse.ArgumentParser(__doc__)
    p.add_argument('name');p.add_argument('--steps',type=int,default=9000)
    train(**vars(p.parse_args()))
