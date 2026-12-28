"""Order-free, translation-equivariant hand reader with a 9-by-9 native field."""
from stress import data
from network import *

class Local(nn.Module):
    def __init__(self,s):
        super().__init__();self.s=s
        self.net=nn.Sequential(conv(16*s*s,40),conv(40,40),conv(40,32),conv(32,32),nn.Conv2d(32,8*s*s+3,1))
        self.register_buffer('table',t.eye(16))
        self.register_buffer('part_weight',t.tensor([1.,1.,1.,2.,5.,4.,6.,3.]))
        self.register_buffer('point_weight',t.tensor([1.,100.,100.]))
    def forward(self,pix):
        x=self.table[pix.long()].permute(0,3,1,2)
        if self.s==2:x=F.pixel_unshuffle(x,2)
        logits=self.net(x.contiguous(memory_format=t.channels_last)).float()
        parts,peaks=logits.split((8*self.s*self.s,3),1)
        if self.s>1:parts=F.pixel_shuffle(parts,self.s)
        return parts,peaks
    def loss(self,pix,mask,points):
        # A grip label exists only where at least half of the native cell
        # still shows palm ink. Wheel boss and handlebar share a center class.
        parts,peaks=self(pix)
        ij=points[:,:,[1,0]].long()
        fixed=mask.reshape(len(pix),64,self.s,96,self.s)
        hands=((fixed==4).float().mean((2,4))>=.5)
        batch=t.arange(len(pix),device=pix.device)
        goal=t.zeros((len(pix),64,96),dtype=t.long,device=pix.device)
        for j in (2,3):
            y,x=ij[:,j].unbind(1)
            goal[batch,y,x]=hands[batch,y,x].long()
        y,x=ij[:,9].unbind(1)
        # Tip and wheel hub coordinates are both supervised; the third
        # class is evaluated only on car and bike frames.
        goal[batch,y,x]=2
        return F.cross_entropy(parts,mask.long(),weight=self.part_weight)+F.cross_entropy(peaks,goal,weight=self.point_weight)
    def predict(self,pix):
        parts,peaks=self(pix)
        return parts.argmax(1).byte(),peaks.softmax(1)[:,1:]
def fit(s,seed,steps=1400,batch=36):
    dev=device(seed)
    if dev=='cuda':t.cuda.set_per_process_memory_fraction(.09)
    x,y,z=[t.from_numpy(a).to(dev) for a in data(s)]
    model=Local(s).to(device=dev,memory_format=t.channels_last)
    opt=t.optim.AdamW(model.parameters(),lr=.002)
    rate=t.optim.lr_scheduler.OneCycleLR(opt,.002,total_steps=steps,pct_start=.08)
    log=[];start=time.perf_counter()
    for j in range(1,steps+1):
        ix=t.randint(0,len(x),(batch,),device=dev)
        opt.zero_grad(set_to_none=True)
        with t.autocast(device_type=dev,dtype=t.bfloat16,enabled=dev=='cuda'):
            loss=model.loss(x[ix],y[ix],z[ix])
        loss.backward();opt.step();rate.step()
        if j%500==0 or j==steps:log.append(dict(step=j,loss=float(loss.detach().cpu())))
    p=ROOT/f'local-{s}-{seed}.pt'
    t.save(model.state_dict(),p)
    cfg=dict(seed=seed,scale=s,batch=batch,steps=steps,protocol=sha(ROOT/'protocol.json'),source=sha(ROOT/'labels.json'),
             count=len(x),checkpoint=sha(p),images=sha(ROOT/'controls.json'),
             peak=t.cuda.max_memory_reserved() if dev=='cuda' else 0,torch=t.__version__,loss=log)
    save(p.with_suffix('.json'),cfg)
    print('trained',s,seed,round(time.perf_counter()-start,1),cfg['peak'],flush=True)

@t.inference_mode()
def locate_local(s,images,batch=32):
    dev=device(SEEDS[0])
    if dev=='cuda':t.cuda.set_per_process_memory_fraction(.05)
    outputs=[]
    for i,seed in enumerate(SEEDS):
        path=ROOT/f'local-{s}-{seed}.pt'
        assert read(path.with_suffix('.json'))['checkpoint']==sha(path)
        model=Local(s).to(device=dev,memory_format=t.channels_last)
        model.load_state_dict(t.load(path,map_location=dev,weights_only=True));model.eval()
        frames=[]
        for j in range(0,len(images),batch):
            x=t.from_numpy(images[j:j+batch].copy()).to(dev)
            frames.append([v.cpu().numpy() for v in model.predict(x)])
        outputs.append([np.concatenate(q) for q in zip(*frames)])
        del model
    return dict(zip(['masks','peaks'],[np.stack(q) for q in zip(*outputs)]))
if __name__=='__main__':
    if len(sys.argv)>1:fit(*map(int,sys.argv[1:]))
    else:
        for seed in SEEDS:
            for s in (2,1):fit(s,seed)
