"""Fit the lighting and landscape branch on original training backgrounds."""
from skyvae import Teacher,restore,train
from skycodec import *
import torch
OVER=OUT/'overparts'
PLAN=get(ROOT.parent/'scenestudy/plan.json')
SELECTION='76b6a82255333c0864ccb61d457e8afe842bffe856bb139389fad370ce9af1db'
def data_split(name):
    assert name in ('train','calibration')
    frozen=get(OVER/'manifest.json')
    assert frozen['selection']==SELECTION
    for key,h in frozen['hashes'].items():
        if key.startswith(name+'.'):assert digest(OVER/key)==h
    tags=list(map(json.loads,(OVER/(name+'.jsonl')).read_bytes().splitlines()))
    x=np.memmap(OVER/(name+'.u8'),dtype='u1',mode='r').reshape(-1,128,192)
    assert len(tags)==len(x)==PLAN['expected'][name]
    for row in tags:
        assert row['split']==name and row['design'] in PLAN['actors'][row['actor']]['train']
        assert PLAN['held'][row['actor']]!=row['action']
    return tags,x
def labels(tags,device):
    a=[[PLAN[k+'s'].index(row[k]) for k in ('setting','light','action')] for row in tags]
    b=[[row[k] for k in ('sunX','sunY','radius','horizon','floor','cx')] for row in tags]
    return torch.tensor(a,dtype=torch.long,device=device),torch.tensor(b,dtype=torch.float32,device=device)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--device',default='cuda')
    p.add_argument('--name',default='overworld')
    p.add_argument('--steps',type=int,default=8400)
    p.add_argument('--batch',type=int,default=40)
    p.add_argument('--seed',type=int,default=91819)
    p.add_argument('--beta',type=float,default=.00036)
    p.add_argument('--lr',type=float,default=.002)
    train(p.parse_args(),data_split,labels,SELECTION)
