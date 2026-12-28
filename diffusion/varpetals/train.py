"""Private local baseline. Writes artifacts only to the E drive."""
from model import *
import argparse,copy,time,datetime
from collections import Counter
sha=lambda b:hashlib.sha256(b).hexdigest()
def dump(p,o):
    f=p.with_suffix(p.suffix+'.tmp')
    f.write_bytes((json.dumps(o,indent=2,sort_keys=True)+'\n').encode())
    os.replace(f,p)
def save(p,o):
    f=p.with_suffix(p.suffix+'.tmp')
    torch.save(o,f)
    os.replace(f,p)
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
def log(**values):
    with (OUT/'train.jsonl').open('a',encoding='utf8') as f:
        print(json.dumps(dict(utc=utc(),**values)),file=f)
    if values.get('step',-1)%1000==0 or values.get('event'):print(values,flush=True)
def prepare(config):
    meta=json.loads((SRC/'index.json').read_bytes())
    assert meta['sha256']=='4c54ace7911aaffe13a365c34f650e71dd5bf1be0a58b464e5a7183e3e595d9c'
    assert meta['pixelHash']=='16a4ee439a934ff02fc6a871131e7e5887abc9e7eb177d6eb697b366b3424203'
    licenses=(SRC/'LICENSE.txt').read_bytes()
    if (OUT/'LICENSE.txt').exists():assert licenses==(OUT/'LICENSE.txt').read_bytes()
    else:(OUT/'LICENSE.txt').write_bytes(licenses)
    recs=json.loads((SRC/'rows.json').read_bytes())
    sets={s:[r for r in recs if r['split']==s] for s in ['train','test']}
    a,t=sets['train'],sets['test']
    assert len(a)==3125 and len(t)==527
    assert all(i==r['index'] for i,r in enumerate(recs))
    assert all(r['license']=='CC BY 2.0' and r['credit'].encode() in licenses for r in a)
    for field in ('owner','id','sha256','resized','key'):
        assert not {r[field] for r in a}&{r[field] for r in t}
    assert all((int(sha(('flower-07/'+r['owner']).encode())[:5],16)%8==0)==(r['split']=='test') for r in recs)
    train_ids=[r['index'] for r in a]
    # Memory map, then select exclusively training indices. No test image tensors enter this process.
    px=np.load(SRC/'pixels.npy',mmap_mode='r',allow_pickle=False)[train_ids]
    assert px.shape==(3125,128,192,3) and px.dtype==np.uint8
    assert all(sha(x)==r['resized'] for x,r in zip(px,a))
    srcdir=Path(__file__).parent
    files={n:sha((srcdir/n).read_bytes()) for n in ('train.py','model.py')}
    dump(OUT/'provenance.json',dict(source=meta['source'],sourceArchive=meta['sha256'],
            index=sha((SRC/'index.json').read_bytes()),rows=sha((SRC/'rows.json').read_bytes()),
            license=sha(licenses),transform=meta['transform'],trainSHA256=sha(px),trainIndices=train_ids,
            categoryCounts=dict(Counter(r['category'] for r in a)),sourceHashes=files,
            authors=dict(train=len({r['owner'] for r in a}),test=len({r['owner'] for r in t})),
            split='Photographer-disjoint flower-07, verified training JPEG record and resized pixel hashes, no test pixels accessed',
            further='2x2 area mean, random horizontal reflection, crop, slight rotation and intensity perturbation in training',
            python=sys.version,torch=str(torch.__version__),numpy=np.__version__,gpu=torch.cuda.get_device_name(),config=config))
    # 192x128 -> 96x64 channel means. Retain uint8 precision until after reduction.
    x=torch.as_tensor(px,device='cuda').permute(0,3,1,2).float()
    return F.avg_pool2d(x,2).div_(127.5).sub_(1),torch.tensor([CLASSES.index(r['category']) for r in a],device='cuda')
def augment(x,coords):
    b=x.shape[0]
    f=torch.rand(9,b,1,1,device='cuda')*2-1
    scale=.9+.1*f[0]
    r=.17*f[1]
    shift=.90*(1-scale)
    u,v=coords
    # Reflect horizontally and allow small crop variation. Keep petals fairly upright.
    xx=u*scale*torch.sign(f[2])
    yy=v*scale
    co,si=r.cos(),r.sin()
    grid=torch.stack([xx*co-yy*si/1.5+shift*f[3],yy*co+xx*si*1.5+shift*f[4]],3)
    warped=F.grid_sample(x,grid,padding_mode='reflection',align_corners=False)
    # Restore some native pixel frequencies after interpolation.
    z=torch.where((f[6]<-.58)[:,None],x,warped)
    z=z*(1+.08*f[5][:,None])+.065*f[7][:,None]
    return z.clamp_(-1,1)
def panel(ema,step):
    labs=[];seeds=[];guidance=[]
    for g in (1.,1.7,2.5):
        for y in range(5):
            for n in (41,903,5173,18910):
                labs.append(y);seeds.append(n);guidance.append(g)
    ans=[]
    for j in range(0,len(labs),20):
        ans.append(draw(ema,labs[j:j+20],seeds[j:j+20],steps=32,cfg=guidance[j]))
    name=OUT/f'panel-{step:06d}.npz'
    with name.with_suffix('.tmp').open('wb') as f:
        np.savez(f,pix=np.concatenate(ans),labels=labs,seeds=seeds,guidance=guidance,steps=32)
    os.replace(name.with_suffix('.tmp'),name)
def fit(a):
    assert OUT.drive.upper()=='E:' and OUT.exists()
    if (OUT/'teacher.pt').exists() and not a.resume:raise RuntimeError('Use --resume to continue an existing fit')
    torch.set_num_threads(1)
    torch.cuda.set_per_process_memory_fraction((9.1*1024**3)/torch.cuda.get_device_properties(0).total_memory)
    torch.manual_seed(a.seed);torch.cuda.manual_seed_all(a.seed)
    torch.backends.cudnn.allow_tf32=True;torch.backends.cuda.matmul.allow_tf32=True
    x,y=prepare(vars(a))
    n=len(y);B=a.batch
    net=Net(a.width).to(device='cuda',memory_format=torch.channels_last)
    ema=copy.deepcopy(net).requires_grad_(False).eval()
    trainable=list(net.parameters());avg=list(ema.parameters())
    opt=torch.optim.AdamW(trainable,lr=a.lr,weight_decay=.015,betas=(.9,.99),fused=True)
    batch=torch.arange(B,device='cuda',dtype=torch.float32)
    coords=torch.meshgrid((torch.arange(64,device='cuda')+.5)/32-1,(torch.arange(96,device='cuda')+.5)/48-1,indexing='ij')[::-1]
    start=0;before=0;cursor=0;perm=torch.randperm(n,device='cuda')
    if a.resume:
        state=torch.load(OUT/'resume.pt',map_location='cpu',weights_only=True)
        assert len(y)==state['n']
        net.load_state_dict(state['net']);ema.load_state_dict(state['ema']);opt.load_state_dict(state['opt'])
        start,before,cursor=state['step'],state['elapsed'],state['cursor']
        perm=state['perm'].to('cuda')
        torch.cuda.set_rng_state(state['rng']);del state
    params=sum(q.numel() for q in trainable)
    log(event='start',params=params,train=n,starting=start,config=vars(a))
    losslog=[];normlog=[];t0=time.monotonic();last=t0;laststep=start
    def elapsed():return time.monotonic()-t0+before
    for step in range(start+1,a.steps+1):
        if cursor+B<=n:
            index=perm[cursor:cursor+B];cursor+=B
        else:
            rest=perm[cursor:];perm=torch.randperm(n,device='cuda')
            cursor=B-len(rest);index=torch.cat([rest,perm[:cursor]])
        clean=augment(x.index_select(0,index),coords)
        labels=y[index].masked_fill(torch.rand(B,device='cuda')<.14,NULL)
        t=(torch.rand(B,device='cuda')+batch)/B
        th=t[:,None,None,None]*HALF_PI
        alpha=th.cos();sigma=th.sin()
        eps=torch.randn_like(clean)
        noisy=clean*alpha+eps*sigma
        target=alpha*eps-sigma*clean
        pct=max(step/a.steps,elapsed()/a.seconds)
        lr=a.lr*min(1,step/400)*(.20+.8*.5*(1+math.cos(math.pi*min(1.,pct))))
        opt.param_groups[0]['lr']=lr
        opt.zero_grad(set_to_none=True)
        with torch.autocast('cuda',dtype=torch.bfloat16):pred=net(noisy,t,labels)
        loss=(pred-target).square().mean()
        loss.backward()
        norm=torch.nn.utils.clip_grad_norm_(trainable,1.,foreach=True)
        opt.step()
        with torch.no_grad():torch._foreach_lerp_(avg,trainable,max(.0009,4/(step+8)))
        losslog.append(loss.detach());normlog.append(norm.detach())
        done=step==a.steps or elapsed()>a.seconds
        preview=step in (500,1500) or step%a.panel==0 or done
        if preview or step%100==0 or step in (1,10,30) or step==start+1:
            mean=float(torch.stack(losslog).mean());gn=float(torch.stack(normlog).mean())
            if not math.isfinite(mean+gn):raise ValueError(f'Nonfinite training loss at {step}')
            now=time.monotonic()
            log(step=step,elapsed=round(elapsed(),2),rate=round((step-laststep)/(now-last),3),
                loss=round(mean,6),gradNorm=round(gn,6),lr=lr,peakReservedMB=int(torch.cuda.max_memory_reserved()/2**20))
            last=now;laststep=step;losslog.clear();normlog.clear()
        if preview:
            snapshot=dict(width=a.width,step=step,elapsed=elapsed(),classes=CLASSES,ema=ema.state_dict())
            save(OUT/'teacher.pt',snapshot)
            save(OUT/f'ema-{step:06d}.pt',snapshot)
            save(OUT/'resume.pt',dict(snapshot,net=net.state_dict(),opt=opt.state_dict(),n=n,perm=perm,cursor=cursor,rng=torch.cuda.get_rng_state()))
            panel(ema,step)
            log(event='sample',step=step,elapsed=round(elapsed(),2))
        if done:
            done_state=dict(event='frozen',step=step,elapsed=round(elapsed(),2),timestamp=utc(),teacher=sha((OUT/'teacher.pt').read_bytes()))
            dump(OUT/'frozen.json',done_state);log(**done_state);break
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--seed',type=int,default=230196)
    p.add_argument('--lr',type=float,default=.00028)
    p.add_argument('--steps',type=int,default=60000)
    p.add_argument('--seconds',type=int,default=2490)
    p.add_argument('--width',type=int,default=64)
    p.add_argument('--batch',type=int,default=56)
    p.add_argument('--panel',type=int,default=3500)
    p.add_argument('--resume',action='store_true')
    fit(p.parse_args())
