"""Re-fit a reveal schedule with exactly the frozen 50K labels, priors and update budget.
Subsequent users of this schedule can bind the same learned tables to new grammar variants.
"""
from detail import *
from types import SimpleNamespace
import shutil
from varbank import denoise
import torch
def retime(base='varwings',name='varlong',steps=16,source=None,temp=.48):
    dst=OUT/name;src=OUT/base
    dst.mkdir(exist_ok=True)
    assert name!=base and not (dst/'freeze.json').exists()
    for key in ['prior.json','codec.json','actors.u16','worlds.u16','decoder.u8','route.u16','fusion.u16','factors.npz','training.npz','field-change.json','extension.json']:
        shutil.copyfile(src/key,dst/key)
    plan=OUT/(name+'-source')
    plan.mkdir(exist_ok=True)
    shutil.copyfile(OUT/(base+'-source')/'plan.json',plan/'plan.json')
    m=get(src/'fit.json')
    a=SimpleNamespace(dir=dst,updates=m['updates'],seed=m['seed'],steps=steps,batch=m['batch'],temperature=temp,levels=get(src/'sampler.json')['levels'],check=False,device='cuda')
    torch.set_num_threads(1)
    assert a.updates==13500 and a.batch==4096
    t=time.perf_counter()
    if source:
        for k in ['weights.npz','fit.json']:
            shutil.copyfile(OUT/source/k,dst/k)
        assert get(OUT/source/'prior.json')['training']==get(src/'prior.json')['training']
        doc=get(dst/'fit.json')
        if doc['steps']!=steps:
            assert source==base,'An unmatched schedule is restricted to the no-retraining ablation.'
    if not (dst/'fit.json').is_file():denoise.train(a)
    training=time.perf_counter()-t
    denoise.export(a)
    sam=get(dst/'sampler.json');sam['steps']=steps;put(dst/'sampler.json',sam)
    put(dst/'cost.json',dict(training=50000,updates=0 if source else m['updates'],weightsSource=source,
        previous=base,gpu=torch.cuda.get_device_name(),fitSeconds=training,exportSeconds=time.perf_counter()-t-training,peakAllocated=torch.cuda.max_memory_allocated(),
        slots=10,worlds=3,revealSteps=steps,trainedSteps=get(dst/'fit.json')['steps']))
    print(get(dst/'cost.json'),flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('base',nargs='?',default='varwings');ap.add_argument('name',nargs='?',default='varlong')
    ap.add_argument('--steps',type=int,default=16);ap.add_argument('--source');ap.add_argument('--temp',type=float,default=.48)
    retime(**vars(ap.parse_args()))
