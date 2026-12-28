"""Fit local conditional masked-patch diffusion to 19.2 million real sites.
Neighbor bins are optimized during training and hard-discretized at inference.
"""
from encode import *
from denoise import MaskScore,contexts
T=16
def setup():
    init(812760)
    torch.backends.cuda.matmul.allow_tf32=False
    corpus=read(PH/'corpus.json')
    z=np.load(PH/'tokens.npy');y=np.load(PH/'conditions.npy')
    assert sha(z)==corpus['tokens'] and sha(y)==corpus['conditions']
    assert corpus['total']==(7389 if PROFILE else 3125)
    t=np.load(PH/'training.npz')
    ids=torch.tensor(t['support'].astype('i4'),device='cuda').long()
    counts=torch.tensor(t['counts'],device='cuda')
    remap=torch.full((MAX_R,K),-100,dtype=torch.short,device='cuda')
    remap.scatter_(1,ids,torch.arange(TOP,device='cuda',dtype=torch.short)[None].expand(MAX_R,-1))
    tg=torch.tensor(z.astype('i4'),device='cuda')
    cond=torch.tensor(y.astype('i4'),device='cuda').flatten()
    labels=remap[cond,tg.flatten()]
    neighbors=F.pad(tg,(1,1,1,1),value=K)
    around=torch.stack([neighbors[:,1:-1,:-2],neighbors[:,1:-1,2:],neighbors[:,:-2,1:-1],neighbors[:,2:,1:-1]],-1).flatten(0,2)
    valid=(labels>=0).nonzero().flatten()
    def batch(n):
        ix=valid[torch.randint(len(valid),(n,),device='cuda')]
        ticks=torch.randint(T,(n,5),device='cuda')
        ns=around[ix]
        return cond[ix],labels[ix].long(),ns.clamp_max(K-1),(ticks[:,1:]<ticks[:,:1])&(ns<K)
    m,b,p=load_book()
    light=torch.tensor((p[b].mean(1)@np.array([.30,.59,.11]))/255,device='cuda',dtype=torch.float32)
    return MaskScore(dict(R=MAX_R,top=TOP),counts).cuda(),batch,light
def fit(steps=15500,bs=8192):
    net,draw,light=setup()
    # A fine brightness hash provides texture information even where
    # every neighbor is on the same side of a global image threshold.
    group=torch.nn.Parameter(.2*(torch.cos(light*21.)+.1*torch.randn_like(light)))
    initial=(group>0).detach().cpu().numpy()
    opt=torch.optim.AdamW([dict(params=net.parameters()),dict(params=[group],lr=.012)],lr=.0045,fused=True)
    scheduler=torch.optim.lr_scheduler.CosineAnnealingLR(opt,steps,eta_min=.00018)
    history=[];start=time.perf_counter()
    for k in range(1,steps+1):
        r,g,n,mask=draw(bs)
        opt.zero_grad(set_to_none=True)
        if k<=steps*.75:
            # Straight-through binary class assignment, exactly two possible visible values.
            z=group[n];y=(z>0).float()+z-z.detach()
            context=torch.stack([(~mask).float(),(1-y)*mask,y*mask],-1).flatten(1)
            logit=net.prior[r]+net.net(torch.cat([net.r(r),context],-1))
        else:logit=net(r,((group[n]>0).long()+1)*mask)
        ce=F.cross_entropy(logit,g)
        ce.backward()
        opt.step()
        with torch.no_grad():group.clamp_(-.8,.8)
        scheduler.step()
        if k==1 or k%2500==0 or k==steps:
            with torch.no_grad():
                nll=F.cross_entropy(net.prior[r],g)
                now=(group>0).cpu().numpy()
                rec=dict(step=k,nll=float(ce),prior=float(nll),visible=int(now.sum()),changed=int((now!=initial).sum()),sec=round(time.perf_counter()-start,2))
                print(rec,flush=True);history.append(rec)
    classes=(group>0).int().detach()+1
    np.savez_compressed(PH/'score.npz',classes=classes.cpu().numpy(),initial=initial,**{k:v.detach().cpu().numpy() for k,v in net.state_dict().items()})
    stats=dict(train=read(PH/'corpus.json')['tokens'],steps=steps,schedule=T,batch=bs,seconds=time.perf_counter()-start,device=torch.cuda.get_device_name(),peak=torch.cuda.max_memory_allocated(),history=history,seed=812760,score=sha((PH/'score.npz').read_bytes()),params=K+sum(h.numel() for h in net.parameters()))
    put(PH/'fit.json',stats)
    print('complete',stats['score'],stats['params'],flush=True)
if __name__=='__main__':fit()
