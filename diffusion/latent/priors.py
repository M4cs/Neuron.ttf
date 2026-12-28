"""Fit hierarchical spatial priors using only training latent IDs.

Each conditioning class is a prompt shared by many examples. Coarse scene
states are unsupervised clusters pooled from quantized latents. A second
vector quantizer shares distributions between positions and prompts. No
test codes, source pixels, decoder outputs or masks are runtime inputs.
"""
from pathlib import Path
import argparse, numpy as np, torch
import json, time, sys
from codec import read,write,assign,digest
def average(v,lab,k):
    rows=np.zeros((k,v.shape[-1]),'float64')
    np.add.at(rows,lab,v)
    return (rows/np.maximum(1,np.bincount(lab,minlength=k)[:,None])).astype('float32')
def kmeans(x,k,device,seed,n=16):
    # Lloyd's algorithm with farthest-point seeding, host accumulation in
    # a fixed order and quantized features. Inputs represent many observations.
    rng=np.random.default_rng(seed)
    u,inv,counts=np.unique(x,axis=0,return_inverse=True,return_counts=True)
    inv=inv.reshape(-1)
    if len(u)<=k:return inv,len(u)
    tx=torch.tensor(u,dtype=torch.float32,device=device)
    idx=[int(rng.choice(len(u),p=counts/counts.sum()))]
    d=None
    while len(idx)<k:
        _,dist=assign(tx,tx[idx[-delta:] if d is not None else idx])
        d=dist if d is None else torch.minimum(d,dist)
        arg=np.sqrt(d.cpu().numpy().clip(1.e-7))*counts**.30
        arg[idx]=0
        delta=min(max(1,len(idx)//2),k-len(idx),128)
        new=rng.choice(len(u),delta,p=arg/arg.sum(),replace=False)
        idx.extend(new.tolist())
    c=tx[idx]
    for step in range(n):
        a,_=assign(tx,c)
        lab=a.cpu().numpy()[inv]
        centers=average(x,lab,k)
        empty=np.bincount(lab,minlength=k)==0
        if empty.any():centers[empty]=c.cpu().numpy()[empty]
        c=torch.tensor(centers,device=device)
    _,labels=np.unique(lab,return_inverse=True)
    return labels.reshape(-1),int(labels.max())+1

def learn(input,bank,out,device,states=12,prototypes=2048,seed=8402):
    t=time.time()
    m=read(bank/'codec.json');b=m['block'];h=m['height']//b;w=m['width']//b;K=m['codes']
    assert digest(input/'rows.jsonl')==m['inputRows']
    rows=[json.loads(s) for s in (input/'rows.jsonl').read_text('utf-8-sig').splitlines() if s.strip()]
    train=np.array([i for i,r in enumerate(rows) if r['split']=='train'])
    z=np.memmap(bank/'codes.u16',dtype='<u2',mode='r',shape=(len(rows),h,w))[train].copy()
    code=np.load(bank/'encoder.npz',allow_pickle=False)['centroids'].astype('float32')
    prompts=list(dict.fromkeys(rows[i]['prompt'] for i in train))
    y=np.array([prompts.index(rows[i]['prompt']) for i in train])
    assert len(prompts)<=256
    # Coarse visual descriptor from the training latents alone.
    mean=code.reshape(K,-1,4).mean(1)
    n=len(z);bh=h//4;bw=w//6
    pool=mean[z].reshape(n,4,bh,6,bw,4).mean((2,4)).reshape(n,-1)
    cs=[];lookup=[];count=[];roots=[];g=np.zeros(n,'int32');offset=0
    locked=read(out.parent/'global.json') if (out.parent/'global.json').is_file() else None
    if locked: assert train.tolist()==locked['ids'] and locked['records']==m['inputRows']
    for k,text in enumerate(prompts):
        ids=np.where(y==k)[0]
        if locked:
            labels=np.array(locked['g'])[ids]-offset
            num=labels.max()+1
            assert labels.min()==0
        else:
            labels,num=kmeans(np.rint(pool[ids]*256).astype('float32'),states,device,seed+k)
        g[ids]=labels+offset
        mass=np.bincount(labels,minlength=num)
        roots.append((np.searchsorted(mass.cumsum(),(np.arange(32)+.5)*len(labels)/32)+offset).tolist())
        count.extend(mass.tolist())
        offset+=num
    print(len(prompts),'prompts',offset,'global clusters','min/mean/max support',min(count),round(np.mean(count),2),max(count),flush=True)
    # First and second moments of the latent prototype at a position,
    # followed by a second clustering across the whole corpus.
    dim=code.shape[-1]
    sums=np.zeros((offset,h*w,dim),'float32')
    sq=np.zeros_like(sums)
    for k in range(offset):
        f=code[z[g==k].reshape(-1,h*w)]
        sums[k]=f.mean(0);sq[k]=f.std(0)
    feat=np.concatenate([sums,sq*.55],-1).reshape(offset*h*w,-1)
    rid,R=kmeans(np.rint(feat*128).astype('float32'),prototypes,device,seed+655,12)
    r=rid.reshape(offset,h,w).astype('uint16')
    data=r[g]
    hist=np.bincount(data.ravel().astype('int64')*K+z.ravel(),minlength=K*R).reshape(R,K)
    # Set of candidates per expert. Always report omitted training mass.
    top=min(32,K)
    order=np.argsort(-hist,axis=1,kind='stable')[:,:top]
    qty=np.take_along_axis(hist,order,1)
    support=float(qty.sum()/hist.sum())
    # A luminance bit and the absorbing mask make three neighbor states.
    group=(mean[:,3]>np.median(mean[:,3])).astype('uint8')+1
    print('Experts',R,'retained mass',round(support,7),'single-token',int(((qty>0).sum(1)==1).sum()),'s',round(time.time()-t,1),flush=True)
    out.mkdir(exist_ok=True,parents=True)
    np.savez_compressed(out/'training.npz',z=z,groups=g,assignments=r,classes=group,support=order.astype('uint16'),counts=qty,rows=train,root=np.array(roots,'uint16'))
    write(out/'prior.json',dict(prompts=prompts,root=roots,globalCounts=count,classes=group.tolist(),R=R,K=K,w=w,h=h,top=top,retainedMass=support,seed=seed,training=digest(out/'training.npz'),decoder=digest(bank/'decoder.u8')))
    return r,z
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('input','bank','out'):p.add_argument(k,type=Path)
    p.add_argument('--states',type=int,default=12)
    p.add_argument('--experts',type=int,default=2048)
    p.add_argument('--seed',type=int,default=8402)
    p.add_argument('--device',default='cuda' if torch.cuda.is_available() else 'cpu')
    a=p.parse_args();torch.set_num_threads(1);torch.backends.cuda.matmul.allow_tf32=False
    learn(a.input,a.bank,a.out,a.device,a.states,a.experts,a.seed)
