"""Numerical count confirmation. 27 disjoint nouns and tapes, same teacher and projection."""
from wide_fidelity_count import *

def check_extra(tag):
    out=STUDY/tag
    assert tag.isalnum() and out.parent==STUDY and not out.exists()
    src=B/'bank-all-canonical'
    x=np.load(src/'samples.npy',mmap_mode='r')
    names=[r['name'] for r in read(src/'classes.json')]
    known={r['name']for r in read(DATA/'classes.json')}
    assert len(names)==51 and len(known)==24 and set(names[:24])==known and not set(names[24:])&known
    m=Iris(LAB/'all-canonical-fit',False)
    f=FidelityFitter(2,**LOCKED)
    rng=np.random.default_rng(91834235)
    cases=[]
    for j in range(24,51):
        data=x[j,0]
        fields={n:f.project(data[:,:n].mean(1,dtype='f'))for n in ALL}
        a=int(rng.integers(1,2**30))
        for seed in (a,a^64):
            p,st,rl=tape(m,seed)
            bit=p[3]//16
            held=data[bit,6:8]
            full=data[bit].mean(0,dtype='f')
            images={n:sim(m,fields[n][bit],st,rl)for n in ALL}
            values={n:readout(images[n],held,images[8],full,data[bit,:n].mean(0,dtype='f'))for n in COUNTS}
            d=rms(data[bit,0].astype('f')-data[bit,1])
            cases.append(dict(name=names[j],seed=int(seed),center=int(bit),prefixDistance=d,values=values))
    assert len(cases)==len({(c['name'],c['center']) for c in cases})==54
    sets={str(n):[n]*54 for n in COUNTS}
    sets['adaptive']=[2 if c['prefixDistance']<=6 else 4 for c in cases]
    pick=rng.integers(0,27,size=(3000,27))
    summary={}
    for key,opt in sets.items():
        rows=[r['values'][n]for r,n in zip(cases,opt)]
        gap=np.array([a['heldRGB']-b['values'][6]['heldRGB']for a,b in zip(rows,cases)]).reshape(27,2).mean(1)
        ci=np.percentile(gap[pick].mean(1),[2.5,97.5]).tolist()
        summary[key]=dict(means=stats(rows),avgN=float(np.mean(opt)),delta=float(gap.mean()),pairedBootstrap=ci)
        print(key,round(np.mean(opt),3),round(summary[key]['means']['heldRGB'],4),round(summary[key]['means']['heldSSIM'],5),
              round(summary[key]['delta'],4),np.round(ci,4),flush=True)
    out.mkdir()
    write(out/'extra-counts.json',dict(source=sha(src/'samples.npy'),code=sha(Path(__file__)),results=summary,rows=cases,
          note='Disjoint noun confirmation. Numerical sampler only. The held images are correlated perturbations.'))

if __name__=='__main__':
    with threadpool_limits(limits=1):check_extra(sys.argv[1])
