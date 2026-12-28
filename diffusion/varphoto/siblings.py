"""Check ordinary seeds and crossed regional and local noise components.
All main-diagonal entries come from native HarfBuzz shaping and match the
reference. Only use crossed off-diagonal entries for variance decomposition.
"""
from numerical import *
import shutil
from itertools import combinations
sys.path.append(str(ROOT.parent/'varorigin'))
from factorial import variance,average
def measure(x):
    # group, region seed, local tape, row, column, channel
    assert len(x)==32 and x.dtype==np.uint8
    diag=x[:,np.arange(x.shape[1]),np.arange(x.shape[2])]
    pairs=list(combinations(range(diag.shape[1]),2))
    a,b=map(list,zip(*pairs))
    def report(z):
        return dict(median=float(np.median(z)),p10=float(np.percentile(z,10)),p90=float(np.percentile(z,90)),mean=float(np.mean(z)))
    def rms(z):
        return np.sqrt(np.square(z).mean((-3,-2,-1)))
    # 12 x 8 contrast-normalized luma suppresses overall brightness and tint.
    def colorless(q):
        p=q@np.array([.299,.587,.114],'f')
        p=p.reshape(*p.shape[:-2],-1)
        p-=p.mean(-1,keepdims=True)
        p/=np.maximum(.001,np.linalg.norm(p,axis=-1,keepdims=True))
        return p
    raw=average(diag,1)
    low=average(diag,16)
    norm=colorless(low)
    delta=low[:,a]-low[:,b]
    gap=rms(delta)
    eff=1-(norm[:,a]*norm[:,b]).sum(-1)
    return dict(full=variance(average(x,1))['nested'],coarse=variance(average(x,16))['nested'],
              changes=dict(rgb=report(rms(raw[:,a]-raw[:,b])),coarse=report(gap),
                coarseAbove12=int((gap>12).sum()),pairs=int(gap.size),distance=report(eff),
                distanceAbove05=int((eff>.05).sum())),byMode=np.median(gap,1).tolist())
def run(name,case,repeats=4):
    d=PH/'comparisons'/case
    d.mkdir(exist_ok=True,parents=True)
    model=Iris('lumen/'+name,False)
    for item in ['COMMONS-CREDITS.txt','TF-FLOWERS-CREDITS.txt','LICENSE-Metadata.txt']:
        old=model.d/item
        if (d/item).exists():assert sha(old.read_bytes())==sha((d/item).read_bytes())
        else:shutil.copyfile(old,d/item)
    prompts=['a cat','a dog']
    labels=model.prior['prompts']
    assert model.meta['prefix']==8
    qHash=sha((model.d/'Latent.ttf').read_bytes())
    t0=time.perf_counter()
    rows=[]
    summary={}
    out=np.empty((2,32,repeats,repeats,128,192,3),'u1')
    for i,phrase in enumerate(prompts):
        for k in range(32):
            batch=[model.text(phrase,k+32*t) for t in range(repeats)]
            p=batch[0].index('|')+1
            for a,left in enumerate(batch):
                for b,right in enumerate(batch):
                    assert left[:p+1]==right[:p+1]
                    # The regional prefix includes an eighth background digit.
                    # This digit has no effect on these full-frame priors.
                    text=left[:p+8]+right[p+8:]
                    idx=list(model.sample(text))[-1][1]
                    assert model.choices['style']==labels.index(phrase)*32+k
                    if a==b:
                        assert text==left
                        rendered=model.font.shape(text,model.steps)
                        assert np.array_equal(rendered,idx)
                        idx=rendered
                    out[i,k,a,b]=model.palette[idx]
                    rows.append(dict(prompt=phrase,seed=k+32*a,tail=k+32*b,native=a==b,text=sha(text.encode()),rgb=sha(out[i,k,a,b]),choices=model.choices))
            if k%8==7:print(name,phrase,k+1,'modes',len(model.font.times),'shapes',round(time.perf_counter()-t0,2),flush=True)
        summary[phrase]=measure(out[i])
    diag=out[:,:,np.arange(repeats),np.arange(repeats)]
    np.save(d/(name+'.npy'),diag)
    put(d/(name+'.json'),dict(name=name,font=qHash,digest=sha(np.ascontiguousarray(diag)),grid=sha(out),repeats=repeats,
                rows=rows,summary=summary,native=len(model.font.times),timing=np.percentile(model.font.times,[50,95]).tolist()))
    print(name,'finished',[(k,v['coarse'],v['changes']['coarseAbove12']) for k,v in summary.items()],flush=True)
if __name__=='__main__':run(*sys.argv[1:3])
