"""Train a shared denoiser over 359 million dense sites without materializing neighborhoods."""
from varfine import *
import torch.nn.functional as F
def dataset(d):
    x=np.load(BASELINE/'training.npz')
    assert np.array_equal(x['groups'],np.arange(58424))
    x=x['assignments'][:50000]
    plus=np.load(d/'train-fields.npz')['r']
    h=Fine(d.name)
    y=np.empty((58424,64,96),dtype='<u2')
    for k in range(0,len(x),512):y[k:k+len(x[k:k+512])]=h.assign(x[k:k+512])
    y[50000:]=plus
    assert y.max()<R
    z=np.memmap(SITE/'codes.u16',mode='r',dtype='<u2').reshape(-1,64,96)
    assert z.shape==y.shape and z.max()<K
    support,counts=histogram(z,y,R,K)
    print('Unused conditions',int((counts[:,0]==0).sum()),'retained mass',counts.sum()/z.size,flush=True)
    missing=np.flatnonzero(counts[:,0]==0)
    assert len(missing)<10
    # Four unused conditional centroids back off to their learned code.
    # No extra target data or held labels are consulted.
    for j in missing:
        support[j,0]=j;counts[j,0]=1
    m=get(d/'prior.json')
    m.update(fallbackConditions=missing.tolist())
    # Keep the sufficient statistics with a hash of the *ordered* training
    # fields. The 359M individual assignments can be regenerated.
    np.savez_compressed(d/'training.npz',support=support,counts=counts,assignmentsHash=sha256(y).hexdigest(),labelsHash=digest(SITE/'codes.u16'))
    m.update(training=digest(d/'training.npz'),retainedMass=(counts.sum()-len(missing))/z.size)
    put(d/'prior.json',m)
    return y,z
def fit(d,total=13500,batch=4096,steps=8,seed=2267):
    torch.manual_seed(seed);torch.set_num_threads(1)
    torch.backends.cuda.matmul.allow_tf32=False
    start=time.perf_counter()
    y,z=dataset(d)
    m,arr,net=denoise.load(d)
    remap=np.full((R,K),-100,'i2')
    remap[np.arange(R)[:,None],arr['support']]=np.where(arr['counts']>0,np.arange(32),-100)
    remap=torch.tensor(remap,device='cuda').long()
    net=net.cuda()
    cond=torch.as_tensor(y.astype('i4'),device='cuda').flatten()
    real=torch.as_tensor(z.astype('i4'),device='cuda').flatten()
    cls=torch.tensor([*m['classes'],0],device='cuda')
    area=64*96
    def sample(n):
        i=torch.randint(len(cond),(n,),device='cuda')
        v=cond[i].long()
        goal=remap[v,real[i].long()]
        x=i%96;b=i%area
        vis=torch.stack([x>0,x<95,b>=96,b<area-96],1)
        nb=(i[:,None]+offset).clamp_(0,len(cond)-1)
        ticks=torch.randint(steps,(n,5),device='cuda')
        return v,goal,cls[real[nb].long()]*(vis&(ticks[:,1:]<ticks[:,:1]))
    offset=torch.tensor([-1,1,-96,96],device='cuda')
    opt=torch.optim.AdamW(net.parameters(),lr=.003,fused=True)
    scheduler=torch.optim.lr_scheduler.CosineAnnealingLR(opt,total,eta_min=.00018)
    history=[];t=time.perf_counter()
    print('Fitting',z.shape,z.size,flush=True)
    for k in range(1,total+1):
        v,truth,c=sample(batch)
        logits=net(v,c)
        loss=F.cross_entropy(logits,truth)
        opt.zero_grad(set_to_none=True);loss.backward();opt.step();scheduler.step()
        if k in (1,total) or not k%500:
            with torch.no_grad():
                v,truth,c=sample(131072)
                base=F.cross_entropy(net.prior[v],truth)
                full=F.cross_entropy(net(v,c),truth)
                record={'step':k,'resampledTrain':float(full),'prior':float(base)}
                history.append(record)
                print(record,round(time.perf_counter()-t,2),'s',flush=True)
    output={k:v.detach().cpu().numpy() for k,v in net.named_parameters()}
    np.savez_compressed(d/'weights.npz',**output)
    put(d/'fit.json',dict(steps=steps,batch=batch,updates=total,seed=seed,torch=str(torch.__version__),count=sum(v.size for v in output.values()),history=history))
    put(d/'cost.json',dict(learnerSeconds=time.perf_counter()-start,samplerSeconds=time.perf_counter()-t,training=len(z),
         peakAllocated=torch.cuda.max_memory_allocated(),gpu=torch.cuda.get_device_name(),updates=total,sites=int(z.size)))
def program(d,temp=.48):
    assert not (d/'freeze.json').exists()
    if not (d/'fit.json').exists():fit(d)
    denoise.export(SimpleNamespace(dir=d,temperature=temp,check=False,levels=8))
if __name__=='__main__':program(OUT/'varfine')
