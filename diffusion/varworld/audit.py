"""Reproducibility, palette, support and exact per-pixel duplicate bounds. Frames stay in memory only."""
from pathlib import Path
import json,hashlib,time,sys,os,platform,itertools
for k in ['MKL','OMP','OPENBLAS','NUMEXPR']:os.environ[k+'_NUM_THREADS']='1'
import numpy as np
import PIL
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from varworld import DESIGNS,PALETTE,render
from varworld.paint import Stage
sha=lambda b:hashlib.sha256(b).hexdigest()
read=lambda path:json.loads(path.read_bytes())
def save(path,record):path.write_bytes((json.dumps(record,sort_keys=True,indent=2)+'\n').encode())
def cases():
    f=HERE.parent/'latent/detail/unified-source/plan.json'
    data=read(f)['worlds']
    assert len(data)==612
    for j,row in enumerate(data):
        for split,names in DESIGNS[row['setting']].items():
            for i,n in enumerate(names):
                yield j,row,split,n,int(row['style'])
def screening(pix,tests,captions):
    """Half the L1 distance of two color count vectors lower-bounds the Hamming count, with no missed candidates."""
    N=len(pix)
    flat=pix.reshape(N,-1)
    bins=np.asarray([np.bincount(frame,minlength=16) for frame in flat],dtype='int32')
    tests=np.array(tests,dtype=bool)
    tau=int(flat.shape[1]*.01)
    count=0;pairs=[];cross=0
    for j in range(0,N,32):
        idx=np.arange(j,min(j+32,N))
        filter_cost=np.abs(bins[idx,None,:]-bins[None,:,:]).sum(-1,dtype='int32')
        mask=(filter_cost<=2*tau)&(idx[:,None]<np.arange(N)[None,:])
        a,b=np.where(mask)
        count+=len(a)
        if len(a):
            delta=np.sum(flat[idx[a]]!=flat[b],axis=1)
            for k in np.nonzero(delta<=tau)[0]:
                u,v=int(idx[a[k]]),int(b[k])
                pair=[captions[u],captions[v],int(delta[k])]
                pairs.append(pair)
                cross+=int(tests[u]!=tests[v])
    return dict(pairs=N*(N-1)//2,threshold=tau,checkedCandidates=count,near=len(pairs),crossSplitNear=cross,examples=pairs[:10])
def summarize(arr):
    return dict(median=float(np.median(arr)),mean=float(np.mean(arr)),minimum=float(np.min(arr)),maximum=float(np.max(arr)))
def run():
    subset=read(HERE/'split.json')
    assert sha((HERE/'split.json').read_bytes())=='abfcfe18dabccc3cca76eca6077378838db35972f25c79312fa7d95b9a4072e9'
    assert subset==dict(designs=DESIGNS,palette=PALETTE)
    bank=HERE.parent/'latent/detail/unibank/codec.json'
    assert read(bank)['palette']==PALETTE
    t=time.perf_counter();pool=list(cases())
    n=len(pool)
    images=np.empty((n,128,192),'uint8')
    seals=set();audit=hashlib.sha256()
    flags=[];names=[];resets=0
    support={};counts={};labels={};asphalt=[]
    for u,(j,row,split,name,seed) in enumerate(pool):
        x=render(row,seed,name)
        if u%113==0:
            assert np.array_equal(x,render(row,seed,name))
            resets+=1
        assert x.shape==(128,192) and x.dtype==np.uint8 and x.flags.c_contiguous and x.max()<16
        f=2*row['floor'];cx=2*row['cx'];action=row['action']
        if action in ('driving','riding'):
            line=x[f,cx-57:cx+52]
            # Loose petals are deliberately painted on top of asphalt in these two settings.
            expected=[0,3,4,15] if row['setting'] in ('cherry grove','cherry pond') else [0]
            assert np.isin(line,expected).all(),(u,j,row['setting'])
            asphalt.append(float(np.mean(line==0)))
        elif action in ('reading','fishing'):
            y=f if row['kind']=='over' else f-2
            assert np.all(x[y,cx-8:cx+8]==(12 if row['light']=='daylight' else 11 if row['light']=='moonlight' else 7))
        elif action in ('playing keys','playing guitar'):
            assert x[f-4,cx]==(12 if row['light']=='daylight' else 11 if row['light']=='moonlight' else 7)
        if action!='flying':support[action]=support.get(action,0)+1
        counts[split]=counts.get(split,0)+1
        labels[row['setting']]=labels.get(row['setting'],0)+1
        h=hashlib.sha256(x).digest()
        audit.update(h);seals.add(h)
        flags.append(split=='test')
        names.append([j,name])
        images[u]=x
    print('frames',n,'unique',len(seals),'replay',resets,'elapsed',round(time.perf_counter()-t,2),flush=True)
    collision=screening(images,flags,names)
    print('duplicates',collision,flush=True)
    values=images.reshape(-1,7,128,192)
    by_setting={}
    for place in DESIGNS:
        idx=[i for i in range(len(values)) if pool[i*7][1]['setting']==place]
        sample=values[idx]
        deltas=np.stack([(sample[:,j]!=sample[:,k]).mean((1,2)) for j,k in itertools.combinations(range(5),2)])
        cross=np.stack([(sample[:,j]!=sample[:,k]).mean((1,2)) for j,k in itertools.product(range(5),[5,6])])
        # One fixed profile and light, eight geometry/texture seeds per design.
        base=next(row for _,row,_,_,_ in pool if row['setting']==place and row['light']=='sunset' and row.get('view','profile')=='profile' and row['action']=='driving')
        variations=[]
        for key in DESIGNS[place]['train']:
            a=np.asarray([render(base,seed,key) for seed in range(8)])
            variations.extend(float(np.mean(a[u]!=a[v])) for u,v in itertools.combinations(range(8),2))
        by_setting[place]=dict(trainPairs=summarize(deltas),trainVsHeld=summarize(cross),matchedSeedVariation=summarize(variations))
    summary=dict(frameCount=n,trainTest=counts,settings=labels,asphalt=summarize(asphalt),supportSamples=support,verifiedRepeatSamples=resets,
        unique=len(seals),exactDuplicates=n-len(seals),screen=collision,sequence=audit.hexdigest(),
        structural=by_setting,palette=sha(bank.read_bytes()),
        controls=sha((HERE.parent/'latent/detail/unified-source/plan.json').read_bytes()),split=sha((HERE/'split.json').read_bytes()),
        python=platform.python_version(),pillow=PIL.__version__,numpy=np.__version__)
    target=HERE/('audit-'+platform.python_version().split('.')[1]+'.json')
    save(target,summary)
    print(target.name,summary['sequence'],counts,support,round(time.perf_counter()-t,2),flush=True)
    assert len(seals)==n and collision['crossSplitNear']==0
if __name__=='__main__':run()
