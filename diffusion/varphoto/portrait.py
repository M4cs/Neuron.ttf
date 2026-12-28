"""Limited-data portrait adaptation. Gaussian-only inference with ordinary VP.
Weights are offline teachers. Scalar landmarks disappear after dataset preparation.
"""
from candidates import *
ZONE=STORE/'portrait'
from varvista.model import HALF_PI
import layoutnet
import copy,datetime
PET=('cat','dog')
def save(path,data):
    part=path.with_suffix('.part')
    torch.save(data,part)
    os.replace(part,path)
def report(dst,**kw):
    with (dst/'train.jsonl').open('a',encoding='utf-8') as f:
        print(json.dumps(dict(time=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),**kw)),file=f)
    print(kw,flush=True)
def prepare(name,dest):
    d=ZONE/name
    marks=read(d/'inputs.json')
    x=np.load(d/'raw.npy')
    assert sha(x)==marks['sha'] and sha((ZONE/'order.json').read_bytes())==marks['order']
    original={r['record']:r for r in read(STORE/'pd12/focused/rows.json')}
    records=marks['inputs']
    assert len(x)==len(records) and len(set(r['source'] for r in records))==len(x)
    ids={};summary={}
    for i,(u,r) in enumerate(zip(x,records)):
        v=original[r['source']]
        assert sha(u)==r['hash'] and v['split']=='train' and v['group']==r['group'] and v['category']==r['category']
        if r['usable']:ids.setdefault(r['category'],[]).append(i)
    weights=[]
    for label in PET:
        group=[records[i]['group'] for i in ids[label]]
        m=np.unique(group,return_inverse=True)[1]
        w=np.bincount(m)[m]**(-.6)
        weights.append(w/w.sum())
        summary[label]=dict(n=len(m),groups=len(set(group)),maxWeight=float(weights[-1].max()))
    return torch.from_numpy(x).to('cuda').permute(0,3,1,2).float()/127.5-1,ids,weights,summary,sha((d/'inputs.json').read_bytes())
def plan(order,weights,a):
    rng=np.random.default_rng(a.seed)
    return np.concatenate([rng.choice(order[k],(a.steps,a.batch//2),replace=True,p=w)
                         for k,w in zip(PET,weights)],axis=1).astype('int64')
def enhance(x,coords,augment):
    b=len(x);f=torch.rand((14,b,1,1),device='cuda')*2-1
    u,v=coords
    raw=x
    # Reflection, zoom, tilt, shifted center, aspect, and slight local changes.
    k=augment
    sx=1+.145*k*f[0]
    sy=sx*(1+.065*k*f[1])
    twist=.16*f[2]*k
    u=u[None]*sx*f[3].sign();v=v[None]*sy
    xx=u*twist.cos()-v*twist.sin()/1.5+(.14*f[4]+.018*f[6]*v**2)*k
    yy=v*twist.cos()+u*twist.sin()*1.5+(.14*f[5]+.025*f[7]*u**2)*k
    # Keep original pixels in one eighth of examples and constrain shifts.
    z=F.grid_sample(x,torch.stack((xx,yy),3),padding_mode='reflection',align_corners=False)
    z=torch.where((f[8]<-.75)[:,None],raw,z)
    y=z.mean(1,keepdim=True)
    z=z+(z-y)*.16*f[9][:,None]*k
    z=z*(1+.12*f[10][:,None]*k)+.09*f[11][:,None]*k
    return z.clamp_(-1,1).contiguous(memory_format=torch.channels_last)
def monitor(model,run,step):
    seeds=[318,996,552,1052,729,4198,9273,5025]
    frames=[]
    for cfg in (1.0,1.75,2.6):
        frames.extend(varvista.draw(model,[k for k in PET for _ in seeds],seeds*2,steps=32,cfg=cfg).reshape(2,8,64,96,3))
    panels(frames,run/f'panel{step:05}.png',f'Offline Gaussian draws  /  step {step}  /  CFG 1, 1.75, 2.6',PET*3,8,2)
def train(a):
    configure();init(a.seed)
    torch.set_float32_matmul_precision('high')
    assert a.batch%2==0 and a.steps>=a.every and a.every>=100
    dst=ZONE/a.target
    assert dst.parent==ZONE and not (dst/'frozen.json').exists()
    dst.mkdir(exist_ok=True);credits(dst)
    shutil.copyfile(STORE/'pd12/focused/CREDITS.txt',dst/'COMMONS-CREDITS.txt')
    src=varvista.OUT/'refine'/a.teacher
    path=src/'teacher.pt';parent=sha(path.read_bytes())
    assert parent==read(src/'frozen.json')['teacher']
    model=varvista.load(path).train().requires_grad_(True)
    if a.position:model=layoutnet.extend(model).train().requires_grad_(True)
    ema=copy.deepcopy(model).eval().requires_grad_(False)
    batch=a.batch
    X,ids,weights,summary,digest=prepare(a.inputs,dst)
    schedule=plan(ids,weights,a)
    conf=dict(args=vars(a),inputs=digest,summary=summary,parent=parent,program=sha(Path(__file__).read_bytes()),
              stream=sha(schedule),method='class-only aligned training subset; no other classes replayed; auxiliary checkpoint')
    if (dst/'run.json').exists():assert conf==read(dst/'run.json')
    else:put(dst/'run.json',conf)
    print(summary,flush=True)
    stream=torch.as_tensor(schedule,device='cuda')
    y=torch.as_tensor([model.classes.index(k) for k in PET for j in range(batch//2)],device='cuda')
    labels=list(model.label.parameters());spatial=list(model.geometry.parameters()) if a.position else []
    base=[p for p in model.parameters() if all(p is not q for q in labels+spatial)]
    parts=[dict(params=base),dict(params=labels,weight_decay=.001)]
    if a.position:parts.append(dict(params=spatial,weight_decay=.001))
    opt=torch.optim.AdamW(parts,
                          lr=a.lr,weight_decay=.012,betas=(.9,.99),fused=True)
    coords=torch.meshgrid((torch.arange(64,device='cuda')+.5)/32-1,(torch.arange(96,device='cuda')+.5)/48-1,indexing='ij')[::-1]
    prev=0;old=0
    if (dst/'resume.pt').exists():
        last=torch.load(dst/'resume.pt',map_location='cpu',weights_only=True)
        ema.load_state_dict(last['ema']);model.load_state_dict(last['net'])
        opt.load_state_dict(last['opt']);torch.cuda.set_rng_state(last['rng'])
        prev=last['step'];old=last['elapsed'];del last
    begin=time.monotonic();cost=[]
    if prev==0:monitor(ema,dst,0)
    for step in range(prev+1,a.steps+1):
        at=step/a.steps
        lr=a.lr*min(1,.18+step/180)*(.13+.87*math.cos(at*HALF_PI)**2)
        opt.param_groups[0]['lr']=lr;opt.param_groups[1]['lr']=lr*3
        if a.position:opt.param_groups[2]['lr']=a.position*lr
        clean=enhance(X.index_select(0,stream[step-1]),coords,a.aug)
        drop=torch.rand(batch,device='cuda')<.10
        l=y.masked_fill(drop,model.null)
        t=(torch.rand(batch,device='cuda')+torch.randperm(batch,device='cuda'))/batch
        th=t[:,None,None,None]*HALF_PI
        w1=th.cos();w2=th.sin()
        e=torch.randn_like(clean)
        noisy=clean*w1+e*w2
        target=e*w1-clean*w2
        opt.zero_grad(set_to_none=True)
        with torch.autocast('cuda',dtype=torch.bfloat16):
            est=model(noisy,t,l)
        err=(est-target)
        main=err.square().mean((1,2,3))
        # A coarse velocity constraint is measured in RGB space, independent
        # of any text classifier. It favors shape over high frequency noise.
        geom=F.avg_pool2d(err,4).square().mean((1,2,3))*w2.flatten()**2
        loss=(main+geom*a.coarse).mean()
        loss.backward()
        norm=torch.nn.utils.clip_grad_norm_(model.parameters(),1.,foreach=True)
        opt.step()
        with torch.no_grad():
            torch._foreach_lerp_(list(ema.parameters()),list(model.parameters()),max(.005,3/(step+10)))
        cost.append(torch.stack((main.detach().mean(),geom.detach().mean(),norm.detach())))
        if step%100==0 or step==a.steps:
            u,g,r=torch.stack(cost).mean(0).tolist()
            assert math.isfinite(r);cost=[]
            report(dst,step=step,elapsed=round(old+time.monotonic()-begin,2),velocity=u,geometry=g,grad=r,lr=lr)
        if step%a.every==0 or step==a.steps or step==300:
            snap=dict(classes=model.classes,width=model.width,attributes=model.attributes,step=step,parent=parent,
                      elapsed=old+time.monotonic()-begin,ema=ema.state_dict())
            save(dst/f'ema-{step:05}.pt',snap)
            save(dst/'resume.pt',dict(snap,net=model.state_dict(),opt=opt.state_dict(),rng=torch.cuda.get_rng_state()))
            monitor(ema,dst,step)
    hashval=sha((dst/f'ema-{a.steps:05}.pt').read_bytes())
    sec=round(old+time.monotonic()-begin,2)
    put(dst/'frozen.json',dict(**conf,checkpoint=hashval,seconds=sec))
    print('done',a.steps,hashval,sec,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('inputs');p.add_argument('target')
    p.add_argument('--teacher',default='focus1',choices=['focus1','control1'])
    p.add_argument('--steps',type=int,default=4200);p.add_argument('--every',type=int,default=700)
    p.add_argument('--batch',type=int,default=32);p.add_argument('--seed',type=int,default=782267)
    p.add_argument('--lr',type=float,default=.000056);p.add_argument('--aug',type=float,default=1.0)
    p.add_argument('--coarse',type=float,default=.25)
    p.add_argument('--position',type=float,default=0.,help='learning rate multiplier for coarse maps, default disabled')
    train(p.parse_args())
