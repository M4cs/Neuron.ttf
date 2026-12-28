"""A second, separate experiment. Learn the bottleneck at the target scale.

This is not a reconstruction from the frozen low-resolution codes. The
encoder sees the native 4x4 target in this compression test. Training the
generator uses only the training examples. At inference no encoder is used.
"""
import argparse, time, os
from pathlib import Path
import numpy as np
from detail import BANK, SOURCE, MODEL, OUT, HR, data, tiles, get, digest, put, EXPECTED

def unique(x):
    values,count=np.unique(np.ascontiguousarray(x).view('V16').ravel(),return_counts=True)
    return values,values.view('u1').reshape(-1,16),count

def distances(palette):
    rgb=np.asarray(palette,dtype='int32')
    d=np.abs(rgb[:,None]-rgb[None]).sum(2)
    # Integer color-sensitive Hamming distance keeps all matrix products exact.
    return (64*(1-np.eye(16,dtype='int32')) + (d+4)//8).astype('int32')

class Quantizer:
    def __init__(self,x,loss,device):
        import torch
        self.device=device
        self.loss=torch.as_tensor(loss,dtype=torch.float32,device=device)
        self.cost=self.loss[torch.tensor(x.astype('int32'),device=device)].flatten(1)
        self.N=len(x)
        self.hot=torch.eye(16,device=device)
    def nearest(self,book):
        import torch
        centers=self.hot[torch.tensor(book.astype('int32'),device=self.device)].flatten(1).T.contiguous()
        score=[];ix=[]
        chunk=max(512,min(8192,32_000_000//len(book)))
        for x in self.cost.split(chunk):
            d,k=(x@centers).min(1)
            score.append(d);ix.append(k)
        return torch.cat(score).to(torch.int32).cpu().numpy(),torch.cat(ix).to(torch.int32).cpu().numpy()

def fit(patches,counts,k,pal,device,steps,seed=6011):
    t=time.perf_counter()
    loss=distances(pal)
    engine=Quantizer(patches,loss,device)
    order=np.argsort(-counts,kind='stable')
    n=k//2
    book=patches[order[:n]].copy()
    # Cover both frequent and less common ink combinations. Choose the latter
    # by training probability times current error with a fixed integer seed.
    d,_=engine.nearest(book)
    rng=np.random.default_rng(seed)
    while len(book)<k:
        mass=d.astype('float64')*counts
        add=rng.choice(len(d),size=min(1024,k-len(book)),replace=False,p=mass/mass.sum())
        v=patches[add]
        book=np.vstack((book,v))
        d=np.minimum(d,engine.nearest(v)[0])
    history=[]
    for i in range(steps+1):
        d,idx=engine.nearest(book)
        if i:
            assert history[-1]>=np.dot(d.astype('int64'),counts)
        history.append(int(np.dot(d.astype('int64'),counts)))
        print(k,i,'distortion',round(history[-1]/counts.sum()/16,4),'exact',round(float(counts[d==0].sum()/counts.sum()),5),'seconds',round(time.perf_counter()-t,2),flush=True)
        if i==steps or (i and history[-1]==history[-2]):break
        hist=np.empty((k,16,16),dtype='int64')
        base=idx*16
        for j in range(16):
            hist[:,j]=np.bincount(base+patches[:,j],weights=counts,minlength=k*16).reshape(k,16)
        # Only change a color when distortion strictly decreases.
        costs=hist@loss
        old=np.take_along_axis(costs,book[:,:,None],axis=2).squeeze(-1)
        proposed=costs.argmin(axis=2).astype('u1')
        book=np.where(costs.min(2)<old,proposed,book)
        # Preserve effective code rate by filling collisions with the worst
        # remaining training distortions. This cannot increase the objective.
        _,first=np.unique(book,axis=0,return_index=True)
        if len(first)<len(book):
            new=np.setdiff1d(np.arange(k),first)
            order=np.argsort(-d.astype('int64')*counts,kind='stable')
            book[new]=patches[order[:len(new)]]
    return book,idx,history

def gather(z,ix,images,unique,labels):
    for i in range(0,len(ix),200):
        batch=ix[i:i+200]
        v=tiles(images[batch]).view('V16').ravel()
        loc=np.searchsorted(unique,v)
        assert (unique[loc]==v).all()
        z[batch]=labels[loc].reshape(-1,32,48)

def train(a):
    import torch
    torch.set_num_threads(1)
    torch.backends.cuda.matmul.allow_tf32=True # integer entries < 256 are exactly representable
    if a.device=='cuda':assert torch.cuda.is_available()
    ledger,s,_,t=data()
    train=np.flatnonzero(s=='train');test=np.flatnonzero(s!='train')
    pal=get(BANK/'codec.json')['palette']
    tr,row,counts=unique(tiles(t[train]))
    print(len(tr),'distinct training motifs',flush=True)
    for k in a.sizes:
        dest=OUT/('native'+str(k));dest.mkdir(exist_ok=True,parents=True)
        book,ix,loss=fit(row,counts,k,pal,a.device,a.steps,a.seed)
        z=np.zeros((len(ledger),32,48),dtype='<u2')
        gather(z,train,t,tr,ix)
        # Test data enters reconstruction only after fitting and freezing.
        book.tofile(dest/'decoder.u8')
        locked=digest(dest/'decoder.u8')
        vals,samples,_=unique(tiles(t[test]))
        testcue=Quantizer(samples,distances(pal),a.device)
        gather(z,test,t,vals,testcue.nearest(book)[1])
        del testcue
        assert locked==digest(dest/'decoder.u8')
        z.tofile(dest/'codes.u16')
        meta=dict(block=4,codes=k,codeBits=int((k-1).bit_length()),latentsPerImage=1536,
              palette=pal,projection=locked,codesDigest=digest(dest/'codes.u16'),height=128,width=192,
              inputRows=EXPECTED['ledger'],inputScenes=EXPECTED['targets'],torch=str(torch.__version__),
              method='native categorical VQ with exact color-sensitive Hamming objective',
              trainingImages=int(len(train)),seed=a.seed,objective=loss,trainPatches=len(tr))
        put(dest/'codec.json',meta)
        print('Frozen',k,locked,flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--sizes',type=int,nargs='+',default=[2048,4096,12288])
    ap.add_argument('--device',default='cuda')
    ap.add_argument('--steps',type=int,default=10)
    ap.add_argument('--seed',type=int,default=6011)
    train(ap.parse_args())
