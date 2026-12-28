"""Separate reader of training-only deviations in attachment and layering."""
from train import *
class Contact(nn.Module):
    def __init__(self,s):
        super().__init__()
        self.head=Reader(16*s*s,[3])
        self.register_buffer('eye',t.eye(16))
        self.s=s
    def forward(self,pixels):
        x=self.eye[pixels.long()].permute(0,3,1,2)
        if self.s==2:x=F.pixel_unshuffle(x,2)
        return self.head(x.contiguous(memory_format=t.channels_last))[0]
def control_data(s):
    m=read(ROOT/'controls.json')
    ids=np.array([r['id'] for r in m['rows']])
    ref,fit=select()
    assert set(ids.tolist()).issubset(fit.tolist())
    keep=np.array([r['calibration'] for r in m['rows']])
    path=ROOT/f'controls-{s}.u8'
    spec=m['scales'][str(s)]
    assert digest(path)==spec['sha256']
    controls=np.memmap(path,dtype=np.uint8,mode='r',shape=tuple(spec['shape']))
    complete=np.concatenate([inputs(s)[ids,None],controls],axis=1)
    return ids,keep,complete
def run(s,seed,steps=1500,batch=32):
    dev=device(seed)
    if dev=='cuda':
        t.cuda.set_per_process_memory_fraction(.035)
    ids,hold,all_pixels=control_data(s)
    images=t.from_numpy(all_pixels[~hold]).to(dev)
    model=Contact(s).to(device=dev,memory_format=t.channels_last)
    opt=t.optim.AdamW(model.parameters(),lr=.002)
    sched=t.optim.lr_scheduler.OneCycleLR(opt,.002,total_steps=steps,pct_start=.08)
    start=time.perf_counter()
    for step in range(steps):
        i=t.randint(0,len(images),(batch,),device=dev)
        cls=t.randint(0,3,(batch,),device=dev)
        opt.zero_grad(set_to_none=True)
        with t.autocast(device_type=dev,dtype=t.bfloat16,enabled=dev=='cuda'):
            logits=model(images[i,cls])
            loss=F.cross_entropy(logits,cls)
        loss.backward();opt.step();sched.step()
    model.eval()
    e=t.from_numpy(all_pixels[hold].reshape(-1,64*s,96*s))
    with t.inference_mode(): logits=t.cat([model(x.to(dev)).cpu() for x in e.split(batch)])
    rates=logits.argmax(-1).reshape(-1,3).numpy()
    confusion=[np.bincount(rates[:,i],minlength=3).tolist() for i in range(3)]
    file=ROOT/f'fault-{s}-{seed}.pt'
    t.save(model.state_dict(),file)
    stats=dict(scale=s,seed=seed,steps=steps,batch=batch,calibration=int(hold.sum()),train=int((~hold).sum()),
               classes=['clean','offset','front'],confusion=confusion,
               peak_reserved_bytes=t.cuda.max_memory_reserved() if dev=='cuda' else 0,
               checkpoint=digest(file),controls=digest(ROOT/'controls.json'))
    store(ROOT/f'fault-{s}-{seed}.json',stats)
    print(s,seed,confusion,stats['peak_reserved_bytes'],round(time.perf_counter()-start,1),flush=True)
if __name__=='__main__':
    for seed in read(ROOT/'protocol.json')['probe_seeds']:
        for scale in (1,2): run(scale,seed)
