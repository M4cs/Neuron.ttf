"""Fit a stochastic landscape teacher. The posterior is for train-only calibration.
Runtime banks use a fresh draw, a split-safe layout category and the semantic controls.
"""
from vardata import *
import skyvae, torch
from torch import nn
import torch.nn.functional as F
SETTINGS=sorted(vw.DESIGNS)
LIGHTS=LIGHT+['dawn']
ANGLES=['profile','low side','high side']
def surface(action):
    if action in ('fishing','reading'):return 0
    if action in ('driving','riding'):return 1
    if action=='flying':return 2
    return 3

def features(row):
    place=SETTINGS.index(row['setting'])
    form=vw.DESIGNS[row['setting']]['train'].index(row['design'])
    # Categorical design and surface labels are known before the image is drawn.
    return [place,form+5*place,LIGHTS.index(row['light']),surface(row['action']),ANGLES.index(row.get('view','profile'))]
def values(row):return [row[k] for k in ('sunX','sunY','radius','horizon','floor','cx')]
def labels(rows,device):
    a=torch.as_tensor([features(r) for r in rows],device=device,dtype=torch.long)
    b=torch.as_tensor([values(r) for r in rows],device=device,dtype=torch.float32)
    return a,b
class Horizon(skyvae.Teacher):
    def __init__(self):
        super().__init__()
        self.embed=nn.ModuleList([nn.Embedding(n,d) for n,d in [(8,12),(40,28),(4,12),(4,12),(3,8)]])
        self.cond=nn.Sequential(nn.Linear(78,160),nn.SiLU(),nn.Linear(160,96),nn.SiLU())
        self.cent.copy_(torch.tensor([[47,15,6,35,51,51]]))
        self.scale.copy_(torch.tensor([[28,7,2,5,9,11]]))
def model(d,device):
    m=get(d/'sky.json')
    assert digest(d/'sky.npz')==m['checkpoint']
    net=Horizon()
    with np.load(d/'sky.npz') as a:net.load_state_dict({k:torch.as_tensor(a[k]) for k in a})
    return net.eval().to(device)
def style(rows,device):
    s=np.stack([np.random.default_rng(int(r['style'])).standard_normal((6,8,12)).astype('float32') for r in rows])
    return torch.as_tensor(s,device=device)
def paint(net,rows,device,posterior=None):
    u,v=labels(rows,device)
    c=net.features(u,v)
    h=style(rows,device)*.90 if posterior is None else net.encode(posterior,c)[0]
    return net.decode(c,v,h).permute(0,2,3,1).softmax(-1)
def fresh_world(w,i,limited=False):
    # Generate novel conditions without reading a paired image or its encoding.
    z=w.copy()
    v=vw.DESIGNS[w['setting']]['train']
    if limited:v=v[:2]
    z.update(design=v[i%len(v)],style=int(np.random.default_rng(467320+i).integers(0,2**31)))
    return z
@torch.no_grad()
def proof(net,d,device,limited=False):
    src=worlds()
    us=[]
    for s in ['mountains','pine lake','city','cherry grove','canal','sea cliffs','cherry pond','harbor']:
        for i in range(5):
            surf='riding' if s in ROADS else 'fishing'
            w=src[s,surf,'profile','sunset']
            w=dict(w,sunX=(18 if i%2==0 else 77),sunY=15,horizon=[32,35,36,34,38][i])
            us.append(fresh_world(w,i,limited))
    a=paint(net,us,device).argmax(-1).cpu().numpy()
    im=PALETTE[a.reshape(8,5,128,192).transpose(0,2,1,3).reshape(-1,960)]
    Image.fromarray(im).save(d/'sky.png')

def train(key,steps=7500,batch=32,device='cuda',seed=9146,beta=.00029):
    d=DATA/key
    if (d/'sky.json').is_file():
        assert get(d/'sky.json')['updates']==steps and get(d/'sky.json')['training']==digest(d/'record.json')
        return
    source,_,data=open_mix(key)
    rows=[x['world'] for x in source]
    t=time.monotonic()
    torch.set_num_threads(1);torch.manual_seed(seed)
    torch.backends.cuda.matmul.allow_tf32=True
    torch.backends.cudnn.allow_tf32=True
    net=Horizon().to(device,memory_format=torch.channels_last)
    u,v=labels(rows,device)
    x=torch.tensor(np.asarray(data),device=device,dtype=torch.uint8)
    opt=torch.optim.AdamW(net.parameters(),lr=.0024,weight_decay=.004,fused=True)
    sched=torch.optim.lr_scheduler.CosineAnnealingLR(opt,steps,eta_min=.00017)
    test=np.random.default_rng(20144).choice(len(rows),96,replace=False)
    fixed=torch.randn(len(test),6,8,12,device=device)
    hist=[]
    for i in range(1,steps+1):
        ix=torch.randint(len(rows),(batch,),device=device)
        opt.zero_grad(set_to_none=True)
        y=x[ix]
        with torch.autocast('cuda',torch.bfloat16):
            c=net.features(u[ix],v[ix])
            mu,lv=net.encode(y,c)
            z=mu+torch.exp(.5*lv)*torch.randn_like(mu)
            kl=.5*(mu.square()+lv.exp()-1.-lv).sum()/len(ix)
            logits=net.decode(c,v[ix],z)
            ce=F.cross_entropy(logits,y.long())
            loss=ce+beta*(.3+.7*min(1,i/(.4*steps)))*kl
        loss.backward()
        nn.utils.clip_grad_norm_(net.parameters(),3)
        opt.step();sched.step()
        if i==1 or i%500==0 or i==steps:
            with torch.no_grad(),torch.autocast('cuda',torch.bfloat16):
                su,sv=u[test],v[test]
                c=net.features(su,sv)
                mu,lv=net.encode(x[test],c)
                re=net.decode(c,sv,mu).argmax(1)
                pr=net.decode(c,sv,fixed*.9).argmax(1)
                m=dict(step=i,ce=float(ce.detach()),kl=float(kl.detach()),trainRecon=float((re==x[test]).float().mean()),
                       refEdge=float(skyvae.edge(x[test])),priorEdge=float(skyvae.edge(pr)))
                hist.append(m)
                print(m,round(time.monotonic()-t,1),'s',flush=True)
    np.savez_compressed(d/'sky.npz',**skyvae.parameters(net))
    put(d/'sky.json',dict(updates=steps,batch=batch,seed=seed,beta=beta,training=digest(d/'record.json'),
        params=sum(p.numel() for p in net.parameters()),checkpoint=digest(d/'sky.npz'),train=len(rows),history=hist,
        seconds=time.monotonic()-t,torch=str(torch.__version__)))
    net=model(d,device)
    proof(net,d,device,get(d/'plan.json')['limited'])
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('key')
    p.add_argument('--steps',type=int,default=7500)
    train(**vars(p.parse_args()))
