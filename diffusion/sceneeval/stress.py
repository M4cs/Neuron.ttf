"""An additional geometry-only reader fit to clean + controlled poses."""
from fault import controlled
from network import *
import gzip

class Stress(nn.Module):
    def __init__(self,s):
        super().__init__();self.s=s
        self.geo=Geometry(s)
        self.register_buffer('table',t.eye(16))
        self.register_buffer('weight',t.tensor([1.,2.,2.5,2.,7.,4.,6.,5.]))
    def forward(self,pix):
        x=self.table[pix.long()].permute(0,3,1,2)
        if self.s==2:x=F.pixel_unshuffle(x,2)
        return self.geo(x.contiguous(memory_format=t.channels_last))
    def loss(self,pix,labels,points):
        mask,heat=self(pix)
        pos=points[:,:,1].long()*96+points[:,:,0]
        return 2*F.cross_entropy(mask,labels.long(),weight=self.weight)+F.cross_entropy(heat.transpose(1,2),pos)
    def predict(self,pix):
        seg,heat=self(pix);ind=heat.argmax(-1)
        return seg.argmax(1).byte(),t.stack([ind%96,ind//96],-1).short()

def data(s):
    pixels=controlled(s,'train')
    config=read(ROOT/'labels.json')[str(s)]
    assert config['train']==len(pixels)
    def buf(kind,key):
        blob=gzip.decompress((ROOT/f'{kind}-{s}.gz').read_bytes())
        assert hashlib.sha256(blob).hexdigest()==config[key]
        return np.frombuffer(blob,dtype=np.uint8).copy()
    masks=buf('targets','masks').reshape(pixels.shape)
    anchors=buf('anchors','points').reshape(len(pixels),4,len(PARTS),2)
    _,(_,true_m,_,true_p)=arrays(s,'train')
    assert np.array_equal(true_m,masks[:,0]) and np.array_equal(true_p,anchors[:,0])
    return [v.reshape(-1,*v.shape[2:]) for v in (pixels,masks,anchors)]

def fit(s,seed,steps=1700,batch=40):
    dev=device(seed)
    if dev=='cuda':t.cuda.set_per_process_memory_fraction(.09)
    x,y,z=[t.from_numpy(a).to(dev) for a in data(s)]
    model=Stress(s).to(device=dev,memory_format=t.channels_last)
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
    p=ROOT/f'stress-{s}-{seed}.pt'
    t.save(model.state_dict(),p)
    cfg=dict(seed=seed,scale=s,batch=batch,steps=steps,protocol=sha(ROOT/'protocol.json'),source=sha(ROOT/'labels.json'),
             count=len(x),checkpoint=sha(p),images=sha(ROOT/'controls.json'),
             peak=t.cuda.max_memory_reserved() if dev=='cuda' else 0,torch=t.__version__,loss=log)
    save(p.with_suffix('.json'),cfg)
    print('trained',s,seed,round(time.perf_counter()-start,1),cfg['peak'],flush=True)

@t.inference_mode()
def locate(s,images,batch=32):
    dev=device(SEEDS[0])
    if dev=='cuda':t.cuda.set_per_process_memory_fraction(.045)
    outputs=[]
    for i,seed in enumerate(SEEDS):
        path=ROOT/f'stress-{s}-{seed}.pt'
        assert read(path.with_suffix('.json'))['checkpoint']==sha(path)
        model=Stress(s).to(device=dev,memory_format=t.channels_last)
        model.load_state_dict(t.load(path,map_location=dev,weights_only=True));model.eval()
        frames=[]
        for j in range(0,len(images),batch):
            x=t.from_numpy(images[j:j+batch].copy()).to(dev)
            frames.append([v.cpu().numpy() for v in model.predict(x)])
        outputs.append([np.concatenate(q) for q in zip(*frames)])
        del model
    return dict(zip(['masks','points'],[np.stack(q) for q in zip(*outputs)]))
if __name__=='__main__':
    if len(sys.argv)>1:fit(*map(int,sys.argv[1:]))
    else:
        for seed in SEEDS:
            for s in (2,1):fit(s,seed)
