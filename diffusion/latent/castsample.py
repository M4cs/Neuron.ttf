"""Train a context decoder on exposed samples, never on validation or test rows.

This offline training pass can see the supervised target. At runtime the tree
receives only a latent ID and color predicates on adjacent latent IDs.
"""
from detail import *
from castdata import CAST, BIG, LEDGER, TARGET, check_sources
from treeinput import FEATURES,features
import subprocess, shutil, sys

CORNERS=[0,3,12,15]
KCAST=12288
BASE=OUT/'cast'
DENOISE=OUT/'cast-tree'

class Reverse:
    def __init__(self,d=BASE):
        self.spec=m=get(d/'prior.json')
        self.sampler=s=get(d/'sampler.json')
        self.k=m['K']
        self.classes=np.array(m['classes']+[0],dtype='int16')
        self.t=s['steps']
        self.transitions=np.fromfile(d/'transition.u16','<u2').reshape(m['R'],81,32)
        self.iid=np.fromfile(d/'independent.u16','<u2').reshape(-1,32)
        assert self.k==KCAST and self.t==8
    def draw(self,r,time,roll,mode='full'):
        if mode=='iid':return self.iid[r,roll]
        rc=r.astype('int64')*2592+roll
        arr=self.transitions.ravel()
        z=np.full(r.shape,self.k,dtype='<u2')
        for j in range(self.t):
            chosen=np.nonzero(time==j)
            a,n,m=chosen
            b=np.pad(self.classes[z],((0,0),(1,1),(1,1)))
            c=(b[a,n+1,m]+3*b[a,n+1,m+2]+9*b[a,n,m+1]+27*b[a,n+2,m+1])
            z[chosen]=arr[rc[chosen]+c.astype('int64')*32]
        assert z.max()<self.k
        return z
    def sample(self,r,rng):
        t=rng.integers(self.t,size=r.shape,dtype='u1')
        roll=rng.integers(32,size=r.shape,dtype='u1')
        return self.draw(r,t,roll)

def learn(a):
    t=time.monotonic()
    rows,train=check_sources()
    dest=OUT/a.directory
    dest.mkdir(exist_ok=True)
    model=Reverse()
    assert digest(BASE/'training.npz')==model.spec['training']
    with np.load(BASE/'training.npz') as f:
        assert np.array_equal(f['rows'],train)
        original,r=f['z'],f['assignments']
    assert r.shape==original.shape==(len(train),32,48)
    book=np.fromfile(BASE/'decoder.u8',dtype='u1').reshape(-1,16)
    obs=np.vstack((book[:,CORNERS],np.full((1,4),16,dtype='u1')))
    high=np.memmap(BIG/'scenes.u8',mode='r',dtype='u1',shape=(len(rows),128,192))
    rng=np.random.default_rng(a.seed)
    count=match=0
    with (dest/'sample.bin').open('wb') as fw:
        for pos,ix in enumerate(batches(np.arange(len(train)),120)):
            x=model.sample(r[ix],rng)
            count+=x.size
            match+=int((x==original[ix]).sum())
            for z in ([x,original[ix]] if a.pair else [x]):
                data=np.empty((len(ix)*1536,30),dtype='u1')
                data[:,:2]=z.reshape(-1,1).view('u1')
                data[:,2:14]=features(z,obs).reshape(-1,12)
                data[:,14:]=tiles(high[train[ix]])
                fw.write(data.tobytes())
            if not pos%35:print(pos*120,'training images',match/count,round(time.monotonic()-t,2),flush=True)
    cfg=dict(seed=a.seed,reverse=digest(BASE/'transition.u16'),prior=model.spec['training'],
             train=len(train),ids=sha256(train.astype('<u4').tobytes()).hexdigest(),cleanAndDraws=a.pair,
             sampledMatch=match/count,examples=digest(dest/'sample.bin'),leaves=a.leaves,depth=a.depth,
             minimum=a.minimum,features=FEATURES,observations=CORNERS)
    put(dest/'fit.json',cfg)
    exe=OUT/('castfit.exe' if sys.platform=='win32' else 'castfit')
    subprocess.run([str(exe),str(dest/'sample.bin'),str(dest/'tree.txt'),str(a.leaves),str(a.depth),str(a.minimum),'12'],check=True)
    print('Total seconds',round(time.monotonic()-t,2),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--seed',type=int,default=3639)
    p.add_argument('--directory',default='cast-tree')
    p.add_argument('--pair',action='store_true')
    p.add_argument('--leaves',type=int,default=26700)
    p.add_argument('--depth',type=int,default=10)
    p.add_argument('--minimum',type=int,default=32)
    learn(p.parse_args())
