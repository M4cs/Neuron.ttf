"""Free synthesis with matched noise, latent samples and text. No target arrays."""
from detail import *
from infer import Sampler
from check import capture
from collections import defaultdict
G=OUT/'vocab'
BASE=OUT/'wide'
def group(b):
    source=Sampler(BASE,BASE)
    yield 'Wide 12288',source
    for name in ('special','shared'):
        d=G/(str(b)+'-'+name)
        yield ('6 x '+str(b//6) if name=='special' else 'Shared '+str(b)),Sampler(d,d,source=BASE)
def proof(a):
    models=list(group(a.budget))
    data=[]
    for k in a.keys:
        for seed in a.seeds:
            ref=None
            for label,m in models:
                text=m.text(m.meta['prompts'][k],seed)
                z,x=m.test(text)
                if ref is None:ref=z
                else:assert np.array_equal(z,ref)
                data.append((label+' / '+str(seed),m.font,text,8))
    capture(G/a.proof,data,3,a.zoom,False)
def benchmark(a):
    data=[]
    for label,m in group(a.budget):
        records=[];images=[]
        for i,p in enumerate(m.meta['prompts']):
            for n in range(32):
                t=m.text(p,n)
                z,x=m.test(t,None if n in (0,1) else [8])
                records.append(z);images.append(x)
        v=np.stack(images);u=np.stack(records)
        if not data:
            reference=v
            tokens=u
        else:assert np.array_equal(tokens,u)
        # Changes relative to an uncompressed prompt-only output. This is
        # a preservation metric. It does not measure ground-truth accuracy.
        exact=np.mean(reference==v,axis=(1,2))
        pal=np.asarray(m.meta['palette'],dtype='int16')
        err=np.abs(pal[:,None]-pal[None]).mean(-1)
        mae=err[reference,v].mean((1,2))
        p=v.reshape(-1,128,192);q=reference.reshape(-1,128,192)
        h=np.zeros((len(v),3),'int64')
        for d in (1,2):
            aa=np.diff(p,axis=d)!=0;bb=np.diff(q,axis=d)!=0
            h+=np.stack([k.sum((1,2)) for k in (aa,bb,aa&bb)],1)
        per=2*h[:,2]/h[:,:2].sum(1)
        msec=np.array(m.font.times)
        metrics=dict(label=label,bytes=m.meta['bytes'],glyphs=m.meta['glyphs'],verified=len(v),
            hash=digest(m.font.path),agreement=float(exact.mean()),rgbMAE=float(mae.mean()),edgeF1=float(per.mean()),
            medianMs=float(np.median(msec)),p95=float(np.percentile(msec,95)))
        print(metrics,flush=True)
        data.append(metrics)
        if len(data)==2:first=exact
        if len(data)==3:metrics.update(wins=int((exact>first).sum()),ties=int((exact==first).sum()),losses=int((exact<first).sum()))
    put(G/str(a.budget)/'free.json',data)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('budget',type=int)
    p.add_argument('--proof')
    p.add_argument('--keys',type=int,nargs='+',default=[0,1,2,3])
    p.add_argument('--seeds',type=int,nargs='+',default=[0])
    p.add_argument('--zoom',type=int,default=2)
    a=p.parse_args()
    if a.proof:proof(a)
    else:benchmark(a)
