"""Fit a shared spatial VAE for seven additional environments.
Learn low dimensional camera/light distributions from training sources alone.
The model can be sampled without the image encoder, reference image or test layout.
"""
from varsky import *
import wonderworld as ww
DIR=DATA/'places'
TOPO=['planet','sun','moon','sunbeam','moon','sun','beacon']
SIDE=['planet','gate','tower','arch','satellite','cabin','boat']
def cues(row):
    f=row['features'];w=row['world']
    u=f.get(TOPO[w],[148,34,14])
    x,y=u[:2];r=u[2] if len(u)==3 else 13
    v=f.get(SIDE[w],[136,72])
    return np.array([x/2,y/2,r/2,row['horizon'] or 35,row['floor'],v[0]/2],dtype='f')
def tags(rows):
    return [[r['world'],r['world']*4+r['layout'],r['world']*3+r['tone'],int(r['prop'])] for r in rows]
def encode(rows,device):
    a=torch.tensor(tags(rows),device=device,dtype=torch.long)
    v=torch.tensor(np.stack([r['geo'] for r in rows]),device=device,dtype=torch.float)
    return a,v
class Places(skyvae.Teacher):
    def __init__(self):
        super().__init__()
        self.embed=nn.ModuleList([nn.Embedding(n,d) for n,d in [(7,16),(28,32),(21,20),(2,8)]])
        self.cond=nn.Sequential(nn.Linear(82,160),nn.SiLU(),nn.Linear(160,96),nn.SiLU())
        self.cent.copy_(torch.tensor([[47,15,6,39,53,51]]));self.scale.copy_(torch.tensor([[26,9,2,6,7,26]]))
def read(d=DIR,device='cuda'):
    doc=get(d/'sky.json');assert doc['checkpoint']==digest(d/'sky.npz')
    net=Places()
    with np.load(d/'sky.npz') as a:net.load_state_dict({k:torch.as_tensor(a[k]) for k in a})
    return net.to(device).eval()
def control(w,j,t,prop,style,plan):
    p=plan[f'{w}/{j}/{int(prop)}']
    # Novel draw from a diagonal regularized training distribution. Limit
    # excursions to 1.2 standard deviations to avoid erasing the subject.
    rng=np.random.default_rng(int(style)^412781)
    geo=np.asarray(p[0])+np.asarray(p[1])*rng.standard_normal(6).clip(-1.2,1.2)*.64
    return dict(world=w,layout=j,tone=t,prop=prop,geo=geo.tolist(),style=style)
@torch.no_grad()
def draw(net,rows,device='cuda'):
    u,v=encode(rows,device)
    c=net.features(u,v)
    return net.decode(c,v,style(rows,device)*.82).permute(0,2,3,1).softmax(-1)
@torch.no_grad()
def examples(net,plan,d,device,name):
    demo=[control(w,j,j%3,True,820797+65*w+j,plan) for w in range(7) for j in range(4)]
    a=draw(net,demo,device).argmax(-1).cpu().numpy()
    im=PALETTE[a.reshape(7,4,128,192).transpose(0,2,1,3).reshape(-1,768)]
    Image.fromarray(im).save(d/(name+'.png'))
def train(steps=6500,batch=32,device='cuda',seed=17912,beta=.00028):
    d=DIR;d.mkdir(parents=True,exist_ok=True)
    if (d/'sky.json').exists():read();return
    torch.set_num_threads(1);torch.manual_seed(seed)
    torch.backends.cuda.matmul.allow_tf32=True;torch.backends.cudnn.allow_tf32=True
    rows,data=ww.load('train')
    assert len(rows)==2688 and np.array_equal(ww.PALETTE,PALETTE)
    groups={}
    for r in rows:
        assert r['layout']<4 and r['split']=='train'
        r['geo']=v=cues(r)
        groups.setdefault('/'.join(map(str,(r['world'],r['layout'],int(r['prop'])))),[]).append(v)
    plan={k:[np.mean(x,0).tolist(),np.std(x,0).tolist()] for k,x in groups.items()}
    put(d/'poses.json',plan)
    put(d/'record.json',dict(ids=[r['id'] for r in rows],source=sha256(data.tobytes()).hexdigest(),poses=digest(d/'poses.json')))
    net=Places().to(device,memory_format=torch.channels_last)
    u,v=encode(rows,device);x=torch.tensor(data,device=device,dtype=torch.uint8)
    opt=torch.optim.AdamW(net.parameters(),lr=.0026,weight_decay=.003,fused=True)
    sched=torch.optim.lr_scheduler.CosineAnnealingLR(opt,steps,eta_min=.00018)
    test=np.random.default_rng(20144).choice(len(rows),96,replace=False)
    fixed=torch.randn(len(test),6,8,12,device=device)
    hist=[];t=time.monotonic()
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
            loss=ce+beta*(.35+.65*min(1,i/(.40*steps)))*kl
        loss.backward()
        nn.utils.clip_grad_norm_(net.parameters(),3)
        opt.step();sched.step()
        if i==1 or i%500==0 or i==steps:
            with torch.no_grad(),torch.autocast('cuda',torch.bfloat16):
                su,sv=u[test],v[test]
                c=net.features(su,sv)
                mu,lv=net.encode(x[test],c)
                re=net.decode(c,sv,mu).argmax(1)
                pr=net.decode(c,sv,fixed*.82).argmax(1)
                m=dict(step=i,ce=float(ce.detach()),kl=float(kl.detach()),trainRecon=float((re==x[test]).float().mean()),
                       refEdge=float(skyvae.edge(x[test])),priorEdge=float(skyvae.edge(pr)))
                hist.append(m)
                print(m,round(time.monotonic()-t,1),'s',flush=True)
            if i%2000==0:examples(net,plan,d,device,'preview')
    np.savez_compressed(d/'sky.npz',**skyvae.parameters(net))
    put(d/'sky.json',dict(updates=steps,batch=batch,seed=seed,beta=beta,training=digest(d/'record.json'),
        params=sum(p.numel() for p in net.parameters()),checkpoint=digest(d/'sky.npz'),train=len(rows),history=hist,
        seconds=time.monotonic()-t,torch=str(torch.__version__)))
    examples(read(d,device),plan,d,device,'sky')
if __name__=='__main__':train()
