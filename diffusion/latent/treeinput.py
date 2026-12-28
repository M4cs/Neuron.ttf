"""Make train-only categorical visual features for treefit.cpp."""
from detail import *
from functools import lru_cache

# Each observation reads one low-resolution color from an adjacent code.
# Feature definitions are geometric. Split predicates are fitted to training data.
FEATURES=[(0,-1,1),(0,-1,3),(0,1,0),(0,1,2),
          (-1,0,2),(-1,0,3),(1,0,0),(1,0,1),
          (-1,-1,3),(-1,1,2),(1,-1,1),(1,1,0)]

@lru_cache(maxsize=1)
def colorbook():
    return np.vstack((np.fromfile(BANK/'decoder.u8',dtype='u1').reshape(-1,4),np.full((1,4),C,'u1')))

def features(z,book=None):
    if book is None:book=colorbook()
    a=np.pad(z,((0,0),(1,1),(1,1)),constant_values=len(book)-1)
    return np.stack([book[a[:,1+y:33+y,1+x:49+x],i] for y,x,i in FEATURES],axis=-1)

def extract(file):
    ledger,s,z,t=data()
    train=np.flatnonzero(s=='train')
    with open(file,'wb') as f:
        for ids in batches(train):
            rows=np.empty((len(ids)*1536,30),dtype='u1')
            rows[:,:2]=z[ids].reshape(-1,1).view('u1')
            rows[:,2:14]=features(z[ids]).reshape(-1,12)
            rows[:,14:]=tiles(t[ids])
            f.write(rows.tobytes())
    print(file,digest(file))
if __name__=='__main__':
    extract(OUT/'train.bin')
