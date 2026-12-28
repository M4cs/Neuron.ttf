"""Does a matching rim survive independently of the sky?"""
from network import *
class Shine(nn.Module):
    def __init__(self,s):
        super().__init__();self.s=s
        self.heads=nn.ModuleList([Reader(16,[3]) for _ in (1,2)])
        self.register_buffer('onehot',t.eye(16));self.register_buffer('role',t.tensor(ROLES))
    def forward(self,pix,mask):
        roles=self.role[mask.long()]
        src=self.onehot[pix.long()].permute(0,3,1,2)
        return t.stack([branch(F.avg_pool2d(src*(roles==i+1)[:,None],self.s))[0] for i,branch in enumerate(self.heads)],1)
def fit(s,seed,steps=1000,batch=44):
    dev=device(seed)
    if dev=='cuda':t.cuda.set_per_process_memory_fraction(.05)
    labels,raw=arrays(s,'train')
    x,m,y=[t.from_numpy(a).to(dev) for a in raw[:3]]
    goal=y[:,FIELDS.index('light')]
    model=Shine(s).to(device=dev,memory_format=t.channels_last)
    opt=t.optim.AdamW(model.parameters(),lr=.002)
    rate=t.optim.lr_scheduler.OneCycleLR(opt,.002,total_steps=steps,pct_start=.08)
    log=[];start=time.perf_counter()
    for j in range(1,steps+1):
        ix=t.randint(0,len(x),(batch,),device=dev)
        opt.zero_grad(set_to_none=True)
        with t.autocast(device_type=dev,dtype=t.bfloat16,enabled=dev=='cuda'):
            logits=model(x[ix],m[ix])
            loss=sum(F.cross_entropy(l,goal[ix]) for l in logits.unbind(1))
        loss.backward();opt.step();rate.step()
        if j%400==0 or j==steps:
            log.append(dict(step=j,loss=float(loss.detach().cpu())))
    p=ROOT/f'shine-{s}-{seed}.pt'
    t.save(model.state_dict(),p)
    cfg=dict(seed=seed,scale=s,batch=batch,steps=steps,protocol=sha(ROOT/'protocol.json'),
             count=len(x),checkpoint=sha(p),inputs=[hashlib.sha256(r.tobytes()).hexdigest() for r in raw[:3]],
             peak=t.cuda.max_memory_reserved() if dev=='cuda' else 0,torch=t.__version__,loss=log)
    save(p.with_suffix('.json'),cfg)
    print('trained',s,seed,round(time.perf_counter()-start,1),cfg['peak'],flush=True)
@t.inference_mode()
def relit(s,images,masks,batch=32):
    dev=device(SEEDS[0])
    if dev=='cuda':t.cuda.set_per_process_memory_fraction(.045)
    outputs=[]
    for i,seed in enumerate(SEEDS):
        path=ROOT/f'shine-{s}-{seed}.pt'
        assert read(path.with_suffix('.json'))['checkpoint']==sha(path)
        model=Shine(s).to(device=dev,memory_format=t.channels_last)
        model.load_state_dict(t.load(path,map_location=dev,weights_only=True));model.eval()
        scores=[]
        for j in range(0,len(images),batch):
            x=t.from_numpy(images[j:j+batch].copy()).to(dev)
            m=t.from_numpy(masks[i,j:j+batch].copy()).to(dev)
            scores.append(model(x,m).softmax(-1).cpu().numpy())
        outputs.append(np.concatenate(scores))
        del model
    return np.stack(outputs)
if __name__=='__main__':
    if len(sys.argv)>1:fit(*map(int,sys.argv[1:]))
    else:
        for seed in SEEDS:
            for s in (2,1):fit(s,seed)
