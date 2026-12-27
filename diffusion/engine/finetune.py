"""Fine-tune time conditioning on a new discrete noise grid.

The class encoder is frozen. Each training sample uses the full forward
corruption process on a newly drawn clean, augmented 5-pixel cross.
"""
import sys,argparse,json,time
from pathlib import Path
import numpy as np
import torch
import torch.nn.functional as F
HOME=Path(__file__).resolve().parents[1]
def configure(m,steps,masks=None):
    m.T=steps
    m.MASKS=masks or [8,4]*(steps//2)
    assert len(m.MASKS)==steps
    m.alpha=torch.cos(torch.linspace(0,np.pi/2,steps+1))**2
    m.alpha[0]=1.
    m.alpha[-1]=0.
def fit(args):
    sys.path.insert(0,str(HOME/args.base))
    import learn as m
    torch.set_num_threads(args.threads)
    torch.manual_seed(args.seed)
    configure(m,args.steps)
    net=m.load()
    data=m.Set()
    opt=torch.optim.AdamW(net.parameters(),lr=args.lr,weight_decay=.0001)
    sched=torch.optim.lr_scheduler.CosineAnnealingLR(opt,args.updates,eta_min=.00004)
    valid=data.batch(65536,False)
    out=Path(args.out);out.mkdir(exist_ok=True,parents=True)
    start=time.time()
    before=m.evaluate(net,valid)
    print('Base',args.base,args.steps,before,flush=True)
    net.train()
    for i in range(1,args.updates+1):
        inp,y=data.batch(4096)
        loss=F.cross_entropy(net(*inp),y)
        opt.zero_grad(set_to_none=True)
        loss.backward();opt.step();sched.step()
        if i==1 or i%250==0 or i==args.updates:
            values=m.evaluate(net,valid)
            print('step',i,'prior / learned / accuracy',*[round(v,6) for v in values],round(time.time()-start,1),'s',flush=True)
    net.eval()
    np.savez_compressed(out/'score.npz',**{k:v.detach().numpy() for k,v in net.state_dict().items()})
    perf={k:m.evaluate(net,data.batch(65536,False,k)) for k in ['objects','scenes']}
    metrics=dict(base=args.base,steps=args.steps,seed=args.seed,masks=m.MASKS,alpha=m.alpha.tolist(),
          updates=args.updates,lr=args.lr,draws=args.updates*4096,initial=before,final=values,**perf)
    (out/'fit.json').write_bytes((json.dumps(metrics,indent=2)+'\n').encode())
    print('Finished',metrics,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('base',choices=['ultra','prism'])
    p.add_argument('out')
    p.add_argument('--seed',type=int,default=807163)
    p.add_argument('--steps',type=int,default=16)
    p.add_argument('--updates',type=int,default=3200)
    p.add_argument('--lr',type=float,default=.00051)
    p.add_argument('--threads',type=int,default=4)
    fit(p.parse_args())
