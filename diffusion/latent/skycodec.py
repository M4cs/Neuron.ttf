"""Build fitted two-level bottlenecks on explicitly separated landscape splits.

Both encoders are used only during training and in the oracle compression
study. A generation run receives neither observations nor codes.
"""
from detail import *
from nativefit import Quantizer,distances,unique,gather
import torch
SKY=OUT/'sky'
PALETTE=get(OUT/'castbank/codec.json')['palette']
BIG=OUT/'castbank'
SELECTION={'train':('816e6bd09a2cad2345543a8d67d4ff1427131faa069adeaf62b3ba84abe6f987','0f7ccbfab823f0ba7cbbeef4657505596cb12bcd57899ec440c581b5a408a80c',15840),
           'calibration':('8f8dced4c2c7b4e04c250690bc94ef3d522068bf40ba50503bfc81c54ad23688','0de08ba6a1269f2f1533ced089adde6d1e5f2713817f52fbc9213aa4a0e3fb72',1440)}
def data_split(split):
    pixels,labels,n=SELECTION[split]
    assert digest(SKY/(split+'.u8'))==pixels and digest(SKY/(split+'.jsonl'))==labels
    tags=list(map(json.loads,(SKY/(split+'.jsonl')).read_bytes().splitlines()))
    assert len(tags)==n
    with np.load(OUT/'cast-model/controls.npz') as d:
        if split=='train':assert np.array_equal([r['id'] for r in tags],d['ids'])
        else:assert not np.intersect1d([r['id'] for r in tags],d['ids']).size
    return tags,np.memmap(SKY/(split+'.u8'),mode='r',dtype='u1').reshape(n,128,192)
def cells(x,b):
    return x.reshape(-1,128//b,b,192//b,b).transpose(0,1,3,2,4).reshape(-1,b*b)
def fold(c,book,b):
    return book[c].reshape(-1,128//b,192//b,b,b).transpose(0,1,3,2,4).reshape(-1,128,192)
def project(x,book,b,device):
    # Integer inputs. One-hot vectors select integer costs exactly on TF32.
    loss=distances(PALETTE)
    z=[]
    for ix in batches(np.arange(len(x)),1024):
        v=cells(x[ix],b)
        keys,inv=np.unique(v.view('V'+str(b*b)).ravel(),return_inverse=True)
        engine=Quantizer(keys.view('u1').reshape(-1,b*b),loss,device)
        labels=engine.nearest(book)[1]
        z.append(labels[inv].reshape(-1,128//b,192//b))
    return np.concatenate(z).astype('<u2')
def quality(x,z,book,b):
    n=len(z);match=rgb=0
    pal=np.asarray(PALETTE,dtype='int16')
    error=np.abs(pal[:,None]-pal[None,:]).sum(-1)
    counts=np.zeros(3,'int64')
    for ix in batches(np.arange(n)):
        p=fold(z[ix],book,b);t=x[ix]
        match+=int((t==p).sum());rgb+=int(error[t,p].sum())
        for j in (1,2):
            u=np.diff(p,axis=j)!=0;v=np.diff(t,axis=j)!=0
            counts+=np.array([(u&v).sum(),u.sum(),v.sum()])
    return dict(agreement=match/x.size,rgb=rgb/x.size/3,edgeF1=float(2*counts[0]/counts[1:].sum()))
def vq(patches,count,b,k,seed,steps,device):
    # Alternating exact categorical cluster assignment and medoid-like
    # per-pixel voting with a small palette distance term.
    t=time.perf_counter()
    loss=distances(PALETTE)
    engine=Quantizer(patches,loss,device)
    order=np.argsort(-count,kind='stable')
    init=k//4
    book=patches[order[:init]].copy()
    d,_=engine.nearest(book)
    rng=np.random.default_rng(seed)
    while len(book)<k:
        mass=d.astype('float64')*count
        ix=rng.choice(len(d),size=min(1024,k-len(book)),replace=False,p=mass/mass.sum())
        book=np.vstack([book,patches[ix]])
        d=np.minimum(d,engine.nearest(patches[ix])[0])
    history=[]
    for step in range(steps+1):
        d,idx=engine.nearest(book)
        value=int(np.dot(d.astype('int64'),count))
        if step:assert history[-1]>=value
        history.append(value)
        print(b,k,step,'error',round(value/(b*b*count.sum()),4),'exact blocks',round(float(count[d==0].sum()/count.sum()),4),round(time.perf_counter()-t,1),flush=True)
        if step==steps:break
        h=np.empty((k,b*b,16),'int64')
        base=idx*16
        for j in range(b*b):h[:,j]=np.bincount(base+patches[:,j],weights=count,minlength=k*16).reshape(-1,16)
        votes=h@loss
        current=np.take_along_axis(votes,book[:,:,None],axis=2).squeeze(-1)
        book=np.where(votes.min(2)<current,votes.argmin(2).astype('u1'),book)
        _,first=np.unique(book,axis=0,return_index=True)
        if len(first)<k:
            missing=np.setdiff1d(np.arange(k),first)
            book[missing]=patches[np.argsort(-d.astype('int64')*count,kind='stable')[:len(missing)]]
    return book,idx,history
def run(a):
    torch.set_num_threads(1)
    torch.backends.cuda.matmul.allow_tf32=True
    k,b=a.codes,a.block
    d=OUT/a.name;d.mkdir(exist_ok=True)
    tags,x=data_split('train')
    rng=np.random.default_rng(a.seed)
    ix=np.sort(rng.choice(len(tags),a.images,replace=False))
    windows=cells(x[ix],b)
    keys,count=np.unique(windows.view('V'+str(b*b)).ravel(),return_counts=True)
    patches=keys.view('u1').reshape(-1,b*b)
    print(len(keys),'unique windows in',a.images,'training scenes',flush=True)
    book,pred,hist=vq(patches,count,b,k,a.seed,a.steps,a.device)
    book.tofile(d/'coarse.u8')
    fine=np.fromfile(BIG/'decoder.u8',dtype='u1').reshape(-1,16)
    assert digest(BIG/'decoder.u8')==get(BIG/'codec.json')['projection']
    m=dict(seed=a.seed,k=k,block=b,images=a.images,tiles=len(keys),objective=hist,
           coarse=digest(d/'coarse.u8'),fine=digest(BIG/'decoder.u8'),selection=SELECTION,torch=str(torch.__version__))
    put(d/'codec.json',m)
    for split in SELECTION:
        _,x=data_split(split)
        coarse=project(x,book,b,a.device)
        fname=SKY/(split+'-fine.u16')
        if fname.exists():
            small=np.fromfile(fname,'<u2').reshape(len(x),32,48)
            assert digest(fname)==get(SKY/(split+'-fine.json'))['codes']
        else:
            small=project(x,fine,4,a.device)
            small.tofile(fname)
            put(SKY/(split+'-fine.json'),dict(codes=digest(fname),bank=m['fine']))
        coarse.tofile(d/(split+'-coarse.u16'))
        m[split]=dict(big=quality(x,coarse,book,b),small=quality(x,small,fine,4),codes=digest(d/(split+'-coarse.u16')))
        print(split,m[split],flush=True)
        put(d/'codec.json',m)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--name',default='sky8')
    p.add_argument('--seed',type=int,default=73132)
    p.add_argument('--block',type=int,default=8)
    p.add_argument('--codes',type=int,default=4096)
    p.add_argument('--images',type=int,default=4200)
    p.add_argument('--steps',type=int,default=11)
    p.add_argument('--device',default='cuda')
    run(p.parse_args())
