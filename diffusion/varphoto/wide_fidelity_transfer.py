"""Evaluate preselected high-resolution projection settings on 27 additional subjects.

This uses the exact numerical sampler as a transfer of the fitting algorithm.
The 27 classes are separate from method selection but each still contributes
its own two groups of training responses to all three fits. The numerical
comparison cannot establish generation for previously unseen subjects.
"""
from wide_fidelity_review import *

def extra(tag):
    base=LAB/'all-canonical-fit'
    out=STUDY/tag
    assert tag.isalnum() and out.parent==STUDY and not out.exists()
    src=B/'bank-all-canonical'
    raw=np.load(src/'samples.npy',mmap_mode='r')
    labels=[r['name']for r in read(src/'classes.json')]
    assert labels[:24]==[r['name'] for r in read(DATA/'classes.json')] and len(labels)==51
    assert sha(src/'samples.npy')==read(base/'wide-plan.json')['provenance']['samples']
    baseline=Iris(base,False)
    cp=responses()
    alternatives={k:FidelityFitter(2,cache=cp,**dict(SETTINGS)[opt]) for k,opt in [('tied','tied'),('residual','guard')]}
    rng=np.random.default_rng(41247983)
    rows=[]
    for i,name in enumerate(labels[24:],24):
        x=raw[i,0]
        means=x.mean(1,dtype='f')
        field={}
        slot=608+i
        for mode,f in alternatives.items():
            proj,even,bridge,wings,support=f.local_model(x)
            assert support>=4
            field[mode]=(f.spatial(proj),(even,bridge,wings))
        for seed in rng.integers(1,2**31,size=8):
            seed=int(seed)
            p,st,rl=tape(baseline,seed)
            prompt=baseline.prior['prompts'][19+i]
            line=baseline.text(prompt,seed)
            assert line.split('|')[1]==baseline.text('a fox',seed).split('|')[1]
            _,expected=list(baseline.sample(line))[-1]
            assert baseline.choices['style']==slot
            states=[v%2 for v in baseline.choices['states']]
            mixed=len(set(states))>1
            center=states[2]
            goal=means[center]
            scores={'initial':measures(baseline.palette[expected],goal)}
            for key,(entries,prior) in field.items():
                sites,chosen=code(baseline,baseline.directions,p,entries,prior)
                assert chosen[2]==center and len(set(chosen[::2]))==1
                pixels=sim(baseline,sites,st,rl)
                scores[key]=measures(pixels,goal)
            rows.append(dict(name=name,seed=seed,prompt=prompt,center=center,mixed=mixed,scores=scores))
    summary={}
    for k,panel in [('all',rows),('clean',[r for r in rows if not r['mixed']])]:
        stats0={arm:stats([r['scores'][arm] for r in panel]) for arm in MODELS}
        wins={arm:{metric:sum(r['scores'][arm][metric]<r['scores']['initial'][metric] for r in panel)for metric in ('rgb','luma','edge')}for arm in ['tied','residual']}
        summary[k]=dict(n=len(panel),scores=stats0,wins=wins)
        print(k,len(panel),[(arm,round(m['rgb'],3),round(m['ssim'],4),round(m['edgeCos'],3))for arm,m in stats0.items()],wins,flush=True)
    out.mkdir()
    write(out/'transfer.json',dict(source=sha(src/'samples.npy'),font=sha(base/'Latent.ttf'),
              code=sha(Path(__file__)),note='Numerical only. Transfer of the estimator to 27 more teacher banks. All targets are training means.',
              summary=summary,rows=rows))

if __name__=='__main__':
    with threadpool_limits(limits=1):extra(sys.argv[1])
