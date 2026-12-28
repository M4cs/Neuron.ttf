"""Recompile the genuine two-level OpenType program from fitted statistics.

No scene images, observation labels, text service, GPU or training code are
needed to obtain the exact tested fonts. The reference checks both latent
levels individually as well as every visible color at every frame.
"""
from detail import *
from audit_export import score
from skycheck import Cascade
import subprocess
FILES=['Sky.ttf','Parents.ttf','Children.ttf','decoder.u8','coarse/layout.u16','fine/expand.u16']
def archive(d,level):
    p=d/level
    m=get(p/'prior.json')
    path=p/'training.npz'
    if not path.is_file():
        assert level=='fine'
        path=OUT/'sky-loop/fine/training.npz'
    assert digest(path)==m['training']
    with np.load(path,allow_pickle=False) as a:np.savez_compressed(p/'head.npz',counts=a['counts'],support=a['support'])
    put(p/'freeze.json',dict(histogram=digest(p/'head.npz'),fittedFrom=m['training']))
def verify(folder,freeze=False,all_cases=False):
    d=OUT/folder
    if freeze:
        for k in ('coarse','fine'):archive(d,k)
        assert digest(d/'Sky.ttf')==get(d/'validation.json')['font']
        put(d/'freeze.json',{f:digest(d/f) for f in FILES})
    ref=get(d/'freeze.json')
    for k in ['coarse','fine']:score(d/k,d/k)
    subprocess.run(['node','--max-old-space-size=5000','skybuild.mjs',d,'--trace'],cwd=ROOT,check=True)
    for name,value in ref.items():assert digest(d/name)==value,(d.name,name)
    model=Cascade(d)
    cases=0
    for i in range(96) if all_cases else (0,3,16,36,48,63,87,95):
        for seed in range(8) if all_cases else (i%8,):
            model.test(model.text(i,seed))
            cases+=1
    print(folder,'three binary digests plus',cases*17,'frames matched.',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('models',nargs='*',default=['sky-loop','sky-v'])
    p.add_argument('--freeze',action='store_true')
    p.add_argument('--all',action='store_true')
    a=p.parse_args()
    for model in a.models:verify(model,a.freeze,a.all)
