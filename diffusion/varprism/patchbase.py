"""Sparse anchor proof and isolated numeric controls for 32 by 32 training patches."""
from petmatch import *
from collections import defaultdict
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
SOURCE=ROOT/'camera/comparisons/solis-vista'
PATCH=ROOT/'layers/patches'
STUDY=PET/'study'
SOLISFONT='8981b70dd18f4b0768fe812a31fbbb789e87859a443dc68f60aa8f35c6629478'
RAW='b03adb2c82f8da43e1d02b927bb85e5bf7865b069bc35fc8a56fe99a31f96b11'
SIDE=32
CRED=['COMMONS-CREDITS.txt','TF-FLOWERS-CREDITS.txt','LICENSE-Metadata.txt']
def dataset():
    data,rows=loadpets('study')
    assert digest(STUDY/'raw.npy')=='0ababe5a857fdd8fcba881d474970244812925eab3130c0f2a45527dee8d75d6'
    fit=[i for i,r in enumerate(rows)if r['usable']]
    assert len(fit)==194 and len({rows[i]['group']for i in fit})==145
    images=np.array(data[fit]);records=[dict(rows[i],fit=j)for j,i in enumerate(fit)]
    assert [sum(q['category']==k for q in records)for k in CLASSES]==[123,71]
    return images,records
def native():
    x=np.load(SOURCE/'native.npy',mmap_mode='r',allow_pickle=False)
    result=read(SOURCE/'result.json')
    assert x.shape==(2,19,32,128,192,3)and x.dtype==np.uint8
    assert sha(x)==result['digest']==RAW
    assert list(result['fonts'])==['vista','solis']and result['fonts']['solis']==SOLISFONT
    assert result['seeds']==list(range(32))
    out=[];rows=[]
    for category in CLASSES:
        c=result['labels'].index(category)
        for j,k in enumerate(result['seeds']):
            rgb=x[1,c,j]
            expected=result['hashes'][c][j]
            assert sha(rgb)==expected['rgb'][1]and expected['seed']==k
            low=np.rint(rgb.reshape(64,2,96,2,3).mean((1,3))).astype('u1')
            out.append(low)
            rows.append(dict(query=len(rows),kind='native',category=category,prompt=result['prompts'][c],seed=k,
                             input=expected['text'],rgb=expected['rgb'][1],reduced=sha(low)))
    return np.stack(out),rows
def stats(v):
    if not v:return None
    return dict(min=float(np.min(v)),median=float(np.median(v)),mean=float(np.mean(v)),p95=float(np.percentile(v,95)),max=float(np.max(v)))
def box(x,t,l,n=SIDE):return x[t:t+n,l:l+n]
class Exact:
    """Each axis-aligned 32 square contains a grid-aligned 16 square in the source."""
    def __init__(self,bank,rows):
        self.bank=np.concatenate([bank,bank[:,:,::-1]],0)
        self.n=len(bank)
        self.groups=[r['group']for r in rows]*2
        self.lookup=defaultdict(list)
        for i,photo in enumerate(self.bank):
            for t in range(0,64,16):
                for l in range(0,96,16):
                    self.lookup[box(photo,t,l,16).tobytes()].append((i,t,l))
    def test(self,q,exclude=None):
        candidates=set()
        for t in range(49):
            for l in range(81):
                key=box(q,t,l,16).tobytes()
                for i,top,left in self.lookup.get(key,()):
                    if self.groups[i]!=exclude:candidates.add((i,top-t,left-l))
        for i,dy,dx in sorted(candidates):
            a=max(0,-dy);b=min(64,64-dy);u=max(0,-dx);v=min(96,96-dx)
            if b-a<32 or v-u<32:continue
            same=(q[a:b,u:v]==self.bank[i,a+dy:b+dy,u+dx:v+dx]).all(2)
            f=np.pad(same.cumsum(1).cumsum(0),((1,0),(1,0)))
            match=np.argwhere((f[32:,32:]+f[:-32,:-32]-f[32:,:-32]-f[:-32,32:])==32**2)
            if len(match):
                t,l=map(int,match[0])
                return dict(offsets=len(candidates),hit=True,fit=i%self.n,flip=i>=self.n,x=l+u,y=t+a,sx=l+u+dx,sy=t+a+dy)
        return dict(offsets=len(candidates),hit=False)
def exact_run():
    dest=PATCH/'exact.json'
    if dest.exists():raise FileExistsError(dest)
    images,rows=dataset();q,desc=native()
    for k in CRED:shutil.copyfile(SOURCE/k,PATCH/k)
    save(PATCH/'train.jsonl',rows)
    idx=Exact(images,rows)
    start=time.monotonic()
    for a,r in zip(q,desc):r['exact']=idx.test(a)
    controls=[]
    for j in range(12):
        target=images[j+70].copy()
        src=images[j,:,::-1]if j%2 else images[j]
        ty=j*17%33;tx=j*11%65;sy=j*7%33;sx=j*19%65
        box(target,ty,tx)[:]=box(src,sy,sx)
        record=idx.test(target,rows[j+70]['group'])
        assert record['hit']and record['fit']==j and record['flip']==bool(j%2)
        controls.append(record)
    result=dict(native=RAW,parent=SOLISFONT,training=digest(PATCH/'train.jsonl'),queries=len(desc),hits=sum(x['exact']['hit']for x in desc),
        nonempty=sum(x['exact']['offsets']>0 for x in desc),controls=controls,rows=desc,seconds=time.monotonic()-start)
    put(dest,result)
    print('32-square exact',result['hits'],'controls',len(controls),round(result['seconds'],1),'s')
if __name__=='__main__':exact_run()
