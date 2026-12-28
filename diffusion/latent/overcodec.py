"""Train one visual vocabulary across all Overland actors, actions and places."""
from vocabtransfer import overland,SCENE
from castcodec import run
from detail import *
def source():
    rows,_=overland()
    ids=np.array([i for i,r in enumerate(rows) if r['split']=='train'])
    lo=SCENE/'out';big=SCENE/'out2x'
    return rows,ids,big,lo,digest(lo/'rows.jsonl'),digest(big/'scenes.u8')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--name',default='overbank')
    p.add_argument('--codes',type=int,default=12288)
    p.add_argument('--seed',type=int,default=6011)
    p.add_argument('--steps',type=int,default=10)
    p.add_argument('--device',default='cuda')
    run(p.parse_args(),source())
