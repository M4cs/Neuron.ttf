"""Fit a spatial teacher and a pose regression on TRAIN frames only.

The regression sees semantic control vectors (no reference image, masks,
example ID or seed). Train/reference landmarks are labels, not free inputs.
"""
from vardata import *
import torch
from torch import nn
from torch.nn import functional as F
from itertools import combinations

KEYS=['robot','bike','color','paint','light',*POSE_NAMES]
ANCHORS=['face','neck','hip','nearElbow','nearGrip','handlebar','nearKnee','nearFoot','frontAxle','rearAxle']
R=16
SIDE=2*R+2
def attr(r,k):
    return r['rabbit'] if k=='robot' and 'rabbit' in r else r[k]
def attrs(rows,m):
    return np.array([[m['vocab'][k].index(attr(r,k)) for k in KEYS] for r in rows])
def regressors(u,m):
    # Only pairs of categorical attributes, no latent ID for any particular row.
    values=[np.eye(len(m['vocab'][k]))[u[:,i]] for i,k in enumerate(KEYS) if k not in ['light','paint','color']]
    base=[np.ones((len(u),1)),*values]
    for i,j in combinations(range(len(values)),2):
        if (i,j)==(0,1):continue
        base.append((values[i][:,:,None]*values[j][:,None,:]).reshape(len(u),-1))
    return np.hstack(base)
def true_pts(rows):return np.array([[r['anchors'][k] for k in ANCHORS] for r in rows],np.float64)
def estimate(u,m,B):return np.rint(regressors(u,m)@B).astype(np.int32).reshape(-1,len(ANCHORS),2)
def describe(rows):
    m={'vocab':{k:sorted(set(attr(r,k) for r in rows)) for k in KEYS},'anchors':ANCHORS,'source':'train-only categorical factors and pairwise geometry regression'}
    u=attrs(rows,m)
    z=regressors(u,m)
    x=true_pts(rows)
    B=np.linalg.solve(z.T@z+.005*np.eye(z.shape[1]),z.T@x.reshape(len(z),-1))
    pts=estimate(u,m,B)
    m.update(regressionMAE=float(abs(pts-x).mean()),regressionMax=float(abs(pts-x).max()))
    return m,B,u,pts

class Ink(nn.Module):
    """A compact coordinate MLP predicting four 17-way categorical distributions."""
    def __init__(self,m):
        super().__init__()
        self.register_buffer('offset',torch.tensor(np.cumsum([0]+[len(m['vocab'][k]) for k in KEYS[:-1]]),dtype=torch.int32))
        self.register_buffer('anchors',torch.arange(len(ANCHORS),dtype=torch.int32)*SIDE**2)
        self.attr=nn.Embedding(sum(len(m['vocab'][k]) for k in KEYS),6)
        self.point=nn.Embedding(len(ANCHORS)*SIDE**2,8)
        self.position=nn.Embedding(96*64,16)
        # The vehicle prior is learned separately from the actor. This is
        # a trainable shared feature grid, not a code for a rendered frame.
        self.surface=nn.Embedding(len(m['vocab']['bike'])*6144,12)
        self.head=nn.Embedding(len(m['vocab']['robot'])*SIDE*SIDE,12)
        d=8*len(ANCHORS)+6*len(KEYS)+16+12+12+2*len(ANCHORS)+2
        self.layers=nn.Sequential(nn.Linear(d,192),nn.SiLU(),nn.Linear(192,192),nn.SiLU(),nn.Linear(192,192),
                                  nn.SiLU(),nn.Linear(192,128),nn.SiLU(),nn.Linear(128,68))
        for p in [self.attr,self.point,self.position,self.head,self.surface]:nn.init.normal_(p.weight,std=.28)
        self.register_buffer('grid',torch.tensor(np.stack(np.meshgrid(np.arange(96),np.arange(64)),2).reshape(-1,2),dtype=torch.int32))
    def forward(self,pos,pts,tags):
        xy=self.grid[pos]
        d=xy[:,None]-pts
        # Reserve one entry for all sites outside each joint's local neighbourhood.
        cell=(d+R).clamp(0,SIDE-1)
        addr=cell[:,:,1]*SIDE+cell[:,:,0]
        v=self.point(addr+self.anchors).flatten(1)
        ft=torch.cat([self.attr(tags+self.offset).flatten(1),self.position(pos),self.surface(tags[:,1]*6144+pos),
                      self.head(tags[:,0]*SIDE**2+addr[:,0]),v,(d.flatten(1).float()*.084).clamp_(-1.5,1.5),xy.float()/48.-1.],1)
        return self.layers(ft).view(-1,4,17)

def todevice(x,device):return torch.as_tensor(x,device=device,dtype=torch.int32)

class Outline:
    def __init__(self,d,device):
        self.device=device
        self.m=m=get(d/'actor.json')
        assert digest(d/'actor.npz')==m['checkpoint']
        net=Ink(m)
        with np.load(d/'actor.npz') as f:
            self.B=f['regression']
            net.load_state_dict({k:torch.tensor(f[k]) for k in net.state_dict()})
        self.net=net.to(device).eval()
        self.pos=torch.arange(6144,device=device,dtype=torch.int32)
    def annotate(self,rows):
        u=attrs(rows,self.m)
        pts=estimate(u,self.m,self.B)
        for r,p in zip(rows,pts):r.update(anchors=dict(zip(ANCHORS,p.tolist())))
    @torch.no_grad()
    def raw(self,rows):
        u=attrs(rows,self.m)
        pts=estimate(u,self.m,self.B)
        values=[]
        for k in range(0,len(rows),8):
            n=min(8,len(rows)-k)
            tags,p=[todevice(x[k:k+n],self.device).repeat_interleave(6144,0) for x in [u,pts]]
            logits=self.net(self.pos.repeat(n),p,tags)
            values.append(logits.view(n,64,96,2,2,17).transpose(2,3).reshape(n,128,192,17))
        return torch.cat(values)
    def paint(self,rows):
        logits=self.raw(rows)
        return logits[...,:16].softmax(-1),1.-logits.softmax(-1)[...,16:]

def train(d,rows,images,seed=33141,steps=10000,batch=32768,device='cuda',required=COLORS):
    start=time.monotonic()
    d.mkdir(exist_ok=True,parents=True)
    if (d/'actor.json').exists():
        m=get(d/'actor.json')
        assert m['labels']==hashrow(rows) and m['steps']==steps
        return
    torch.set_num_threads(1);torch.manual_seed(seed)
    torch.backends.cuda.matmul.allow_tf32=True
    m,B,u,q=describe(rows)
    assert set(m['vocab']['color']).issuperset(required)
    print('Rider training',len(rows),'pose prediction error',m['regressionMAE'],flush=True)
    model=Ink(m).to(device)
    xy=torch.as_tensor(np.array(images),dtype=torch.uint8,device=device)
    y=xy.reshape(-1,64,2,96,2).transpose(2,3).reshape(-1,6144,4)
    train_pos,train_cell=(y!=16).any(2).nonzero(as_tuple=True)
    a,p=[todevice(x,device) for x in (u,q)]
    opt=torch.optim.AdamW(model.parameters(),lr=.0035,weight_decay=.002,fused=True)
    schedule=torch.optim.lr_scheduler.CosineAnnealingLR(opt,steps,eta_min=.00022)
    hist=[]
    for n in range(1,steps+1):
        ui=torch.randint(len(rows),(batch//2,),device=device)
        cp=torch.randint(6144,(batch//2,),device=device)
        ix=torch.randint(len(train_pos),(batch//2,),device=device)
        i=torch.cat([ui,train_pos[ix]])
        pos=torch.cat([cp,train_cell[ix]])
        target=y[i,pos].long()
        opt.zero_grad(set_to_none=True)
        with torch.autocast('cuda',torch.bfloat16):
            pred=model(pos,p[i],a[i])
            err=F.cross_entropy(pred.flatten(0,1),target.flatten())
        err.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(),4.)
        opt.step();schedule.step()
        if n in [1,steps] or n%500==0:
            with torch.no_grad():
                sel=target<16
                hit=pred.argmax(-1)==target
                score={'n':n,'ce':float(err.detach()),'nonempty':float(hit[sel].float().mean()),'mix':float(hit.float().mean())}
                hist.append(score)
                print(score,round(time.monotonic()-start,1),'s',flush=True)
    np.savez_compressed(d/'actor.npz',regression=B,**{k:v.cpu().numpy() for k,v in model.state_dict().items()})
    m.update(count=len(rows),steps=steps,seed=seed,batch=batch,seconds=time.monotonic()-start,history=hist,
             checkpoint=digest(d/'actor.npz'),params=sum(x.numel() for x in model.parameters()),labels=hashrow(rows))
    put(d/'actor.json',m)

def random_riders(n,limited=False,holdpair=False,hare=False):
    """Evaluate pose controls whose indices 200..215 were withheld from fitting."""
    if hare:import varhare as api
    else:api=vc
    pairs=api.HELD_PAIRS if holdpair else (api.TRAIN_PAIRS if hare else choices(limited))
    rng=random.Random(2112)
    for i in range(n):
        r,b=pairs[i%len(pairs)]
        a=api.controls(dict(color=rng.choice(api.COLORS if hare else COLORS),paint=rng.randrange(4),light=rng.choice(LIGHT)),200+(i//len(pairs))%16,r,b)
        yield a
def compare(d,limited=False,holdpair=False,device='cuda',hare=False):
    if hare:import varhare as api
    else:api=vc
    lab=Outline(d,device)
    rows=list(random_riders((4 if holdpair else len(choices(limited)))*16,limited,holdpair,hare))
    ref=[];mask=[];truth=[]
    for r in rows:
        x,y,a=api.render(r,robot=attr(r,'robot'),bike=r['bike'])
        ref.append(x);mask.append(y);truth.append(dict(anchors=a))
    obs=np.stack(ref);ids=np.stack(mask)
    lab.annotate(rows)
    est=true_pts(rows)
    pred=torch.cat([lab.raw(rows[i:i+24]).argmax(-1).cpu() for i in range(0,len(rows),24)]).numpy().astype('u1')
    p=obs<16;q=pred<16
    def acc(ids):return float((obs[ids]==pred[ids]).mean())
    fingers=np.isin(ids,[vc.PARTS[k] for k in ('nearGrip','farGrip','nearHand','farHand')])
    visible=dict(whole=acc(...),opaque=acc(p),grip=acc(fingers),silhouetteIoU=float((p&q).sum()/(p|q).sum()),landmarkMAE=float(abs(est-true_pts(truth)).mean()))
    key=('hare-' if hare else '')+('newpair' if holdpair else 'newpose')
    print(key,visible,flush=True)
    put(d/(key+'.json'),dict(cases=len(rows),regressionAndField=visible,labels=hashrow(rows)))
    sheet=np.full((4*128,3*2*192),16,dtype='u1')
    for i,(x,y) in enumerate(zip(obs[:12],pred[:12])):
        v=i//3*128;u=i%3*384
        sheet[v:v+128,u:u+384]=np.hstack([x,y])
    Image.fromarray(np.vstack([PALETTE,[255,240,197]]).astype('u1')[sheet]).save(d/(key+'.png'))
def run(key,steps=10000):
    rows,x,_=open_mix(key)
    n=sum(r['subject']['source'] in ['varcast','varhare'] for r in rows)
    selected=[r['subject'] for r in rows[:n]]
    assert all(r['source'] in ['varcast','varhare'] for r in selected)
    d=DATA/key
    train(d,selected,x[:n],steps=steps)
    compare(d,get(d/'plan.json')['limited'])
    if not get(d/'plan.json')['limited']:compare(d,holdpair=True)
    if get(d/'plan.json').get('nhare'):
        compare(d,hare=True)
        compare(d,hare=True,holdpair=True)
    vc.close()

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('key')
    p.add_argument('--steps',type=int,default=10000)
    run(**vars(p.parse_args()))
