"""Fit an empirical masked image denoiser's common visual vocabulary.
Only train-split patches enter this script. Outputs live on the scratch disk.
"""
from data import *
import os,sys,shutil,time
sys.path.insert(0,str(ROOT.parent/'latent'))
import torch
import torch.nn.functional as F
STORE=Path(os.environ.get('NEURON_STORE','E:/Glyphs/Neuron-Research'))
PH=STORE/'camera'
PROFILE=os.environ.get('NEURON_PHOTO_PROFILE','')
if PROFILE:
    assert re.fullmatch('[a-z]+[0-9]*',PROFILE)
    PH=PH/PROFILE
    QROOT=PH/'dictionary'
else:QROOT=ROOT.parent/'varoptic/out/Photo2'
MIX=STORE/'pd12'/'ready'
MAX_R=4096
TOP=64 if PROFILE else 32
K=12288
def init(seed=49533):
    torch.set_num_threads(1);torch.manual_seed(seed);np.random.seed(seed)
    torch.backends.cuda.matmul.allow_tf32=True
    torch.backends.cudnn.allow_tf32=True
    PH.mkdir(parents=True,exist_ok=True)
def nearest(x,c,chunk=4608,dist=False):
    c=c.float().contiguous()
    scores=[];mins=[]
    norm=c.square().sum(1)
    for u in x.reshape(-1,x.shape[-1]).split(chunk):
        z=torch.addmm(norm,u.float(),c.T,alpha=-2)
        d,idx=z.min(1)
        scores.append(idx)
        if dist:mins.append(d+u.float().square().sum(1))
        del z
    out=torch.cat(scores).reshape(x.shape[:-1])
    return (out,torch.cat(mins).reshape(x.shape[:-1])) if dist else out
def clusters(x,k,steps=30):
    x=x.float().contiguous()
    c=x[torch.randperm(len(x),device='cuda')[:k]]
    for i in range(steps):
        z,d=nearest(x,c,dist=True)
        mass=torch.bincount(z,minlength=k).float()
        f=torch.zeros_like(c).index_add_(0,z,x)/mass[:,None].clamp_min(1)
        empty=mass==0
        if empty.any():
            f[empty]=x[torch.multinomial(d.clamp_min(0.0001),int(empty.sum()))]
        c=f
        if i in [0,4,12,steps-1]:print('k-means',i,float(d.mean().sqrt()),'dead',int(empty.sum()),flush=True)
    return c
def tile(x):
    n,h,w,d=x.shape
    return x.reshape(n,h//2,2,w//2,2,d).transpose(2,3).reshape(n,h//2,w//2,4*d)
def features(x):
    # Weak low-pass observations on the training side; the sampler never
    # receives these activations or any original patches when generating.
    x=x.float()
    z=F.avg_pool2d(x.permute(0,3,1,2),3,stride=1,padding=1,count_include_pad=False).permute(0,2,3,1)
    a=tile(.33*x+.67*z).unflatten(-1,(4,3))
    mu=a.mean(-2,keepdim=True)
    return (mu+(a-mu)*1.68).flatten(-2)
def load_book():
    m=read(QROOT/'codec.json')
    bits=m.get('inkBits',8)
    book=np.fromfile(QROOT/('decoder.u16' if bits==16 else 'decoder.u8'),'<u2' if bits==16 else 'u1').reshape(-1,4)
    assert m['projection']==sha(book) and len(book)==K
    if not PROFILE:assert sha(book).startswith('9e94cd988e4400b14f94')
    palette=np.asarray(m['palette'],'u1');assert palette.shape[1]==3 and len(palette)<(1<<bits) and book.max()<len(palette)
    return m,book,palette
def dataset():
    rows=read(CACHE/'rows.json')
    train=[r for r in rows if r['split']=='train']
    assert {r['owner'] for r in train}.isdisjoint({r['owner'] for r in rows if r['split']!='train'})
    arr=np.load(CACHE/'pixels.npy',mmap_mode='r')
    a=arr[[r['index'] for r in train]]
    if not PROFILE:return train,a
    source=read(MIX/'rows.json')
    other=[r for r in source if r['split']=='train']
    assert not ({r['group'] for r in other}&{r['group'] for r in source if r['split']=='test'})
    assert all(r['source']=='Wikimedia Commons' and r['license']=='https://creativecommons.org/publicdomain/zero/1.0/' for r in other)
    frame=np.load(MIX/'pixels.npy',mmap_mode='r')
    b=frame[[r['index'] for r in other]]
    assert len(other)==4264 and len(train)==3125
    assert all(sha(p)==r['resized'] for p,r in zip(b,other))
    assert all(sha(p)==r['resized'] for p,r in zip(a,train))
    records=[dict(r,index='flower/'+str(r['index'])) for r in train]+[dict(r,index='pd/'+r['record']) for r in other]
    return records,np.concatenate([a,b])
def addresses(xx,c):
    return np.concatenate([nearest(features(torch.tensor(x,device='cuda')),c).short().cpu().numpy().astype('<u2') for x in np.array_split(xx,(len(xx)+63)//64)])
def run():
    init()
    s=time.perf_counter()
    rows,arr=dataset()
    m,book,palette=load_book()
    basis=torch.tensor(palette[book],device='cuda',dtype=torch.float32).flatten(1)
    print('Vocabulary',len(book),'codes for',len(rows),'images',flush=True)
    rng=np.random.default_rng(321298)
    sample=rng.choice(len(rows),2100 if PROFILE else 1500,replace=False)
    examples=np.concatenate([features(torch.tensor(arr[j],device='cuda')).reshape(-1,12)[::9].cpu().numpy() for j in np.array_split(sample,30)])
    c=clusters(torch.tensor(examples,device='cuda'),MAX_R,25)
    np.save(PH/'centers.npy',c.cpu().numpy())
    print('Centers',round(time.perf_counter()-s,2),flush=True)
    z=np.empty((len(rows),64,96),'<u2');y=np.empty_like(z)
    for j in range(0,len(rows),32):
        x=torch.tensor(arr[j:j+32],device='cuda',dtype=torch.float32)
        z[j:j+len(x)]=nearest(tile(x),basis).short().cpu().numpy()
        y[j:j+len(x)]=nearest(features(x),c).short().cpu().numpy()
        if j%512==0:print('Encoding',j,round(time.perf_counter()-s,2),flush=True)
    np.save(PH/'conditions.npy',y);np.save(PH/'tokens.npy',z)
    counts=np.bincount((y.astype('i4')*K+z).ravel(),minlength=K*MAX_R).reshape(MAX_R,K).astype('i4')
    hist=torch.tensor(counts,device='cuda')
    cnt,idx=hist.topk(TOP,1)
    missing=torch.nonzero(cnt[:,0]==0).flatten()
    if len(missing):
        valid=torch.nonzero(cnt[:,0]>0).flatten()
        near=valid[nearest(c[missing],c[valid])]
        print('Unused conditions -> nearest occupied during training',missing.tolist(),near.tolist(),flush=True)
        idx[missing]=idx[near];cnt[missing]=cnt[near]
    actual=int(cnt.sum()-cnt[missing].sum())
    print('Retained',actual/len(rows)/6144,flush=True)
    np.savez_compressed(PH/'training.npz',counts=cnt.cpu().numpy(),support=idx.cpu().numpy().astype('u2'))
    shutil.copyfile(CACHE/'LICENSE.txt',PH/'LICENSE.txt')
    stats=dict(total=len(rows),sites=len(rows)*6144,source=sha(arr),tokens=sha(z),conditions=sha(y),ids=[r['index'] for r in rows],
               seconds=time.perf_counter()-s,fallback=missing.tolist(),retained=actual/len(rows)/6144,k=K,r=MAX_R,split='train',decoder=sha(book))
    put(PH/'corpus.json',stats)
    print('Finished in',round(stats['seconds'],2),'seconds',flush=True)
if __name__=='__main__':run()
