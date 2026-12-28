"""Fixed fresh comparison. Set CAST_MODEL to cast or cast-first."""
from data import *
import os
os.environ.setdefault('CAST_MODEL','cast')
os.environ['OPENBLAS_NUM_THREADS']='2'
from shape import main as shape
from predict import run
from score import score
from paired import main as pair
from gesture import values
from world import run as world

if __name__=='__main__':
    shape()
    seeds=read(ROOT/'protocol.json')['probe_seeds']
    measurements={}
    for s in (1,2):
        for seed in seeds:run(s,seed,'shaped')
        score(s,seeds,'shaped')
        world(s)
        measurements[s]=values(s,'shaped')
    store(ROOT/'shaped-gestures.json',measurements)
    pair()
