"""Build text-only contact sheets and credit-bound offline development editors."""
from exhibit import *
SAMPLE=[('a sunset',0),('a field of sunflowers',0),('a waterfall',1),('a red panda in a forest',0),('an airplane',2),('a beach',0),('a white daisy',0),('a ship',0),('a forest',0),('a train',2),('a pink rose',0),('a mountain',0),('a butterfly',0),('a tulip',3),('a dandelion',0)]
def save(key,pairs):
    folder=PH/key
    assert not (folder/'frozen.json').exists()
    put(folder/'picks.json',pairs)
    make(key)
if __name__=='__main__':save(sys.argv[1],read(PH/sys.argv[1]/'choices.json') if (PH/sys.argv[1]/'choices.json').is_file() else SAMPLE)
