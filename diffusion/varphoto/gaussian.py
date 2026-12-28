"""Class-conditioned finite-rank Gaussian score, combined with the learned
velocity field during training-only trajectories. All scores operate on the
current VP state. No observed image, nearest neighbor or fit target at sampling.
"""
from portrait import *
from varvista.model import encode_labels
from portrait_test import verify,stats
class Shape:
    def __init__(self,means,bases,variance,floors):
        self.means=means.float().cuda()
        self.bases=bases.float().cuda()
        self.variance=variance.float().cuda()
        self.floors=floors.float().cuda()
    @staticmethod
    def fit(tag,root,rank=32):
        assert 1<=rank<=64
        x,idx,weights,rec,digest=prepare(tag,root)
        rows=[]
        for n,label in enumerate(PET):
            pix=x[idx[label]].contiguous().cpu().double()
            # Training-only weights. Reflections enforce no left/right lighting prior.
            y=torch.cat([pix,pix.flip(-1)],0).reshape(2*len(pix),-1)
            p=torch.tensor(np.tile(weights[n],2)/2,dtype=y.dtype)
            mean=p@y
            m=(y-mean)*p[:,None].sqrt()
            lam,u=torch.linalg.eigh(m@m.t())
            lam=lam.flip(0).clamp_min(0.)
            v=(u.flip(1)[:,:rank].T@m)/lam[:rank].sqrt()[:,None]
            residual=lam[rank:].sum()/(m.shape[1]-rank)
            assert torch.allclose(v@v.T,torch.eye(rank,dtype=v.dtype),atol=1.e-7)
            rows.append((mean,v,lam[:rank],residual))
        data=[torch.stack(k) for k in zip(*rows)]
        payload=dict(zip(('means','bases','variance','floors'),data))
        np.savez(root/'fit.npz',**{k:v.numpy().astype('f') for k,v in payload.items()})
        put(root/'prior.json',dict(rank=rank,order=list(PET),inputs=digest,categories=rec,hash=sha((root/'fit.npz').read_bytes()),
            variance=payload['variance'].sum(1).tolist(),floor=payload['floors'].tolist()))
        return Shape(*data)
    @staticmethod
    def load(root):
        assert sha((root/'fit.npz').read_bytes())==read(root/'prior.json')['hash']
        with np.load(root/'fit.npz') as q:return Shape(**{k:torch.as_tensor(q[k]) for k in q.files})
    def clean(self,y,n,c,s,temperature=1.,floor=1.):
        # In orthonormal Gaussian coordinates, E[x_0 | x_t] is a Wiener filter.
        m=self.means[n]
        z=y.flatten(1)-c*m
        v=self.bases[n]
        lam=self.variance[n]*temperature**2
        std=self.floors[n]*floor**2
        beta=c*std/(c*c*std+s*s)
        scale=c*lam/(c*c*lam+s*s)
        pred=m+beta*z+(((z@v.T)*(scale-beta))@v)
        return pred.reshape_as(y)
def pathweights(k,steps,cfg,weight):
    t=k/steps
    slope=cfg.get('drop',.32)
    low=cfg.get('low',.12)
    return weight*min(1.,max(0.,(t-low)/slope))
@torch.no_grad()
def draw(net,prior,subject,ids,steps=36,cfg=1.8,weight=.75,initial=None,**opts):
    n=PET.index(subject)
    device='cuda'
    x=varvista.initial_noise(ids,device) if initial is None else initial.float().to(device)
    y=encode_labels(net,[subject]*len(ids),device)
    q=torch.cat([torch.full_like(y,net.null),y])
    g=torch.as_tensor(cfg,device=device,dtype=x.dtype).view(-1,1,1,1)
    mix=torch.as_tensor(weight,device=device,dtype=x.dtype).view(-1,1,1,1)
    for k in range(steps,0,-1):
        frac=k/steps;phase=frac*HALF_PI
        a=math.cos(phase);s=math.sin(phase)
        c=math.cos((k-1)/steps*HALF_PI);b=math.sin((k-1)/steps*HALF_PI)
        with torch.autocast('cuda',dtype=torch.bfloat16):
            u,v=net(torch.cat((x,x)),torch.full_like(q,frac,dtype=torch.float32),q).chunk(2)
        v=u+g*(v-u)
        shape=prior.clean(x,n,a,s,opts.get('temp',1.),opts.get('floor',1.))
        guided=(a*x-shape)/s
        w=pathweights(k,steps,opts,mix)
        v=v+w*(guided-v)
        clean=(a*x-s*v).clamp(-1,1)
        x=c*clean+b*(s*x+a*v)
    return (x.permute(0,2,3,1).clamp(-1,1)*127.5+127.5).round().byte().contiguous().cpu().numpy()
def trial(a):
    configure();init()
    out=ZONE/a.dest
    assert out.parent==ZONE
    out.mkdir(exist_ok=True)
    ck=ZONE/a.model
    conf=dict(args=vars(a),hash=sha(ck.read_bytes()),net='VP Gaussian prior + neural velocity',order=list(PET))
    if (out/'run.json').exists():assert conf==read(out/'run.json')
    put(out/'run.json',conf)
    credits(out);shutil.copyfile(STORE/'pd12/focused/CREDITS.txt',out/'COMMONS-CREDITS.txt')
    prior=Shape.load(out) if (out/'prior.json').exists() else Shape.fit(a.inputs,out,a.rank)
    enc=semantics.Encoder();net=varvista.load(ck)
    ids=verify()[0]['ids'] if a.seed is None else (np.random.default_rng(a.seed).choice(70000000,64,replace=False)+500000000).tolist()
    ids=ids[:a.count]
    rows=[];labels=[];records=[]
    for w in a.weight:
        raw=[];metric={}
        for j,k in enumerate(PET):
            opts=dict(temp=a.temp,floor=a.floor,low=a.low,drop=a.drop)
            frames=np.concatenate([draw(net,prior,k,ids[g:g+32],a.steps,a.cfg,w,**opts) for g in range(0,len(ids),32)])
            if w==0:
                ref=np.concatenate([varvista.draw(net,[k]*len(ids[g:g+32]),ids[g:g+32],steps=a.steps,cfg=a.cfg) for g in range(0,len(ids),32)])
                assert np.array_equal(frames,ref)
            raw.append(frames)
            z,s=batch_embed(enc,frames)
            r=stats(s,enc.groups.index(k))
            pair=np.array([s[:,enc.groups.index(key)] for key in PET])
            r['pair']=int((pair.argmax(0)==j).sum())
            p=project(frames);dist=np.sqrt(((p[:,None]-p[None])**2).mean(-1))*255
            delta=dist[np.triu_indices(len(p),1)]
            r.update(median=float(np.median(delta)),near=int((delta<12).sum()))
            metric[k]=r
            rows.append(frames);labels.append(k+' '+str(w))
        raw=np.stack(raw)
        d=out/('w'+str(w));d.mkdir(exist_ok=True)
        np.save(d/'frames.npy',raw)
        put(d/'scores.json',metric)
        rec=dict(weight=w,sha=sha(raw),metric=metric)
        records.append(rec)
        print(w,[(k,r['nTop'],r['pair'],round(r['median'],1)) for k,r in metric.items()],flush=True)
    for n in labels:NAMES[n]=n
    panels(rows,out/'comparison.png',f'Class covariance pilot  /  rank {a.rank}  /  {a.model}  /  {a.steps} steps, same noise',labels,8,2)
    put(out/'results.json',dict(records=records,ids=ids,cfg=conf,library=semantics.CHECKPOINT))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('dest')
    p.add_argument('--model',default='pupil1/ema-04200.pt');p.add_argument('--inputs',default='study')
    p.add_argument('--rank',type=int,default=32)
    p.add_argument('--steps',type=int,default=36);p.add_argument('--cfg',type=float,default=2.5)
    p.add_argument('--temp',type=float,default=1.);p.add_argument('--floor',type=float,default=1.)
    p.add_argument('--low',type=float,default=.12);p.add_argument('--drop',type=float,default=.32)
    p.add_argument('--weight',type=float,nargs='+',default=[0.,.35,.6,.8,1.])
    p.add_argument('--count',type=int,default=16);p.add_argument('--seed',type=int)
    trial(p.parse_args())
