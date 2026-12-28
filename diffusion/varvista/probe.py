"""Train-only CPU classifier, randomly initialized. Independent of screening and teacher.
Run --train alongside the approved teacher fit, then --score after both models freeze.
"""
from metrics import BASE,sha,read,dump,classes,frozen,ref,pool,acc,os,np
import math,time,argparse,torch
from torch import nn
from torch.nn import functional as F

SEED=282831
STEPS=1800
BATCH=64
CKPT=BASE/'probe.pt'
PROOF=BASE/'probe-fit.json'
OUTPUT=BASE/'probe-test.json'
LUMA=torch.tensor([.299,.587,.114])[None,:,None,None]
def setup():
    torch.set_num_threads(1)
    torch.manual_seed(SEED)
def model(n):
    layers=[]
    c0=3
    for c,s in ((24,1),(32,2),(32,1),(48,2),(64,1),(96,2),(128,1)):
        layers.extend([nn.Conv2d(c0,c,3,stride=s,padding=1,bias=False),nn.BatchNorm2d(c),nn.SiLU()])
        c0=c
    return nn.Sequential(*layers,nn.AdaptiveAvgPool2d(1),nn.Flatten(),nn.Dropout(.2),nn.Linear(c0,n)).to(memory_format=torch.channels_last)
def base(x):
    return torch.from_numpy(pool(x,2)/64.-2.).permute(0,3,1,2)
def gray(x):return (x*LUMA).sum(1,keepdim=True).expand_as(x)
def scramble(x):
    # Stable independent permutations of the 24 square tiles in each sample.
    n=len(x)
    z=x.reshape(n,3,4,8,6,8).permute(0,2,4,1,3,5).reshape(n,24,3,8,8)
    perms=torch.rand(n,24,generator=torch.Generator().manual_seed(SEED+31)).argsort(1)
    return z[torch.arange(n)[:,None],perms].reshape(n,4,6,3,8,8).permute(0,3,1,4,2,5).reshape(n,3,32,48)
def augment(x,u,v):
    r=torch.rand((9,len(x),1,1))*2-1
    scale=.88+.16*r[0]
    tilt=.13*r[1]
    grid=torch.stack([(u*torch.sign(r[2])+v*tilt)*scale+.11*r[3],
                      (v-u*tilt)*scale+.11*r[4]],3)
    z=F.grid_sample(x,grid,padding_mode='reflection',align_corners=False)
    z=torch.where((r[5]<-.2)[:,None],gray(z),z)
    z=z*(1+.22*r[6][:,None])+.23*r[7][:,None]
    return z.contiguous(memory_format=torch.channels_last)
def train():
    setup()
    if PROOF.exists() or CKPT.exists() or (BASE/'frozen.json').exists():raise RuntimeError('One train-only fit per experiment')
    meta=read(BASE/'provenance.json')
    labels=classes()
    rows,y,x=ref('train')
    images=base(x)
    del x
    cnt=np.bincount(y)
    p=1./(len(cnt)*cnt[y])
    rng=np.random.default_rng(SEED)
    draw=torch.tensor(rng.choice(len(y),size=(STEPS,BATCH),replace=True,p=p),dtype=torch.long)
    targets=torch.from_numpy(y).long()
    net=model(len(labels))
    optimizer=torch.optim.AdamW(net.parameters(),lr=.0025,weight_decay=.012)
    u,v=torch.meshgrid((torch.arange(32)+.5)/16-1,(torch.arange(48)+.5)/24-1,indexing='ij')[::-1]
    started=time.monotonic()
    trace=[];n=0;losses=hits=0.
    for i,ids in enumerate(draw,1):
        features=augment(images[ids],u,v)
        t=targets[ids]
        lr=.0025*min(1,.1+i/100)*(.04+.96*.5*(1+math.cos(math.pi*i/STEPS)))
        optimizer.param_groups[0]['lr']=lr
        optimizer.zero_grad(set_to_none=True)
        out=net(features)
        loss=F.cross_entropy(out,t,label_smoothing=.05)
        loss.backward()
        optimizer.step()
        n+=1
        losses+=float(loss.detach());hits+=float((out.detach().argmax(1)==t).float().mean())
        if i in (1,25,50) or i%100==0 or i==STEPS:
            record=dict(step=i,elapsed=round(time.monotonic()-started,2),trainLoss=round(losses/n,5),trainAccuracy=round(hits/n,5))
            trace.append(record);print(record,flush=True)
            if not math.isfinite(losses):raise RuntimeError('Nonfinite probe loss')
            losses=hits=0.;n=0
    torch.save(dict(labels=labels,model=net.eval().state_dict()),CKPT)
    digest=sha(CKPT.read_bytes())
    dump(PROOF,dict(probe=digest,step=STEPS,seed=SEED,labels=labels,trainingOnly=True,batch=BATCH,
       trainHash={s:meta['training'][s]['trainHash'] for s in ('flowers','commons')},
       orderHash=sha(draw.numpy()),trace=trace,rows=len(y),parameters=sum(p.numel() for p in net.parameters())))
    print('Frozen probe',digest)
@torch.inference_mode()
def classify(net,x):
    out=[]
    for part in x.split(BATCH):
        p=net(part.contiguous(memory_format=torch.channels_last))
        f=net(part.flip(3).contiguous(memory_format=torch.channels_last))
        out.append((p+f)*.5)
    return torch.cat(out).argmax(1).numpy()
def evaluate(net,x,y,n):
    x=base(x)
    preds={k:classify(net,z) for k,z in [('rgb',x),('gray',gray(x)),('scrambled',scramble(x))]}
    result={k:acc(y,z,n) for k,z in preds.items()}
    result['rgbVsGray']=round(float((preds['rgb']==preds['gray']).mean()),5)
    return result,preds
def score():
    setup()
    state=frozen()
    proof=read(PROOF)
    if OUTPUT.exists():raise RuntimeError('Probe evaluation already recorded')
    assert proof['probe']==sha(CKPT.read_bytes())
    weights=torch.load(CKPT,map_location='cpu',weights_only=True)
    names=classes();n=len(names)
    assert tuple(proof['labels'])==names==tuple(weights['labels'])
    net=model(n)
    net.load_state_dict(weights['model']);net.eval()
    def metrics(r):return {k:v['balanced'] for k,v in r.items() if isinstance(v,dict)}
    bank={}
    rows,y,x=ref('train')
    labels=[]
    rng=np.random.default_rng(SEED+4)
    for i in range(n):
        ids=np.flatnonzero(y==i)
        labels.extend(rng.choice(ids,size=min(len(ids),64),replace=False).tolist())
    bank['train'],_=evaluate(net,x[labels],y[labels],n)
    del x
    rows,hy,hx=ref('test')
    bank['test'],held=evaluate(net,hx,hy,n)
    del hx
    print('Probe held',metrics(bank['test']))
    with np.load(BASE/'samples.npz',allow_pickle=False) as z:
        x,y,guide,seeds=(z[k] for k in ('pix','labels','guidance','seeds'))
        assert tuple(z['classes'])==names
    assert read(BASE/'postfit.json')['generated']['samples']==sha(x)
    pred={};scores={}
    for g in np.unique(guide):
        mask=guide==g
        scores[str(g)],pred[str(g)]=evaluate(net,x[mask],y[mask],n)
        print('Probe generated',g,metrics(scores[str(g)]))
    def boot(z,y,seeds):
        # All classes share each initial noise seed. Preserve the matched unit.
        per=np.array([np.mean(z[seeds==s]==y[seeds==s]) for s in np.unique(seeds)])
        rng=np.random.default_rng(SEED+1)
        lo,hi=np.quantile(rng.choice(per,(2000,len(per)),replace=True).mean(1),[.025,.975])
        return dict(mean=float(per.mean()),lo=float(lo),hi=float(hi))
    intervals={}
    for g in np.unique(guide):
        mask=guide==g
        intervals[str(g)]={k:boot(v,y[mask],seeds[mask]) for k,v in pred[str(g)].items()}
    np.savez(BASE/'probe-predictions.npz',labels=y,held=hy,guide=guide,seeds=seeds,
           **{'test-'+k:v for k,v in held.items()},**{k+'-'+g:v for g,preds in pred.items() for k,v in preds.items()})
    dump(OUTPUT,dict(probe=proof['probe'],teacher=state['teacher'],classes=names,reference=bank,generated=scores,intervals=intervals))
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    choices=parser.add_mutually_exclusive_group(required=True)
    choices.add_argument('--train',action='store_true')
    choices.add_argument('--score',action='store_true')
    args=parser.parse_args()
    if args.train:train()
    else:score()
