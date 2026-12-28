"""Distill a finite conditional VAE teacher into the 384-site sky prior."""
from skyprior import *
from skyvae import restore,labels

@torch.no_grad()
def run(a):
    torch.set_num_threads(1)
    torch.backends.cuda.matmul.allow_tf32=False
    torch.backends.cudnn.allow_tf32=False
    out=OUT/a.name
    d=out/'coarse';low=out/'fine'
    for target in [out,d,low]:target.mkdir(exist_ok=True,parents=True)
    path=OUT/a.teacher
    model=restore(path,a.device)
    assert digest(path)==get(path.with_suffix('.json'))['teacher']
    layout=get(OUT/'sky-loop/coarse/layout.json')
    seed=a.seed
    rng=np.random.default_rng(seed)
    def patches(p):
        return p.permute(0,2,3,1).softmax(-1).reshape(-1,16,8,24,8,16).transpose(2,3).reshape(-1,1024).sqrt()
    rows,x=data_split('train')
    tags,v=labels(rows,a.device)
    t=time.monotonic()
    def train(ids):
        c=model.features(tags[ids],v[ids])
        y=torch.tensor(x[ids],device=a.device)
        mu,lv=model.encode(y,c)
        return patches(model.decode(c,v[ids],mu))
    if not (d/'prior.json').exists():
        ids=rng.permutation(len(rows))[:a.images]
        samples=torch.cat([train(ix) for ix in blocks(ids,48)])
        centers=kmeans(samples,a.coarse,16,seed)
        del samples
        groups=[]
        for i,ix in enumerate(blocks(np.arange(len(rows)),48)):
            groups.append(assign(train(ix),centers)[0].cpu().numpy().reshape(-1,16,24))
            if not i%80:print('train',i*48,round(time.monotonic()-t,1),flush=True)
        groups=np.concatenate(groups).astype('<u2')
        used,inv=np.unique(groups,return_inverse=True)
        groups=inv.reshape(groups.shape).astype('<u2')
        centers=centers[used]
        # Geometry anchors are exclusively training-fit quantiles. For a
        # free run the style noise never passes through the encoder.
        plan=[]
        for i,p in enumerate(layout['poses']):
            act,place,light=layout['names'][i//8]
            plan.append(dict(**p,action=act,setting=place,light=light,radius=int(rng.integers(4,9))))
        m,a0=labels(plan,a.device)
        style=rng.standard_normal((len(plan),6,8,12),dtype='float32')*a.gain
        guides=[]
        for ix in blocks(np.arange(len(plan)),48):
            c=model.features(m[ix],a0[ix])
            h=model.decode(c,a0[ix],torch.tensor(style[ix],device=a.device))
            guides.append(assign(patches(h),centers)[0].cpu().numpy().reshape(-1,16,24))
        guides=np.concatenate(guides).astype('<u2')
        guides.tofile(d/'layout.u16')
        np.savez_compressed(d/'projection.npz',centers=centers.cpu().numpy(),style=style)
        put(d/'layout.json',dict(names=layout['names'],poses=plan,teacher=digest(path),gain=a.gain,
            layout=digest(d/'layout.u16'),project=digest(d/'projection.npz'),images=a.images,steps=16,seed=seed))
        bank=OUT/'sky8'
        z=np.fromfile(bank/'train-coarse.u16','<u2').reshape(-1,16,24)
        assert digest(bank/'train-coarse.u16')==get(bank/'codec.json')['train']['codes']
        book=np.fromfile(bank/'coarse.u8','u1').reshape(-1,64)
        stats(d,z,groups,book,48)
    if not (d/'sampler.json').exists():
        call(sys.executable,'-u','-B','denoise.py',d,'--updates',a.updates,'--temperature',a.temperature,'--levels',16)
    call(sys.executable,'-u','-B','audit_export.py',d)
    for name in ('decoder.u8','codec.json'):shutil.copyfile(OUT/'sky-loop'/name,out/name)
    for name in ('prior.json','layout.json','expand.u16','transition.u16','sampler.json','weights.npz','independent.u16','fit.json','export-check.json'):
        shutil.copyfile(OUT/'sky-loop/fine'/name,low/name)
    call('node','--max-old-space-size=6400','skybuild.mjs',out,'--trace')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--teacher',default='sky-style/teacher-12000.npz')
    p.add_argument('--name',default='sky-v')
    p.add_argument('--images',type=int,default=1200)
    p.add_argument('--coarse',type=int,default=3800)
    p.add_argument('--gain',type=float,default=.95)
    p.add_argument('--temperature',type=float,default=.54)
    p.add_argument('--seed',type=int,default=18123)
    p.add_argument('--updates',type=int,default=12500)
    p.add_argument('--device',default='cuda')
    run(p.parse_args())
