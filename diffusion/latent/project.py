"""Fit a shared discrete spatial conditioning dictionary to training predictions.

Only the actor/world networks predict the field. No test pixel or test
anchor is ever evaluated by this program. Observed training patch codes
provide the targets for empirical probabilities and the reverse model.
"""
from pathlib import Path
import argparse,numpy as np,time,json,sys
import torch
from torch.nn import functional as F
from codec import write,read,digest,assign
from fields import fitted,OPTIONS
B=2
class Fields:
    def __init__(self,path,device,posture=False):
        self.path=path
        self.device=device
        self.net={};self.col={}
        for task in OPTIONS:
            model,attrs,data,m=fitted(path,task,device)
            self.net[task]=model
            self.col[task]=[m['columns'].index(c) for c in OPTIONS[task]]
        self.posture=posture
        if self.posture:
            from joints import restore
            self.figure=restore(path,m,device)
            self.joints=dict(np.load(path/'joints.npz'))
        self.train=data['ids']
        self.meta=m
        self.tags=data['tags'].astype('int64')
        self.named=[dict(zip(m['columns'],[m['vocab'][k][v] for k,v in zip(m['columns'],row)])) for row in self.tags]
        self.x=torch.arange(96,device=device)[None,None,:]
        self.y=torch.arange(64,device=device)[None,:,None]
        self.dx=self.tensor([m['centers'][a][0] for a in m['vocab']['action']])
        self.dy=self.tensor([m['centers'][a][1] for a in m['vocab']['action']])
        self.hx=self.tensor(m['vocab']['hipX'])
        self.hy=self.tensor(m['vocab']['hipY'])
    def tensor(self,x):return torch.as_tensor(x,dtype=torch.long,device=self.device)
    def encode(self,d):
        return np.array([[self.meta['vocab'][k].index(row[k]) for k in self.meta['columns']] for row in d],dtype='int64')
    @torch.no_grad()
    def predict(self,tags,right,observed=None,separate=False):
        attrs=self.tensor(tags)
        f=self.tensor(right)[:,None,None].bool()
        ac,hx,hy=[attrs[:,self.meta['columns'].index(k)] for k in ('action','hipX','hipY')]
        x=torch.where(f,95-self.x,self.x)
        y=self.y
        m=torch.arange(len(tags),device=self.device)[:,None,None]
        tx=x+(self.dx[ac]-self.hx[hx])[:,None,None]
        ty=y+(self.dy[ac]-self.hy[hy])[:,None,None]
        if self.posture:
            from joints import subpoints,plan
            pts=plan(tags,self.meta,self.joints['w'],self.joints['z']) if observed is None else self.joints['pts'][observed]
            a=subpoints(self.meta,tags,pts,self.figure,self.device)
        else:
            a=self.net['actor'](attrs[:,self.col['actor']]).permute(0,2,3,1)
        b=self.net['world'](attrs[:,self.col['world']]).permute(0,2,3,1)
        raw=a[m,ty.clamp(0,63),tx.clamp(0,95)]
        where=((tx>=0)&(tx<96)&(ty>=0)&(ty<64))[...,None].float()
        role=raw[...,16:].softmax(-1)
        fg=(1-role[...,:1])*where
        bg=b[m,y,x].softmax(-1)
        ink=raw[...,:16].softmax(-1)
        if separate:return ink,fg,bg
        return ink*fg+bg*(1-fg),fg[...,0],role[...,2]*where[...,0]
    def features(self,tags,right,observed=None):
        probs,fg,_=self.predict(tags,right,observed)
        # Hellinger coordinates of each of four categorical marginals.
        x=probs.sqrt().reshape(-1,32,2,48,2,16).transpose(2,3).reshape(-1,64)
        return x
    def training(self,ids):
        # Only these booleans are read from the train manifest.
        if not hasattr(self,'facing'):
            rows=[json.loads(s) for s in (self.path/'rows.jsonl').read_text('utf8').splitlines()]
            self.facing=np.array([rows[i]['facing']=='right' for i in self.train])
            assert all(rows[i]['split']=='train' for i in self.train)
        return self.features(self.tags[ids],self.facing[ids],ids)
def kmeans(x,r,steps,seed):
    device=x.device
    rng=np.random.default_rng(seed)
    tr=torch.tensor(rng.choice(len(x),r,replace=False),device=device)
    centers=x[tr].clone()
    t=time.time()
    for i in range(steps):
        loc,dis=assign(x,centers)
        # Re-seed empty centroids from high residual examples.
        count=torch.bincount(loc,minlength=r)
        centers=torch.zeros_like(centers).index_add_(0,loc,x)/count[:,None].clamp_min(1)
        empty=(count==0)
        if empty.any():centers[empty]=x[dis.topk(int(empty.sum())).indices]
        if i in {0,steps//2,steps-1}:
            print(i,'loss',round(float(dis.mean()),5),'empty',int(empty.sum()),round(time.time()-t,2),flush=True)
    return centers
def blocks(v,n):return (v[i:i+n] for i in range(0,len(v),n))
def calibrate(a):
    t=time.time()
    fields=Fields(a.path,a.device,a.posture)
    rng=np.random.default_rng(a.seed)
    bank=a.path/a.bank
    m=read(bank/'codec.json')
    assert m['block']==2 and m['inputRows']==fields.meta['selection']
    z=np.memmap(bank/'codes.u16',mode='r',dtype='<u2').reshape(-1,32,48)[fields.train]
    ids=rng.permutation(len(fields.train))[:a.images]
    x=torch.cat([fields.training(ix) for ix in blocks(ids,40)])
    print('field predictions',x.shape,round(time.time()-t,2),flush=True)
    centers=kmeans(x,a.experts,a.steps,a.seed)
    del x
    use=[]
    for i,ix in enumerate(blocks(np.arange(len(z)),40)):
        feat=fields.training(ix)
        use.append(assign(feat,centers)[0].cpu().numpy().reshape(-1,32,48))
        if i%50==0:print('assigned',i*40,round(time.time()-t,2),flush=True)
    q=np.concatenate(use)
    used,inv=np.unique(q,return_inverse=True)
    q=inv.reshape(q.shape).astype('uint16')
    centers=centers.cpu().numpy()[used]
    K=m['codes'];R=len(used)
    count=np.bincount(q.ravel().astype('int64')*K+z.ravel(),minlength=K*R).reshape(R,K)
    order=np.argsort(-count,axis=1,kind='stable')[:,:32]
    qty=np.take_along_axis(count,order,axis=1)
    code=np.load(bank/'encoder.npz')['centroids']
    light=code.reshape(K,-1,4).mean(1)[:,3]
    group=(light>np.median(light)).astype('uint8')+1
    retained=float(qty.sum()/count.sum())
    out=a.path/a.name
    out.mkdir(exist_ok=True,parents=True)
    np.savez_compressed(out/'training.npz',z=z,groups=np.arange(len(q)),assignments=q,classes=group,support=order.astype('uint16'),counts=qty,rows=fields.train)
    np.savez_compressed(out/'project.npz',centers=centers)
    report=dict(bank=a.bank,w=48,h=32,K=K,R=R,top=32,classes=group.tolist(),retainedMass=retained,seed=a.seed,images=a.images,steps=a.steps,experts=a.experts,decoder=digest(bank/'decoder.u8'),
        actor=digest(a.path/'actor.npz'),world=digest(a.path/'world.npz'),project=digest(out/'project.npz'),training=digest(out/'training.npz'))
    if a.posture:report.update(figure=digest(a.path/'figure.npz'),joints=digest(a.path/'joints.npz'))
    write(out/'prior.json',report)
    print('fit',len(q),'images',R,'distributions','mass',round(retained,5),'top-1',round(float(qty[:,0].sum()/count.sum()),5),'cost',round(time.time()-t,2),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('path',type=Path);p.add_argument('name');p.add_argument('--bank',default='b2k2048')
    p.add_argument('--device',default='cuda' if torch.cuda.is_available() else 'cpu')
    p.add_argument('--posture',action='store_true')
    p.add_argument('--images',type=int,default=448);p.add_argument('--experts',type=int,default=2944)
    p.add_argument('--steps',type=int,default=18);p.add_argument('--seed',type=int,default=73138)
    a=p.parse_args();torch.set_num_threads(1);torch.backends.cuda.matmul.allow_tf32=False
    calibrate(a)
