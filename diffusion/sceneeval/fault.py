"""Separate image-only intervention reader. Training rows only."""
from network import *
class Contact(nn.Module):
    def __init__(self,s):
        super().__init__()
        self.model=Reader(16*s*s,[4],spatial=True)
        self.register_buffer('table',t.eye(16))
        self.s=s
    def forward(self,x):
        a=self.table[x.long()].permute(0,3,1,2)
        if self.s==2:a=F.pixel_unshuffle(a,2)
        return self.model(a)[0]
def controlled(s,split):
    spec=read(ROOT/'controls.json')
    assert spec[split]==ids(split).tolist()
    f=ROOT/f'controls-{s}.u8'
    row=spec['scales'][str(s)]
    assert sha(f)==row['sha256']
    candidates=np.memmap(f,mode='r',dtype='u1',shape=tuple(row['shape']))
    n=len(spec['train'])
    raw=candidates[:n] if split=='train' else candidates[n:]
    clean=arrays(s,split)[1][0]
    return np.concatenate([clean[:,None],raw],1)
def fit(s,seed,steps=1300,batch=48):
    dev=device(seed)
    if dev=='cuda':t.cuda.set_per_process_memory_fraction(.043)
    fields=controlled(s,'train')
    data=t.from_numpy(fields).to(dev)
    model=Contact(s).to(device=dev,memory_format=t.channels_last)
    opt=t.optim.AdamW(model.parameters(),lr=.002)
    rate=t.optim.lr_scheduler.OneCycleLR(opt,.002,total_steps=steps,pct_start=.08)
    log=[];start=time.perf_counter()
    for j in range(1,steps+1):
        ix=t.randint(0,len(data),(batch,),device=dev);labels=t.randint(4,(batch,),device=dev)
        opt.zero_grad(set_to_none=True)
        with t.autocast(device_type=dev,dtype=t.bfloat16,enabled=dev=='cuda'):
            loss=F.cross_entropy(model(data[ix,labels]),labels)
        loss.backward();opt.step();rate.step()
        if j%400==0 or j==steps:
            log.append(dict(step=j,loss=float(loss.detach().cpu())))
    p=ROOT/f'fault-{s}-{seed}.pt'
    t.save(model.state_dict(),p)
    cfg=dict(seed=seed,scale=s,batch=batch,steps=steps,source=sha(ROOT/'controls.json'),
             count=len(fields),checkpoint=sha(p),data=hashlib.sha256(fields.tobytes()).hexdigest(),
             peak=t.cuda.max_memory_reserved() if dev=='cuda' else 0,torch=t.__version__,loss=log)
    save(p.with_suffix('.json'),cfg)
    print('trained',s,seed,round(time.perf_counter()-start,1),cfg['peak'],flush=True)
if __name__=='__main__':
    if len(sys.argv)>1:fit(*map(int,sys.argv[1:]))
    else:
        for seed in SEEDS:
            for s in (2,1):fit(s,seed)
