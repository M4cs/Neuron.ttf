"""Two paired post-Vista continuations. No label maps or source photos are used to sample."""
import argparse,copy,datetime,time,hashlib,os,json,math,sys
from pathlib import Path
import model as p
from model import OUT,torch,np,F,HALF_PI
from refdata import DATASETS,TARGETS,REF,child,prepare,audit_source,plan_for
from data import read,dump,sha
from train import save,gpu,event,setup_batch,panel,optimizer,utc
import probe
CODE=('model.py','data.py','train.py','probe.py','refdata.py','refine.py')
MODES=('control','geometry','features')
def hashes():
    return {k:sha((Path(__file__).parent/k).read_bytes()) for k in CODE}
def frozen_inputs():
    current=read(OUT/'frozen.json')
    assert sha((OUT/'teacher.pt').read_bytes())==current['teacher']
    assert current['parentSha']==p.PARENT_SHA256
    audit=read(OUT/'provenance.json')
    source=hashes()
    assert all(source[k]==d for k,d in audit['sourceHashes'].items())
    reader=read(probe.PROOF)
    assert reader['probe']==sha(probe.CKPT.read_bytes()) and reader['trainingOnly']
    assert all(audit['training'][k]['trainHash']==d for k,d in reader['trainHash'].items())
    lock=read(OUT/'protocol.json')
    assert lock['codeSHA256']['probe.py']==source['probe.py']
    return current,reader
def reader_for(names,device='cuda'):
    ck=torch.load(probe.CKPT,map_location='cpu',weights_only=True)
    assert tuple(ck['labels'])==tuple(names)
    net=probe.model(len(names))
    net.load_state_dict(ck['model'])
    return net.to(device=device,memory_format=torch.channels_last).eval().requires_grad_(False)
def augment(x,coords):
    # Narrow crop and tilt on all branches, preserving the chosen foreground framing.
    b=x.shape[0]
    f=torch.rand(8,b,1,1,device=x.device)*2-1
    scale=.965+.035*f[0]
    r=.065*f[1]
    shift=.95*(1-scale)
    u,v=coords
    xx=u*scale*torch.sign(f[2]);yy=v*scale
    co,si=r.cos(),r.sin()
    grid=torch.stack([xx*co-yy*si/1.5+shift*f[3],yy*co+xx*si*1.5+shift*f[4]],3)
    q=F.grid_sample(x,grid,padding_mode='reflection',align_corners=False)
    z=torch.where((f[6]<-.63)[:,None],x,q)
    return (z*(1+.06*f[5][:,None])+.045*f[7][:,None]).clamp_(-1,1)

def shape_error(pred,ref):
    """Match centered coarse luminance and its local differences across two scales."""
    channel=(pred-ref)
    y=.299*channel[:,0:1]+.587*channel[:,1:2]+.114*channel[:,2:3]
    def norm(z):return z.abs().mean((1,2,3))
    result=0.
    for s in (4,8):
        z=F.avg_pool2d(y,s)
        centered=z-z.mean((2,3),keepdim=True)
        edges=.5*(norm(z[:,:,:,1:]-z[:,:,:,:-1])+norm(z[:,:,1:,:]-z[:,:,:-1,:]))
        result=result+.5*(norm(centered)+.75*edges)
    return result

def locations(reader,x):
    """Spatial activations before pooling. The classifier output is never an objective."""
    # The frozen classifier consumed RGB/64 - 2 on a 48x32 grid.
    q=(F.avg_pool2d(x,2)*(127.5/64)+(127.5/64-2)).contiguous(memory_format=torch.channels_last)
    out=[]
    for j,layer in enumerate(reader):
        q=layer(q)
        if j in (8,14):
            out.append(F.normalize(q.float(),p=2,dim=1,eps=.05))
        if j==14:break
    return out
def feature_error(reader,pred,ref):
    with torch.no_grad():target=locations(reader,ref)
    est=locations(reader,pred)
    return sum((a-b).square().sum(1).mean((1,2)) for a,b in zip(target,est))*.25
def window(t):
    return ((t-.18)/.16).clamp(0.,1.)*((.88-t)/.20).clamp(0.,1.)
def auxiliary(mode,reader,clean_est,clean,t,keep):
    factor=window(t)*keep
    empty=torch.zeros_like(t)
    geom=features=empty
    if mode!='control':
        est=clean_est.clamp(-1,1)
        geom=shape_error(est,clean)*factor
        if mode=='features':features=feature_error(reader,est,clean)*factor
    return geom,features,factor

def update(a,model,teacher,ema,opt,reader,x,y,index,coords,lr,ema_rate):
    B=len(index);cut=B//2
    raw=x.index_select(0,index).float().div_(510.).sub_(1.)
    clean=augment(raw,coords)
    classes=y[index]
    keep=torch.rand(B,device=x.device)>=a.drop
    labels=classes.masked_fill(~keep,model.null)
    t=(torch.rand(B,device=x.device)+torch.randperm(B,device=x.device))/B
    phase=t[:,None,None,None]*HALF_PI
    ac=phase.cos();sn=phase.sin()
    eps=torch.randn_like(clean)
    x_t=ac*clean+sn*eps
    target=ac*eps-sn*clean
    opt.param_groups[0]['lr']=lr
    opt.param_groups[1]['lr']=lr*2.0
    opt.zero_grad(set_to_none=True)
    with torch.no_grad(),torch.autocast('cuda',dtype=torch.bfloat16):
        old=teacher(x_t[:cut],t[:cut],labels[:cut])
    with torch.autocast('cuda',dtype=torch.bfloat16):
        v=model(x_t,t,labels)
    velocity=(v-target).square().mean((1,2,3))
    anchor=(v[:cut]-old).square().mean((1,2,3))
    loss=velocity.mean()+((anchor-velocity[:cut])*keep[:cut]*a.anchor).sum()/B
    est=ac[cut:]*x_t[cut:]-sn[cut:]*v[cut:]
    geo,feat,gate=auxiliary(a.mode,reader,est,clean[cut:],t[cut:],keep[cut:])
    loss=loss+(a.geometry*geo+a.features*feat).sum()/B
    loss.backward()
    norm=torch.nn.utils.clip_grad_norm_(model.parameters(),1.,foreach=True)
    opt.step()
    with torch.no_grad():
        torch._foreach_lerp_(list(ema.parameters()),list(model.parameters()),ema_rate)
        drops=torch.zeros(model.null,dtype=torch.int64,device=x.device)
        drops.scatter_add_(0,classes,(~keep).long())
        metrics=torch.stack([loss,velocity.mean(),anchor.mean(),geo.mean(),feat.mean(),gate.mean(),
                         norm,keep.float().mean(),t.mean(),eps[0,0,0,0]])
    return metrics,drops
def snapshot(net,step,elapsed,base_hash):
    return dict(classes=net.classes,width=net.width,attributes=net.attributes,step=step,
        elapsed=elapsed,parentSha=base_hash,ema=net.state_dict())
def validate(a):
    if a.steps<100 or a.steps>100000 or a.batch<16 or a.batch%4:raise ValueError('Invalid count')
    if not 0<=a.drop<.5 or not 0<=a.anchor<1 or min(a.features,a.geometry)<0:raise ValueError('Invalid weighting')
    if a.panel<100:raise ValueError('Panel interval is too small')
def configuration(a):
    return {k:str(v) if isinstance(v,Path) else v for k,v in vars(a).items() if k not in ('name','pilot','audit','resume','fit')}
def fresh_state(a,classes):
    teacher=p.load()
    assert teacher.classes==classes and not teacher.attributes
    net=copy.deepcopy(teacher).train().requires_grad_(True)
    ema=copy.deepcopy(teacher)
    reader=reader_for(classes)
    opt=optimizer(net,a)
    coords=setup_batch(a)
    return net,teacher,ema,opt,reader,coords
def check(a):
    old,u,new,v,meta=audit_source(a.dataset,manifest=a.manifest)
    plan,summary=plan_for(len(old),new,meta['classes'],TARGETS,a.steps,a.batch,a.seed)
    print('Dataset',a.dataset,len(old),len(new),'held by original indices',len(u),len(v))
    print('New photos',meta['appended'],'changed training crops',meta['baseTrainingCropsChanged'])
    print('Preserved test sequence hash',meta['preservedTestRows'],'plan',sha(plan))
    if 'framing' in meta:print('Framing threshold',meta['framing']['threshold'],'excluded',meta['framing']['rejected'])
    for k in TARGETS:print(k,summary[k])
    return meta

def pilot_key(a):
    cfg=configuration(a)
    del cfg['mode']
    return sha(json.dumps(cfg,sort_keys=True).encode())[:12]
def pilot(a):
    base,reader_meta=frozen_inputs()
    dest=child('pilot-'+pilot_key(a));dest.mkdir(exist_ok=True,parents=True)
    if (dest/'approved.json').exists():raise RuntimeError('Pilot check already complete')
    gpu();torch.manual_seed(a.seed)
    x,y,plan,classes,meta=prepare(dest,a)
    if a.dataset=='focused' and not a.manifest and a.seed==626142 and a.steps==12000 and a.batch==56:
        pre=read(child('inputs-focused')/'audit.json')
        assert meta['planSHA256']==pre['schedule']
        assert meta['commons']['trainHash']==pre['teacherInputs']
        assert meta['flowers']['trainHash']==pre['originalTrainingHash']
        assert meta['commons']['index']==pre['index'] and meta['preservedTestRows']==pre['originalTestOrder']
    runs={}
    for kind in ('features','control'):
        a.mode=kind
        torch.manual_seed(a.seed)
        net,teacher,ema,opt,reader,coords=fresh_state(a,classes)
        start=teacher.label.weight.clone()
        stats=[];trace=[]
        for j in range(3):
            m,d=update(a,net,teacher,ema,opt,reader,x,y,plan[j],coords,1.e-5,.05)
            stats.append(m.tolist());trace.append(d.tolist())
        assert not torch.equal(start,net.label.weight) and torch.equal(start,teacher.label.weight)
        assert all(q.grad is None for q in reader.parameters()) and all(q.grad is None for q in teacher.parameters())
        assert np.isfinite(stats).all()
        output=p.draw(ema,TARGETS,[41]*len(TARGETS),steps=4,cfg=1.7)
        assert output.shape==(4,64,96,3)
        runs[kind]=dict(stats=stats,drops=trace,sampleHash=sha(output))
        del net,teacher,ema,opt,reader,coords
    f=np.asarray(runs['features']['stats']);c=np.asarray(runs['control']['stats'])
    assert runs['features']['drops']==runs['control']['drops']
    assert np.allclose(f[:,7:],c[:,7:]) and np.allclose(f[0,1:3],c[0,1:3],atol=1e-5)
    assert c[:,3:5].max()==0 and f[:,3:5].min()>0 and f[0,0]>c[0,0]
    assert frozen_inputs()==(base,reader_meta)
    check=dict(timestamp=utc(),base=base['teacher'],probe=reader_meta['probe'],code=hashes(),
        data=meta['commons']['trainHash'],sourceIndex=meta['commons']['index'],plan=meta['planSHA256'],
        pilot=pilot_key(a),arms=runs,peakMiB=int(torch.cuda.max_memory_reserved()/2**20))
    dump(dest/'approved.json',check)
    print('Pilot passed',dest,'before/after objective',c[0,0],f[0,0],
          'before/after grad norm',c[0,6],f[0,6],'peak MiB',check['peakMiB'])

def fit(a):
    base,reader_meta=frozen_inputs()
    approval=read(child('pilot-'+pilot_key(a))/'approved.json')
    assert (approval['base'],approval['probe'],approval['code'])==(base['teacher'],reader_meta['probe'],hashes())
    run=child(a.name)
    if (run/'frozen.json').exists():raise RuntimeError('Refusing to alter a frozen continuation')
    if not a.resume and run.exists():raise RuntimeError('Fresh run requires a new name')
    run.mkdir(parents=True,exist_ok=True)
    gpu();torch.manual_seed(a.seed)
    x,y,plan,classes,meta=prepare(run,a)
    assert (approval['data'],approval['sourceIndex'],approval['plan'])==(
          meta['commons']['trainHash'],meta['commons']['index'],meta['planSHA256'])
    net,teacher,ema,opt,reader,coords=fresh_state(a,classes)
    record=dict(config=configuration(a),data=meta,sourceHashes=hashes(),parentSha=base['teacher'],
        probe=reader_meta['probe'],classes=classes,attributes={},pilot=pilot_key(a),
        torch=str(torch.__version__),numpy=np.__version__,gpu=torch.cuda.get_device_name(),sys=sys.version)
    previous=0.;first=0
    drops=torch.zeros(len(classes),device='cuda',dtype=torch.int64)
    if a.resume:
        assert read(run/'provenance.json')==json.loads(json.dumps(record))
        ck=torch.load(run/'resume.pt',map_location='cpu',weights_only=True)
        net.load_state_dict(ck['net']);ema.load_state_dict(ck['ema']);opt.load_state_dict(ck['opt'])
        first=ck['step'];previous=ck['elapsed'];drops.copy_(ck['drops'])
        torch.cuda.set_rng_state(ck['rng'])
        del ck
    else:dump(run/'provenance.json',record)
    event(run,event='resume' if a.resume else 'start',step=first,dataset=a.dataset,mode=a.mode,
         name=a.name,base=record['parentSha'],plan=meta['planSHA256'],targetSteps=a.steps)
    started=last=time.monotonic()
    last_step=first
    def elapsed():return previous+time.monotonic()-started
    stats=[];noise=hashlib.sha256()
    for step in range(first+1,a.steps+1):
        lr=a.lr*min(1.,.1+step/240)*(.15+.85*.5*(1+math.cos(math.pi*step/a.steps)))
        m,d=update(a,net,teacher,ema,opt,reader,x,y,plan[step-1],coords,lr,max(.0015,3/(step+300)))
        drops.add_(d);stats.append(m)
        done=step==a.steps
        preview=done or step in (500,2000) or step%a.panel==0
        if preview or step%100==0 or step in (1,10,30) or step==first+1:
            values=torch.stack(stats).cpu().numpy()
            if not np.isfinite(values).all():raise RuntimeError('Nonfinite training metric')
            noise.update(np.ascontiguousarray(values[:,7:]).tobytes())
            obj,raw,anchor,geo,feat,gate,grad,retained,_,_=values.mean(0).astype('f8').tolist()
            now=time.monotonic()
            event(run,step=step,elapsed=round(elapsed(),2),rate=round((step-last_step)/(now-last),3),
              objective=round(obj,7),velocityMSE=round(raw,7),anchorMSE=round(anchor,7),gradientNorm=round(grad,6),
              geometry=round(geo,6),features=round(feat,6),gate=round(gate,5),retained=round(retained,6),lr=lr,
              peakMiB=int(torch.cuda.max_memory_reserved()/2**20),streamHash=noise.hexdigest())
            stats.clear();last=now;last_step=step
        if preview:
            ck=snapshot(ema,step,elapsed(),record['parentSha'])
            save(run/f'ema-{step:06d}.pt',ck);save(run/'teacher.pt',ck)
            save(run/'resume.pt',dict(ck,net=net.state_dict(),opt=opt.state_dict(),drops=drops,rng=torch.cuda.get_rng_state()))
            panel(ema,run,step)
            event(run,event='sample',step=step,elapsed=round(elapsed(),2))
    assert frozen_inputs()==(base,reader_meta)
    counts=torch.bincount(y[plan.flatten()],minlength=len(classes)).cpu().tolist()
    realized={k:dict(total=c,drops=d,conditional=c-d) for k,c,d in zip(classes,counts,drops.cpu().tolist())}
    end=dict(event='frozen',teacher=sha((run/'teacher.pt').read_bytes()),step=a.steps,
            classes=classes,epochStart=first,streamHash=noise.hexdigest(),draws=realized,
            parentSha=base['teacher'],elapsed=round(elapsed(),2),timestamp=utc())
    dump(run/'frozen.json',end)
    event(run,event='frozen',teacher=end['teacher'],step=end['step'],elapsed=end['elapsed'])

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    op=parser.add_mutually_exclusive_group(required=True)
    for k in ('audit','pilot','fit','resume'):op.add_argument('--'+k,action='store_true')
    parser.add_argument('--dataset',choices=DATASETS,default='focused')
    parser.add_argument('--manifest',type=Path)
    parser.add_argument('--name')
    parser.add_argument('--mode',choices=MODES,default='features')
    parser.add_argument('--steps',type=int,default=12000)
    parser.add_argument('--batch',type=int,default=56)
    parser.add_argument('--seed',type=int,default=626142)
    parser.add_argument('--anchor',type=float,default=.4)
    parser.add_argument('--drop',type=float,default=.14)
    parser.add_argument('--lr',type=float,default=.000085)
    parser.add_argument('--features',type=float,default=.018)
    parser.add_argument('--geometry',type=float,default=.020)
    parser.add_argument('--panel',type=int,default=3000)
    a=parser.parse_args()
    validate(a)
    if a.audit:check(a)
    elif a.pilot:pilot(a)
    else:
        if not a.name:parser.error('--name is required for a fit')
        fit(a)
