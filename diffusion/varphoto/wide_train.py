"""Shared photographic v-prediction teacher fitted offline. A native student is a separate compiler step."""
from wide_filter import *
from wide_prompts import describe, HUES, SCENES
import argparse,copy,time
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'varvista'))
import model as m
from train import optimizer,setup_batch,augment,gpu,event,save,utc
from model import torch,F,HALF_PI
PARENT=STORE/'vista/refine/control1/teacher.pt'
BASE_SHA='efd6e9afe7b0d14d23501990e4211df2521e2bf6e27eeb26decf622467b4907f'
def prepare(a):
    d=WIDE/a.data
    cfg=g.read(d/'index.json')
    x=np.load(d/'train.npy')
    rows=g.read(d/'train.json')
    assert g.sha((d/'train.json').read_bytes())==cfg['hashes']['train.json']
    assert hashlib.sha256(x).hexdigest()==cfg['trainSHA'] and all(r['split']=='train' for r in rows)
    assert len(rows)==len(x)==cfg['train'] and tuple(cfg['classes'][:len(ORIGINAL)])==ORIGINAL
    lab=cfg['classes']
    y=np.array([lab.index(r['category']) for r in rows])
    augs,excluded,combos=describe(rows)
    keep=np.ones(len(rows),bool);keep[excluded]=False
    assert keep[:cfg['base']].all()
    tint=np.array([HUES.index(h)+1 if h else 0 for h,s in augs])
    scene=np.array([SCENES.index(s)+1 if s else 0 for h,s in augs])
    w=np.zeros(len(rows),'f8')
    support=[];counts=[]
    for j in range(len(lab)):
        ids=np.flatnonzero((y==j)&keep)
        counts.append(len(ids))
        groups=np.array([rows[i]['group'] for i in ids])
        _,inverse,n=np.unique(groups,return_inverse=True,return_counts=True)
        support.append(float(np.minimum(n,4).sum()))
        weight=np.array([rows[i]['weight'] for i in ids])*n[inverse]**-.65
        assert len(ids)>=10 and weight.min()>0,j
        w[ids]=weight/weight.sum()*min(1,max(.40,(support[-1]/105)**.52))
    rng=np.random.default_rng(a.seed)
    def batches(lo,hi,n):
        prob=w*((y>=lo)&(y<hi));prob/=prob.sum()
        return rng.choice(len(y),size=(a.steps,n),p=prob)
    old=len(ORIGINAL)
    plan=np.concatenate((batches(0,old,a.prior),batches(old,len(lab),a.batch-a.prior)),axis=1)
    assert keep[plan].all()
    summary=dict(used=len(np.unique(plan)),eligible=int(keep.sum()),counts=dict(zip(lab,counts)),extraHoldout=excluded,
                 unseenCaptionPairs=combos,stream=hashlib.sha256(plan).hexdigest(),source=g.sha((d/'index.json').read_bytes()),
                 conditional=dict(hue=int(((tint>0)&keep).sum()),setting=int(((scene>0)&keep).sum())))
    def aslong(z):return torch.as_tensor(z,dtype=torch.long,device='cuda')
    return (torch.as_tensor(x,device='cuda').permute(0,3,1,2),aslong(y),aslong(tint),aslong(scene),aslong(plan)),summary,lab
def expand(labels,seed,plain=False):
    assert g.sha(PARENT.read_bytes())==BASE_SHA
    prior=m.load(PARENT,device='cpu')
    assert not prior.attributes and prior.classes==ORIGINAL
    new=m.Net(prior.width,labels,{} if plain else {'view':HUES,'setting':SCENES})
    old=prior.state_dict()
    emb=old['label.weight'];mu=emb[:-1].mean(0);scale=emb[:-1].std(0).clamp(.12,1.6)
    # Original labels and null token are exact copies. All new labels start independently.
    weights=[*emb[:-1]]
    for k in labels[len(ORIGINAL):]:
        sid=int(g.sha((k+'-wide-'+str(seed)).encode())[:15],16)
        z=torch.randn(mu.shape,generator=torch.Generator().manual_seed(sid))
        weights.append(mu+.85*z*scale)
    old['label.weight']=torch.stack(weights+[emb[-1]])
    old.update({k:v for k,v in new.state_dict().items() if k.startswith('effects.')})
    new.load_state_dict(old)
    go=lambda t:t.to(device='cuda',memory_format=torch.channels_last)
    return go(new).requires_grad_(True).train(),go(prior)
def update(a,net,old,ema,opt,data,k,coords,lr):
    frames,y,col,scene,stream=data
    idx=stream[k-1]
    x=frames.index_select(0,idx).float().div_(127.5).sub_(1.)
    x=augment(x,coords)
    keep=torch.rand(a.batch,device='cuda')>=.125
    lab=y[idx].masked_fill(~keep,net.null)
    controls={}
    if not a.plain:
        for name,cond in [('view',col),('setting',scene)]:
            ok=keep&(torch.rand(a.batch,device='cuda')>=.26)
            controls[name]=torch.where(ok,cond[idx],0)
    t=(torch.rand(a.batch,device='cuda')+torch.randperm(a.batch,device='cuda'))/a.batch
    q=t[:,None,None,None]*HALF_PI
    c=q.cos();s=q.sin()
    e=torch.randn_like(x)
    xt=x*c+e*s
    v=e*c-x*s
    b=a.prior
    opt.param_groups[0]['lr']=lr
    opt.param_groups[1]['lr']=lr*4.
    opt.zero_grad(set_to_none=True)
    with torch.no_grad(),torch.autocast('cuda',dtype=torch.bfloat16):
        anchor=old(xt[:b],t[:b],lab[:b].masked_fill(~keep[:b],old.null))
    with torch.autocast('cuda',dtype=torch.bfloat16):
        pred=net(xt,t,lab,controls)
    err=pred-v
    basic=err.square().mean((1,2,3))
    coarse=F.avg_pool2d(err,4).square().mean((1,2,3))*s.flatten().square()
    dist=(pred[:b]-anchor).square().mean((1,2,3))
    loss=basic.mean()+a.geometry*coarse.mean()+((dist-basic[:b])*a.anchor*keep[:b]).sum()/a.batch
    loss.backward()
    norm=torch.nn.utils.clip_grad_norm_(net.parameters(),1.,foreach=True)
    opt.step()
    with torch.no_grad():
        torch._foreach_lerp_(list(ema.parameters()),list(net.parameters()),max(.0018,4/(k+16)))
        return torch.stack([basic[:b].mean(),basic[b:].mean(),coarse.mean(),dist.mean(),norm])
def train(a):
    assert a.until<=a.steps and a.batch>=16 and 4<=a.prior<a.batch
    assert all(re.fullmatch('[a-z0-9-]+',k) for k in (a.run,a.data))
    run=WIDE/a.run
    assert run.resolve()==run and not (run/'frozen.json').exists() and shutil.disk_usage(WIDE).free>7*2**30
    gpu();torch.manual_seed(a.seed)
    data,inputs,labels=prepare(a)
    print('classes',len(labels),'train',inputs['used'],'of',inputs['eligible'],'held combinations',inputs['unseenCaptionPairs'],flush=True)
    net,prior=expand(labels,a.seed,a.plain)
    target=copy.deepcopy(net).eval().requires_grad_(False)
    opt=optimizer(net,a)
    coords=setup_batch(a)
    settings={k:v for k,v in vars(a).items() if k not in ['until']}
    note=dict(settings=settings,inputs=inputs,labels=labels,parent=BASE_SHA,source={name:g.sha(Path(__file__).with_name(name+'.py').read_bytes()) for name in ('wide_train','wide_prompts')},
        torch=str(torch.__version__),gpu=torch.cuda.get_device_name(),params=sum(t.numel()for t in net.parameters()))
    run.mkdir(exist_ok=True)
    first=0;previous=0
    if (run/'run.json').exists():
        assert note==g.read(run/'run.json')
        ck=torch.load(run/'resume.pt',weights_only=True,map_location='cpu')
        first=ck['step'];previous=ck['elapsed']
        assert first<a.until and ck['input']==inputs['stream']
        net.load_state_dict(ck['net']);target.load_state_dict(ck['ema'])
        opt.load_state_dict(ck['opt']);torch.cuda.set_rng_state(ck['rng'])
    else:
        assert not list(run.iterdir())
        g.put(run/'run.json',note)
    start=time.monotonic()
    def elapsed():return previous+time.monotonic()-start
    def checkpoint(k):
        snap=dict(classes=target.classes,width=target.width,attributes=target.attributes,step=k,parent=BASE_SHA,
                  input=inputs['stream'],elapsed=elapsed(),ema=target.state_dict())
        save(run/f'ema-{k:05d}.pt',snap)
        save(run/'resume.pt',dict(snap,net=net.state_dict(),opt=opt.state_dict(),rng=torch.cuda.get_rng_state()))
    if not first:checkpoint(0)
    batch=[]
    for k in range(first+1,a.until+1):
        rate=a.lr*min(1,.10+k/500)*(.15+.425*(1+math.cos(math.pi*k/a.steps)))
        batch.append(update(a,net,prior,target,opt,data,k,coords,rate))
        savepoint=k%2000==0 or k in (500,a.until)
        if k%100==0 or savepoint or k==first+1:
            z=torch.stack(batch).mean(0).tolist();batch=[]
            assert all(math.isfinite(v) for v in z)
            event(run,step=k,elapsed=round(elapsed(),2),orig=z[0],added=z[1],geom=z[2],anchor=z[3],grad=z[4],lr=rate,
                  peakMiB=int(torch.cuda.max_memory_reserved()/2**20))
        if savepoint:checkpoint(k)
    done=dict(step=a.until,elapsed=round(elapsed(),3),checkpoint=g.sha((run/f'ema-{a.until:05d}.pt').read_bytes()),run=g.sha((run/'run.json').read_bytes()))
    g.put(run/('frozen.json' if a.until==a.steps else f'pause-{a.until:05d}.json'),done)
    print(done)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('data');p.add_argument('run')
    p.add_argument('--steps',type=int,default=24000)
    p.add_argument('--until',type=int,default=4000)
    p.add_argument('--batch',type=int,default=40)
    p.add_argument('--prior',type=int,default=11)
    p.add_argument('--seed',type=int,default=868124)
    p.add_argument('--lr',type=float,default=.000142)
    p.add_argument('--geometry',type=float,default=.33)
    p.add_argument('--anchor',type=float,default=.42)
    p.add_argument('--plain',action='store_true')
    train(p.parse_args())
