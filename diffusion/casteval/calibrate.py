"""Run offline probe calibration. No calls to a sampler or optimizer."""
from data import *
import sys
from predict import run
from score import score
from gesture import values
def measure(mode):
    assert mode in ('reference','codec','replay','replayed')
    seeds=read(ROOT/'protocol.json')['probe_seeds']
    ans={}
    for s in (1,2):
        for seed in seeds:run(s,seed,mode)
        score(s,seeds,mode)
        ans[s]=values(s,mode)
    store(ROOT/f'{mode}-gestures.json',ans)
if __name__=='__main__':
    for mode in sys.argv[1:] or ['reference','codec','replay','replayed']:measure(mode)
