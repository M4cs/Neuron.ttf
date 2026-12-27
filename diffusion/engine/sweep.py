"""Numerical posterior calibration for Neuron's 8/16-step networks.

Lower identical continuous scores at several sampling temperatures. A
temperature affects the inferred clean-symbol distribution only. It cannot
change the learned features, silhouettes, geometry or transition schedule.
"""
from pathlib import Path
import argparse,sys,json,time
import numpy as np
import torch
from finetune import configure,HOME

def settings(temp,steps):
    return {
        'base':[temp]*steps,
        'anneal':[round(temp-(temp-.27)*(k/(steps-1))**2,6) for k in range(steps)],
        'steady':[.37]*steps,
        'cool':[.265]*steps,
        'cold':[.16]*steps,
        'ramp':[round(temp-(temp-.165)*(k/(steps-1))**.68,6) for k in range(steps)]
    }
@torch.inference_mode()
def lower(m,net,schedules,fn,adaptive=None):
    r=torch.arange(m.CONTEXTS)[:,None]
    obs=torch.cat([r%m.C,(r//m.C//(2**torch.arange(4)))%2],1)
    obs=obs.repeat(m.CONDITIONS,1)
    loc=torch.arange(m.CONDITIONS).repeat_interleave(m.CONTEXTS)
    peak=net.prior(net.cond(loc)).softmax(1).amax(1,keepdim=True)
    for t in range(m.T,0,-1):
        a,b=m.alpha[t],m.alpha[t-1]
        previous=m.q(b)
        transition=m.q(a/b)
        post=previous[None,:,:]*transition.T[obs[:,0]][:,None,:]
        post/=post.sum(2,keepdims=True)
        chunks=[]
        for i in range(0,len(loc),16384):
            x=obs[i:i+16384]
            chunks.append(net(loc[i:i+len(x)],x,a.expand(len(x),1)))
        logits=torch.cat(chunks)
        evidence=torch.log(a*net.hot[obs[:,0]]+(1-a)/m.C)
        for name,temps in schedules.items():
            temperature=temps[m.T-t]
            if adaptive and name in adaptive:
                low,high,t0=adaptive[name]
                # Admit more entropy where class assignment is ambiguous.
                # The shaper still draws from one exact compiled distribution.
                temperature=temperature+((high-peak)/(high-low)).clamp(0,1)*(t0-temperature)
            clean=((logits-evidence)/temperature+evidence).softmax(1)
            prev=(clean[:,:,None]*post).sum(1)
            cdf=(prev.cumsum(-1)[:,:-1]*m.BINS).round().clamp(0,m.BINS).byte().numpy()
            assert not np.any(cdf[:,1:]<cdf[:,:-1])
            fn(name,m.T-t,cdf.reshape(m.CONDITIONS,m.CONTEXTS,m.C-1))
def score(base,fit=None,threads=3):
    sys.path.insert(0,str(HOME/base))
    import learn as m
    torch.set_num_threads(threads)
    if fit:
        info=json.loads((fit/'fit.json').read_bytes())
        assert info['base']==base
        configure(m,info['steps'],info['masks'])
        net=m.load(fit/'score.npz')
    else:net=m.load()
    return m,net
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('base',choices=['prism','ultra'])
    p.add_argument('out',type=Path)
    p.add_argument('--fit',type=Path)
    p.add_argument('--adaptive',action='store_true')
    p.add_argument('--temps',nargs='*')
    p.add_argument('--threads',type=int,default=3)
    a=p.parse_args()
    m,net=score(a.base,a.fit,a.threads)
    configs=settings(m.TEMPERATURE,m.T)
    adaptive={}
    if a.adaptive:
        adaptive={'broad':(.68,.90,.91),'middle':(.56,.83,.8),'edge':(.54,.73,.8),
                  'gentle':(.64,.93,.63),'bold':(.65,.92,1.12),'mild':(.53,.80,.62)}
        configs={k:configs['ramp'] for k in adaptive}
    if a.temps:configs={k:configs[k] for k in a.temps}
    a.out.mkdir(exist_ok=True,parents=True)
    tables={k:open(a.out/(k+'.u8'),'wb') for k in configs}
    clock=time.perf_counter()
    def write(name,step,cuts):
        cuts.tofile(tables[name])
        if name==next(iter(configs)):print('Lowered',step,round(time.perf_counter()-clock,2),flush=True)
    lower(m,net,configs,write,adaptive)
    for f in tables.values():f.close()
    if not a.fit and 'base' in tables:
        assert (a.out/'base.u8').read_bytes()==(m.root/'reverse.u8').read_bytes(),'base must be a byte-for-byte match'
        print('Baseline matches all CDF bytes.')
    (a.out/'plans.json').write_bytes((json.dumps(dict(temperatures=configs,steps=m.T,
        adaptive=adaptive,schedule=m.alpha.tolist(),masks=m.MASKS,base=a.base),indent=2)+'\n').encode())
    print('Swept',m.T,len(configs),flush=True)
