"""Derive a second distribution without modifying the reference font."""
from export import *
def retune(source,target,temperature=.68,guidance=1.25,scale=0,edition='Clarity'):
    init()
    src=PH/source;dst=PH/target
    assert dst!=src and not (dst/'frozen.json').exists()
    dst.mkdir(exist_ok=True)
    for item in ['prior.json','clusters.u16','world.u16','direction.u16','components.json','picks.json','tiled.u16','basis.u16']:
        if (src/item).exists():shutil.copyfile(src/item,dst/item)
    common=export(dst,temperature,guidance=guidance,scale=scale)
    p=read(src/'prior.json')
    assert all(common[key]==p[key] for key in common)
    m=read(dst/'codec.json');m['edition']='Neuron '+edition;put(dst/'codec.json',m)
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('source');p.add_argument('target')
    p.add_argument('--t',type=float,default=.68,dest='temperature')
    p.add_argument('--scale',type=float,default=0)
    p.add_argument('--g',type=float,default=1.25,dest='guidance')
    p.add_argument('--edition',default='Clarity')
    retune(**vars(p.parse_args()))
