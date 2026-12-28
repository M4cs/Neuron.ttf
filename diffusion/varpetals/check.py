"""Numerical sanity check. No real images, no writes."""
import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import varpetals as p
import torch
def run(device):
    torch.set_num_threads(1)
    net=p.load(device=device)
    y=['roses','sunflowers'];seeds=[53,592]
    x=p.initial_noise(seeds,device)
    cfg=1.7
    vel,pred,eps=p.estimate(net,x,.35,y,cfg,clip=False)
    a,s=__import__('math').cos(.35*p.HALF_PI),__import__('math').sin(.35*p.HALF_PI)
    e=(a*pred+s*eps-x).abs().max().item()
    assert e<1e-5
    hist=[]
    q=p.draw(net,y,seeds,cfg=cfg,steps=5,callback=lambda k,xt,x0:hist.append((xt,x0)))
    ok=[]
    for i,(xt,x0) in enumerate(hist):
        _,denoised,_=p.estimate(net,xt,(5-i)/5,y,cfg)
        ok.append((denoised-x0).abs().max().item())
    assert max(ok)<1e-5 and q.dtype.name=='uint8' and q.shape==(2,64,96,3)
    print('Teacher API',device,'round-trip',e,'max clean disagreement',max(ok))
if __name__=='__main__':run('cuda' if '--gpu' in sys.argv else 'cpu')
