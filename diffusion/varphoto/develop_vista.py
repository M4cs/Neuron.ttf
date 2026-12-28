"""Frozen probability calibration. Keep learned spatial variables, geometry,
word controls and training rows identical. Never read a held-out image.
"""
from export import *
import argparse
def copy_program(src,dst,edition,**settings):
    for path in [dst/'Latent.ttf',dst/'frozen.json']:
        if path.exists():raise RuntimeError('Will not overwrite frozen programs')
    init()
    export(dst,**settings)
    for name in ['clusters.u16','direction.u16','world.u16','prior.json','components.json','controls.json','TF-FLOWERS-CREDITS.txt','COMMONS-CREDITS.txt','LICENSE-Metadata.txt']:
        shutil.copyfile(src/name,dst/name)
    codec=read(dst/'codec.json')
    codec.update(edition='Neuron '+edition)
    assert codec['projection']==read(src/'codec.json')['projection']
    put(dst/'codec.json',codec)
    assert not read(src/'prior.json')['ring'].get('tiles')
    put(dst/'calibration.json',dict(parent=src.name,policy=settings,conditional=sha((dst/'prior.json').read_bytes()),modes=sha((dst/'clusters.u16').read_bytes())))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('src');p.add_argument('dst');p.add_argument('edition')
    p.add_argument('--scale',type=float,default=6.0);p.add_argument('--temperature',type=float,default=.68)
    p.add_argument('--guidance',type=float,default=1.25)
    a=p.parse_args()
    copy_program(PH/a.src,PH/a.dst,a.edition,temperature=a.temperature,scale=a.scale,guidance=a.guidance)
