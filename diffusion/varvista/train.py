"""Private transfer from Petals. --smoke loads only the original flower training split."""
from model import *
from data import dump,read,sha,prepare
import argparse,copy,time,datetime

def save(p,o):
    f=p.with_suffix(p.suffix+'.tmp')
    torch.save(o,f)
    os.replace(f,p)
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
def gpu():
    torch.set_num_threads(1)
    torch.cuda.set_per_process_memory_fraction((8.8*1024**3)/torch.cuda.get_device_properties(0).total_memory)
    torch.backends.cudnn.allow_tf32=True
    torch.backends.cuda.matmul.allow_tf32=True
def event(run,**values):
    with (run/'train.jsonl').open('a',encoding='utf8') as f:
        print(json.dumps(dict(utc=utc(),**values)),file=f)
    if values.get('step',-1)%1000==0 or values.get('event'):print(values,flush=True)

def augment(x,coords):
    b=x.shape[0]
    f=torch.rand(8,b,1,1,device=x.device)*2-1
    # Modest viewpoint changes. Distinct acquisition sources have the same augmentation distribution.
    scale=.92+.08*f[0]
    r=.105*f[1]
    shift=.95*(1-scale)
    u,v=coords
    xx=u*scale*torch.sign(f[2]);yy=v*scale
    co,si=r.cos(),r.sin()
    grid=torch.stack([xx*co-yy*si/1.5+shift*f[3],yy*co+xx*si*1.5+shift*f[4]],3)
    q=F.grid_sample(x,grid,padding_mode='reflection',align_corners=False)
    z=torch.where((f[6]<-.5)[:,None],x,q)
    return (z*(1+.07*f[5][:,None])+.055*f[7][:,None]).clamp_(-1,1)

def panel(ema,run,step):
    ids=[];seeds=[];guidance=[];samples=[]
    for g in (1.,1.7,2.5):
        labels=[i for i in range(len(ema.classes)) for _ in range(3)]
        s=[41,903,18910]*len(ema.classes)
        for j in range(0,len(labels),24):
            samples.append(draw(ema,labels[j:j+24],s[j:j+24],steps=32,cfg=g))
        ids+=labels;seeds+=s;guidance+=[g]*len(labels)
    name=run/f'panel-{step:06d}.npz'
    with name.with_suffix('.tmp').open('wb') as f:
        np.savez(f,pix=np.concatenate(samples),labels=ids,seeds=seeds,guidance=guidance,steps=32,classes=ema.classes)
    os.replace(name.with_suffix('.tmp'),name)

def snapshot(net,step,elapsed):
    return dict(classes=net.classes,width=net.width,attributes=net.attributes,step=step,elapsed=elapsed,
                parentSha=PARENT_SHA256,ema=net.state_dict())

@torch.no_grad()
def preservation(model,old):
    # Check actual source class names and null before fitting, including deliberately permuted labels.
    labels=list(old.classes)+[old.null]
    mapped=list(old.classes)+[model.null]
    seeds=[41,903,5173,18910,37,17]
    direct=draw(old,labels,seeds,steps=5,cfg=1.7)
    new=draw(model,mapped,seeds,steps=5,cfg=1.7)
    assert np.array_equal(direct,new)
    assert torch.equal(model.label.weight[model.null],old.label.weight[old.null])
    return dict(oldAndNullIdentical=True,sha256=sha(new),promptCount=len(labels))

def smoke(a):
    """Tiny disposable run. No Commons photos, no test photos, no persistent weights."""
    run=OUT/'smoke'
    run.mkdir(parents=True,exist_ok=True)
    gpu();torch.manual_seed(a.seed)
    extra=('class-a','class-b','class-c')
    frames,names,plan,base,classes,meta=prepare(run,steps=3,batch=a.batch,seed=a.seed,flower_only=True,smoke_labels=extra)
    assert base==a.batch and all(k<5 for k in names[plan].flatten().tolist())
    assert 'commons' not in meta
    # Validate the exact 2x2 integer sum on one approved training sample.
    ref=np.load(FLOWERS/'pixels.npy',mmap_mode='r')[meta['flowers']['trainIds'][0]]
    truth=ref.reshape(64,2,96,2,3).sum(axis=(1,3),dtype=np.int16)
    assert np.array_equal(truth,frames[0].permute(1,2,0).cpu().numpy())
    permuted,old=from_petals(classes[::-1],{'view':['wide','close']},seed=a.seed)
    first=preservation(permuted,old)
    del permuted,old
    net,teacher=from_petals(classes,seed=a.seed)
    first2=preservation(net,teacher)
    assert first==first2
    opt=optimizer(net,a)
    ema=copy.deepcopy(net).requires_grad_(False).eval()
    fixed=teacher.label.weight.clone()
    args=setup_batch(a)
    stats=[]
    for idx in plan:
        _,loss,gn,dist=update(a,net,teacher,ema,opt,frames,names,idx,base,args,1.e-5,.1)
        stats.append([float(x) for x in [loss,gn,dist]])
    assert np.isfinite(stats).all() and torch.equal(fixed,teacher.label.weight)
    assert sha((PETALS/'teacher.pt').read_bytes())==PARENT_SHA256
    status=dict(retention=first,baseHash=PARENT_SHA256,trainHash=meta['flowers']['trainHash'],
                classes=classes,smokeBatches=3,batch=a.batch,peakMiB=torch.cuda.max_memory_reserved()/2**20,
                allGradFinite=True,lossGradAndAnchor=stats,allTrainFlower=True,heldImagesLoaded=0,newPhotosLoaded=0)
    dump(run/'checks.json',status)
    print(status)

def optimizer(net,a):
    embeddings=list(net.label.parameters())+list(net.effects.parameters())
    skip=set(map(id,embeddings))
    rest=[p for p in net.parameters() if id(p) not in skip]
    return torch.optim.AdamW([dict(params=rest),dict(params=embeddings,weight_decay=.002)],
                 lr=a.lr,weight_decay=.015,betas=(.9,.99),fused=True)
def setup_batch(a):
    coords=torch.meshgrid((torch.arange(64,device='cuda')+.5)/32-1,(torch.arange(96,device='cuda')+.5)/48-1,indexing='ij')[::-1]
    return coords

def update(a,net,teacher,ema,opt,frames,names,idx,base,coords,lr,ema_weight):
    B=len(idx)
    clean=frames.index_select(0,idx).float().div_(510.).sub_(1.)
    clean=augment(clean,coords)
    labels=names[idx].masked_fill(torch.rand(B,device='cuda')<.14,net.null)
    # Flower samples occupy the first slots. Scramble the time strata across both sources.
    t=(torch.rand(B,device='cuda')+torch.randperm(B,device='cuda'))/B
    th=t[:,None,None,None]*HALF_PI
    alpha=th.cos();sigma=th.sin()
    eps=torch.randn_like(clean)
    noisy=clean*alpha+eps*sigma
    target=alpha*eps-sigma*clean
    opt.param_groups[0]['lr']=lr
    opt.param_groups[1]['lr']=lr*3
    opt.zero_grad(set_to_none=True)
    teacher_ids=labels[:base].masked_fill(labels[:base]==net.null,teacher.null)
    with torch.no_grad(),torch.autocast('cuda',dtype=torch.bfloat16):
        prior=teacher(noisy[:base],t[:base],teacher_ids)
    with torch.autocast('cuda',dtype=torch.bfloat16):
        pred=net(noisy,t,labels)
    original=(pred-target).square().mean((1,2,3))
    anchor=(pred[:base]-prior).square().mean((1,2,3))
    # Preserve conditional flower predictions. The null branch must learn the new marginal.
    keep=(teacher_ids!=teacher.null).float()*a.anchor
    loss=original.mean()+((anchor-original[:base])*keep).sum()/B
    loss.backward()
    norm=torch.nn.utils.clip_grad_norm_(net.parameters(),1.,foreach=True)
    opt.step()
    with torch.no_grad():torch._foreach_lerp_(list(ema.parameters()),list(net.parameters()),ema_weight)
    return loss.detach(),original.detach().mean(),norm.detach(),(anchor.detach()*keep).sum()/keep.sum().clamp(min=.001)
def fit(a):
    run=OUT
    if run.drive.upper()!='E:':raise RuntimeError('Research drive unavailable')
    if (run/'frozen.json').exists():raise RuntimeError('Frozen output already exists')
    if not a.resume and any((run/f).exists() for f in ('teacher.pt','resume.pt','train.jsonl')):
        raise RuntimeError('Use --resume for a partial fit')
    if not 0<=a.anchor<1 or a.batch<8 or a.steps<500 or a.panel<100:raise ValueError('Invalid training configuration')
    gpu();torch.manual_seed(a.seed)
    frames,names,plan,base,classes,coverage=prepare(run,steps=a.steps,batch=a.batch,seed=a.seed)
    net,teacher=from_petals(classes,seed=a.seed)
    preservation_result=preservation(net,teacher)
    net.train();teacher.eval()
    ema=copy.deepcopy(net).eval().requires_grad_(False)
    opt=optimizer(net,a)
    coords=setup_batch(a)
    code={k:sha((Path(__file__).parent/k).read_bytes()) for k in ('model.py','data.py','train.py')}
    meta=dict(start=utc(),training=coverage,config={k:v for k,v in vars(a).items() if k not in ('resume','fit','smoke')},
        classes=classes,attributes={},parentSha=PARENT_SHA256,sourceHashes=code,labelsVerified=preservation_result,
        torch=str(torch.__version__),numpy=np.__version__,gpu=torch.cuda.get_device_name(),sys=sys.version)
    previous=0.;first=0
    if a.resume:
        old=read(run/'provenance.json')
        assert all(json.dumps(old[k],sort_keys=True)==json.dumps(meta[k],sort_keys=True) for k in ('training','config','sourceHashes','parentSha','classes'))
        rec=torch.load(run/'resume.pt',map_location='cpu',weights_only=True)
        assert tuple(rec['classes'])==classes
        net.load_state_dict(rec['net']);ema.load_state_dict(rec['ema']);opt.load_state_dict(rec['opt'])
        previous=rec['elapsed'];first=rec['step'];torch.cuda.set_rng_state(rec['rng'])
        del rec
    else:dump(run/'provenance.json',meta)
    event(run,event='resume' if a.resume else 'start',step=first,classes=classes,counts={k:coverage[k]['categoryCounts'] for k in ['flowers','commons']},
        baseSlots=base,epochs=round(a.steps*a.batch/len(names),1),params=sum(p.numel() for p in net.parameters()))
    started=last=time.monotonic()
    laststep=first
    def elapsed():return previous+time.monotonic()-started
    stats=[]
    for step in range(first+1,a.steps+1):
        pct=min(1,max(step/a.steps,elapsed()/a.seconds))
        lr=a.lr*min(1,.12+step/500)*(.15+.85*.5*(1+math.cos(math.pi*pct)))
        values=update(a,net,teacher,ema,opt,frames,names,plan[step-1],base,coords,lr,max(.001,4/(step+16)))
        stats.append(torch.stack(values))
        done=step>=a.steps or elapsed()>=a.seconds
        preview=done or step in (500,2000) or step%a.panel==0
        if preview or step%100==0 or step in (1,10,30) or step==first+1:
            loss,raw,grad,anchor=torch.stack(stats).mean(0).tolist()
            if not math.isfinite(loss+raw+grad+anchor):raise RuntimeError('Nonfinite metric at '+str(step))
            now=time.monotonic()
            event(run,step=step,elapsed=round(elapsed(),3),rate=round((step-laststep)/(now-last),3),
                  objective=round(loss,7),velocityMSE=round(raw,7),anchorMSE=round(anchor,7),
                  gradientNorm=round(grad,6),lr=lr,peakMiB=int(torch.cuda.max_memory_reserved()/2**20))
            stats.clear();last=now;laststep=step
        if preview:
            current=snapshot(ema,step,elapsed())
            save(run/f'ema-{step:06d}.pt',current)
            save(run/'teacher.pt',current)
            save(run/'resume.pt',dict(current,net=net.state_dict(),opt=opt.state_dict(),rng=torch.cuda.get_rng_state()))
            panel(ema,run,step)
            event(run,event='sample',step=step,elapsed=round(elapsed(),2))
        if done:
            assert sha((PETALS/'teacher.pt').read_bytes())==PARENT_SHA256
            final=dict(event='frozen',step=step,elapsed=round(elapsed(),2),teacher=sha((run/'teacher.pt').read_bytes()),
                       classes=classes,parentSha=PARENT_SHA256,timestamp=utc())
            dump(run/'frozen.json',final)
            event(run,**final)
            break

if __name__=='__main__':
    p=argparse.ArgumentParser()
    modes=p.add_mutually_exclusive_group(required=True)
    modes.add_argument('--smoke',action='store_true')
    modes.add_argument('--fit',action='store_true')
    modes.add_argument('--resume',action='store_true')
    p.add_argument('--seed',type=int,default=616130)
    p.add_argument('--lr',type=float,default=.00014)
    p.add_argument('--steps',type=int,default=56000)
    p.add_argument('--seconds',type=int,default=2310)
    p.add_argument('--batch',type=int,default=56)
    p.add_argument('--panel',type=int,default=5000)
    p.add_argument('--anchor',type=float,default=.4)
    a=p.parse_args()
    if a.smoke:smoke(a)
    else:fit(a)
