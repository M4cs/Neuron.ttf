"""Validate alternate compiler allocation against an unchanged learned model."""
from numerical import *
import shutil
def prepare(src,target,variant=2):
    base=PH/src;out=PH/target
    out.mkdir(exist_ok=True)
    assert base!=out and not (out/'frozen.json').exists()
    for f in ['codec.json','decoder.u8','world.u16','direction.u16','transition.u16','independent.u16','TF-FLOWERS-CREDITS.txt','clusters.u16','components.json','sampler.json','picks.json','tiled.u16','basis.u16']:
        if (base/f).exists():shutil.copyfile(base/f,out/f)
    p=read(base/'prior.json');p['ring']['pack']=int(variant);put(out/'prior.json',p)
if __name__=='__main__':prepare(*sys.argv[1:4])
