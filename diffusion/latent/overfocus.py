"""A controlled 2x2 ablation of importance weighting at fixed vocabulary sizes.

Only training part labels and the common seed are used. K, R, layouts, poses,
draws and number of samples are held fixed. No semantic masks enter inference.
"""
import subprocess,sys
from overfield import arguments,run,prior
from overcodec import source
from castcodec import run as codec
from castdata import tiles
from overworld import OUT,ROOT,PLAN,SELECTION,put,get,np
from overgrammar import template
from types import SimpleNamespace
import shutil,torch

class Focus:
    def __init__(self,train,amount):
        self.train=train
        self.ids=train[1]
        layer=np.memmap(train[2]/'parts.u8',dtype='u1',mode='r').reshape(-1,128,192)
        v=tiles(layer[self.ids])
        win=np.array([amount.get(k,1) for k in PLAN['parts']])
        self.w=win[v].max(1).reshape(len(self.ids),-1)
        print('Relative frequency',np.unique(self.w,return_counts=True),'mean',float(self.w.mean()),flush=True)
    def counts(self,data,ids,keys,count):
        assert np.array_equal(ids,self.ids)
        v=tiles(data[ids]).view('V16').ravel()
        inv=np.searchsorted(keys,v)
        assert (keys[inv]==v).all() and np.array_equal(count,np.bincount(inv))
        return np.bincount(inv,weights=self.w.ravel(),minlength=len(keys)).astype('int64')
    def selection(self,x,ids,seed):
        loc=np.searchsorted(self.ids,ids)
        assert np.array_equal(self.ids[loc],ids)
        w=self.w[loc].ravel()
        assert len(w)==len(x)
        # Systematic resampling of training patches at constant sample count.
        u=np.random.default_rng(seed).uniform()
        pick=np.searchsorted(w.cumsum(),(np.arange(len(w))+u)*(w.sum()/len(w)))
        assert pick.max()<len(x)
        return x[torch.as_tensor(pick,device=x.device)]
def fit(a):
    inp=source()
    amount={'hand':32,'eye':7,'controls':6,'rod':4,'line':3,'arm':3,'wheels':2}
    f=Focus(inp,amount)
    d=OUT/a.bank
    if not (d/'quality.json').exists():
        codec(SimpleNamespace(name=a.bank,codes=12288,seed=6011,steps=10,device=a.device),inp,f.counts)
        put(d/'focus.json',dict(source='training only, max weight per tile',parts=amount,selection=SELECTION))
    else:assert get(d/'focus.json')['parts']==amount
    if not (OUT/a.name/'prior.json').exists():run(a,f.selection)
    if a.project_only:return
    for model,bank,tag in [('overland',a.bank,a.name+'-vq'),(a.name,'overbank',a.name+'-field')]:
        src=OUT/model;dest=OUT/tag
        dest.mkdir(exist_ok=True)
        if (dest/'prior.json').exists():continue
        for fn in ['actors.u16','worlds.u16','fusion.u16','route.u16','distribution.npz','factors.npz','field-change.json']:
            shutil.copyfile(src/fn,dest/fn)
        prior(dest,OUT/bank,template(get(src/'prior.json')['composition']),f.ids)
    for tag in [a.name,a.name+'-field',a.name+'-vq']:
        folder=OUT/tag
        if (folder/'sampler.json').exists():continue
        print('Fitting',tag,flush=True)
        subprocess.run([sys.executable,'-B','-u','denoise.py',str(folder),'--updates','11000','--temperature','.52','--levels','8'],cwd=ROOT,check=True)
        print('Completed',tag,flush=True)
if __name__=='__main__':
    p=arguments();p.set_defaults(name='focus',bank='focusbank')
    p.add_argument('--project-only',action='store_true')
    fit(p.parse_args())
