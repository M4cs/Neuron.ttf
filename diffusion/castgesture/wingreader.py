"""Separate, offline wing-specific classifier with central pixels only."""
from study import *
from readers import Contact,SEEDS,torch
from preview import decode
from torch import nn
import time
def data(s,train=False):
    base='train-wings' if train else 'wings'
    meta=read(ROOT/f'{base}.json')
    path=ROOT/f'{base}-{s}.u8'
    assert sha(path)==meta['scales'][str(s)]['sha256']
    tags,_,idx,_=only_train()
    if train:assert np.array_equal(np.asarray(meta['ids']),idx[column(tags,'action')=='flying'])
    else:assert not set(meta['ids']).intersection(set(idx))
    fields=np.memmap(path,mode='r',dtype='u1',shape=tuple(meta['scales'][str(s)]['shape']))
    return fields.reshape(-1,64*s,96*s),meta['ids']
def middle(s,a):
    # Cropping is for the discriminator only. Exclude image borders so
    # clipped displaced tips alone cannot solve the classification task.
    return a[:,6*s:54*s,20*s:76*s]
def train(s,seed,dev,steps=900):
    torch.manual_seed(seed)
    batch=56
    pix,ids=data(s,True)
    x=torch.from_numpy(middle(s,pix).copy()).to(dev)
    model=Contact(s).to(device=dev,memory_format=torch.channels_last)
    opt=torch.optim.AdamW(model.parameters(),lr=.002)
    rate=torch.optim.lr_scheduler.OneCycleLR(opt,.002,total_steps=steps,pct_start=.08)
    for it in range(steps):
        ix=torch.randint(len(x),(batch,),device=dev)
        opt.zero_grad(set_to_none=True)
        with torch.autocast(device_type=dev,dtype=torch.bfloat16,enabled=dev=='cuda'):
            loss=nn.functional.cross_entropy(model(x[ix]),ix%3)
        loss.backward();opt.step();rate.step()
    dest=ROOT/f'mount-{s}-{seed}.pt'
    torch.save(model.state_dict(),dest)
    cfg=dict(seed=seed,steps=steps,batch=batch,checkpoint=sha(dest),training=sha(ROOT/f'train-wings-{s}.u8'),
              source_ids=hashlib.sha256(np.array(ids,'<u4').tobytes()).hexdigest(),count=len(ids),torch=torch.__version__)
    save(dest.with_suffix('.json'),cfg)
    return model.eval()
def loaded(s,seed,dev):
    dest=ROOT/f'mount-{s}-{seed}.pt'
    cfg=read(dest.with_suffix('.json'))
    assert cfg['checkpoint']==sha(dest)
    m=Contact(s);m.load_state_dict(torch.load(dest,map_location='cpu',weights_only=True))
    return m.eval().to(device=dev,memory_format=torch.channels_last)
def classify(s,pixels,dev,readers):
    a=middle(s,pixels)
    with torch.inference_mode():
        def scores(net):
            return torch.cat([net(x.to(dev)).softmax(1).cpu() for x in torch.from_numpy(a.copy()).split(56)]).numpy()
        return np.stack([scores(m) for m in readers])
def summary(y):
    votes=y.argmax(-1)
    q=y.mean(0)
    return dict(count=q.shape[0],hits=np.bincount(q.argmax(-1),minlength=3).tolist(),
                mean_attached=float(q[:,0].mean()),unanimous=int((votes==votes[0]).all(0).sum()))
def generated(directory,s,dev,readers):
    tags=rows(directory/'plans.jsonl')
    z=np.load(directory/'sample.npz')['z'];frames=[];batches={}
    for j,r in enumerate(tags):
        if r['case']!=5:continue
        for tape,condition in enumerate(['fixed','varied']):
            for design in ['all',r['tags']['design']]:
                key='/'.join((r['version'],condition,design));batches.setdefault(key,[]).append(len(frames))
            frames.append(z[j,tape])
    probs=classify(s,decode(np.stack(frames),s),dev,readers)
    return {k:summary(probs[:,v]) for k,v in batches.items()}
def evaluate(s,dev,readers):
    art,ids=data(s)
    ref=rows(ART/'out/rows.jsonl')
    source=classify(s,art,dev,readers)
    controls={}
    for k in ('calibration','test_action','lop','harespring','velvet'):
        chosen=np.flatnonzero([ref[i]['split']==k or ref[i]['design']==k for i in ids])
        controls[k]=[summary(source[:,3*chosen+i]) for i in range(3)]
    free=np.fromfile(EV/f'wide/shaped-{s}.u8',dtype='u1').reshape(-1,64*s,96*s)
    q=rows(EV/'wide/shaped.jsonl')
    chosen=np.arange(5*32,6*32)
    y=classify(s,free[chosen],dev,readers)
    tested={k:summary(y[:,[k=='all' or q[i]['design']==k for i in chosen]]) for k in ('all','lop','velvet','harespring')}
    new=generated(ROOT,s,dev,readers)
    print(s,'held',[(v['hits']) for v in controls['test_action']],'lop',[(v['hits']) for v in controls['lop']],'wide',tested['lop'],'projected',new['projected/varied/lop'],flush=True)
    return dict(controls=controls,wide=tested,new=new)
def main():
    dev=hardware();stats={};t=time.perf_counter()
    fn=train if '--train' in sys.argv else loaded
    for s in (2,1):
        models=[]
        for seed in SEEDS:
            models.append(fn(s,seed,dev))
            print(s,seed,'elapsed',round(time.perf_counter()-t,1),flush=True)
        stats[s]=evaluate(s,dev,models)
    peak=int(torch.cuda.max_memory_reserved()) if dev=='cuda' else 0
    save(ROOT/'mount.json',dict(scales=stats,peak=peak,seeds=SEEDS))
if __name__=='__main__':main()
