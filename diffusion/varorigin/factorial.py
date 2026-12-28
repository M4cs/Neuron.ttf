"""Crossed mode × regional selectors × local tape. All other controls remain fixed."""
from origin import *
from itertools import combinations

def variance(a):
    # Exact finite ANOVA per pixel, pooled over each prompt separately.
    # E[Var(X|style,regional)] includes tape interactions and is reported as the tape share.
    names=['mode','regions','local']
    grand=a.mean((0,1,2),keepdims=True)
    v=[]
    for mask in range(8):
        axes=tuple(i for i in range(3) if not (mask & (1<<i)))
        marginal=a.mean(axes,keepdims=True)
        d=marginal-grand
        variance=double_mean_square(d)-sum(v[j] for j in range(mask) if (mask&j)==j)
        v.append(variance)
    total=sum(v)
    parts={'+'.join(name for i,name in enumerate(names) if (j>>i)&1):100*float(v[j]/total) for j in range(1,8)}
    assert abs(sum(parts.values())-100)<1.e-5
    assert min(parts.values())>-.001
    return dict(total=total,componentsPct=parts,nested=dict(mode=100*v[1]/total,regionsWithinMode=100*(v[2]+v[3])/total,localWithinBoth=100*sum(v[4:])/total),
                conditionalPct={name:100*sum(v[j] for j in range(1,8) if (j>>i)&1)/total for i,name in enumerate(names)})
def double_mean_square(x):return float(np.mean(np.square(x),dtype='f8'))
def compare(a):
    # All unordered pairs, holding the other axes fixed. Equal numbers under each class.
    result={}
    for idx,k in enumerate(['mode','regions','local']):
        pooled=np.moveaxis(a,idx,0)
        vals=[]
        for i,j in combinations(range(len(pooled)),2):
            dif=pooled[i].astype('f4')-pooled[j]
            change=100*(dif!=0).any(-1).mean((-2,-1))
            low=average(dif,16)
            rms=np.sqrt((dif**2).mean((-3,-2,-1)))
            rm16=np.sqrt((low**2).mean((-3,-2,-1)))
            vals.extend(dict(changed=float(x),rmse=float(y),rmse16=float(z))for x,y,z in zip(change.ravel(),rms.ravel(),rm16.ravel()))
        result[k]=vals
    return result
def main(p,n):
    assert 2<=n<=8
    path=p.target
    # Use fixed independent seeds for the crossed local/region factors.
    rseeds=[0,1,42,519,73,923,477,7229][:n];tseeds=[0,3007,542,88,305,70,924,830][:n]
    shape=(len(p.labels),p.modes,n,n,128,192,3)
    grid=np.lib.format.open_memmap(path/'grid.npy',mode='w+',dtype='u1',shape=shape)
    manifest=[];begin=time.monotonic()
    extra={k:[]for k in ['order','roll','background']};extras=[]
    for cl,label in enumerate(p.labels):
        for group in range(p.modes):
            for j,region in enumerate(rseeds):
                for k,tape in enumerate(tseeds):
                    text=p.compose(cl,group,region,tape)
                    native=(j==0 and k==0)
                    x=p.eval(text,check=native)
                    assert p.last['choices']['style']==group+cl*p.modes
                    grid[cl,group,j,k]=x
                    manifest.append(dict(**p.last,classId=cl,group=group,region=region,tape=tape,regionIndex=j,tapeIndex=k,slot=len(manifest)))
            start=grid[cl,group,0,0]
            for key,param in [('order',dict(order=tseeds[1])),('roll',dict(roll=tseeds[1])),('background',dict(back=23))]:
                text=p.compose(cl,group,**param)
                x=p.eval(text)
                outcome=rgbpairs(start,x)
                extras.append(dict(**p.last,tag=key,classId=cl,group=group,**outcome))
                extra[key].append(outcome)
        grid.flush()
        print(label,p.u,'generated',p.hp,'native',round(time.monotonic()-begin,1),'seconds',flush=True)
    lines(path/'grid.jsonl',manifest);lines(path/'separate.jsonl',extras)
    moments=[];measures={k:[]for k in ['mode','regions','local']}
    for cl,label in enumerate(p.labels):
        a=grid[cl]
        for k in [1,4,16]:
            sub=average(a,k)
            v=variance(sub)
            moments.append(dict(label=label,scale=k,**v))
            del sub
        for name,values in compare(a).items():measures[name].extend(values)
    factors={}
    for k in [1,4,16]:
        candidates=[r for r in moments if r['scale']==k]
        weights=np.asarray([r['total'] for r in candidates]);weights/=weights.sum()
        factors[str(k)]={q:{f:float(np.sum([r[q][f]*w for r,w in zip(candidates,weights)]))for f in candidates[0][q]}for q in ['nested','componentsPct','conditionalPct']}
        print('block',k,factors[str(k)]['nested'],flush=True)
    report=dict(dimensions=list(shape),rseeds=rseeds,tseeds=tseeds,globalDraws=p.codes,
      generated=p.u,nativeChecks=p.hp,matchedPixels=p.hp*128*192,medianNativeMs=float(np.median(p.model.font.times)),factors=factors,perLabel=moments,
      allPairs={k:dict(n=len(v),**loss_summary(v))for k,v in measures.items()},
      matchedOthers={k:loss_summary(v)for k,v in extra.items()},recordHash=sha((path/'grid.jsonl').read_bytes()),distinct=len({r['pixelHash']for r in manifest}),
      explanation='Nested variance within each caption, equally weighted modes first, regional selectors conditional on mode, remaining local variance including interactions. Crossed conditional effects overlap.')
    save(path/'factorial.json',report)
    # Regular UI-style seeds 0..31, with their actual (nonuniform) mode frequencies.
    natural=[];frames=[]
    for cl,label in enumerate(p.labels):
        for seed in range(32):
            text=p.model.text(label,seed)
            x=p.eval(text,check=seed in [13,31])
            natural.append(dict(**p.last,seed=seed,classId=cl,group=p.last['choices']['style']-cl*p.modes,slot=len(frames)))
            frames.append(x)
    lines(path/'natural.jsonl',natural);np.save(path/'natural.npy',np.stack(frames))
    print('total native',p.hp,'median',round(np.median(p.model.font.times),3),'ms','elapsed',round(time.monotonic()-begin,1),'seconds')
if __name__=='__main__':
    a=options(__doc__);a.add_argument('--draws',type=int,default=4)
    opts=a.parse_args()
    main(Probe(opts),opts.draws)
