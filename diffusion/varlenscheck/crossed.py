"""Matched text factors and ordinary seeds. All comparisons stay within caption."""
from audit import *
REGIONS=(0,1,42);LOCAL=(0,3007,542)
def descriptors(pix):
    coarse=pool(pix,16)
    lum=pool(pix,8)@L
    gx,gy=np.gradient(lum,axis=(1,2))
    edges=np.sqrt(gx*gx+gy*gy)
    return coarse,normalized(lum),normalized(edges)
def differences(a,b,desc,i,j):
    p,l,e=desc
    da=a.astype('f4')-b
    return dict(pixelPct=float(100*np.any(da,axis=2).mean()),rmse=float(np.sqrt(np.mean(da**2))),
         coarseRMSE=float(np.sqrt(np.mean((p[i]-p[j])**2))),lumaNCC=float(np.clip(l[i]@l[j],-1,1)),edgeNCC=float(np.clip(e[i]@e[j],-1,1)))
def finite(a):
    # Three nested sources of variance, in causal order. Mode gets between-mode means.
    a=a.astype('f4')
    meanLocal=a.mean(2,keepdims=True)
    meanRegion=meanLocal.mean(1,keepdims=True)
    grand=meanRegion.mean(0,keepdims=True)
    mse=lambda x:float(np.mean(x*x,dtype='f8'))
    vals=[mse(meanRegion-grand),mse(meanLocal-meanRegion),mse(a-meanLocal)]
    assert abs(sum(vals)-mse(a-grand))<max(1e-5,sum(vals)*1e-5)
    return vals
def once(p):
    args=p.args;n=p.n;draws=args.draws
    bank=[];panels=[];extra=[]
    sample=lambda i,mode,r,t:dict(kind='grid',classId=i,category=p.labels[i],prompt=p.captions[i],mode=mode,
            region=REGIONS[r],local=LOCAL[t],regionIndex=r,localIndex=t,sky=0)
    shape=(len(p.labels),n,draws,draws)
    tot=int(np.prod(shape))+len(p.labels)*args.seeds
    out=np.lib.format.open_memmap(args.out/'frames.npy',mode='w+',dtype='u1',shape=(tot,128,192,3))
    start=time.monotonic()
    def push(r,steps=()):
        x,info=p.evaluate(r,steps)
        r.update(info,slot=len(bank));out[len(bank)]=x
        bank.append(r)
    for cl,c in enumerate(p.labels):
        for k in range(n):
            for r,t in itertools.product(range(draws),repeat=2):
                item=sample(cl,k,r,t)
                steps=[]
                if r==t==0 and k%8==0:steps=[0,1,8,16]if cl in [0,5,8,18] and k==0 else [16]
                push(item,steps)
        # The foreground and lighting stay fixed while one part changes.
        base=sample(cl,0,0,0)
        x0=out[cl*n*draws**2].copy()
        for kind,value in [('order',LOCAL[1]),('roll',LOCAL[1]),('sky',23)]:
            a=dict(base,**{kind:value})
            x,info=p.evaluate(a,[16] if cl==0 else [])
            desc=descriptors(np.stack([x0,x]))
            extra.append(dict(tag=kind,record=dict(a,**info),change=differences(x0,x,desc,0,1)))
        text=p.text(base);bar=text.index('|')
        startstate=bank[cl*n*draws**2]['choices']['states']
        for j in range(6):
            at=bar+2+j
            # Move a single digit by half the alphabet, all remaining characters unchanged.
            changed=text[:at]+p.m.alphabet[(p.m.alphabet.index(text[at])+16)%32]+text[at+1:]
            assert sum(a!=b for a,b in zip(text,changed))==1
            tokens,idx=list(p.m.sample(changed))[-1]
            x=p.m.palette[idx]
            if cl in [0,5,18]:
                assert np.array_equal(p.m.font.shape(changed,16),idx)
                p.checks+=1
            desc=descriptors(np.stack([x0,x]))
            info=dict(category=c,letter=j,hash=sha(changed.encode()),pixels=sha(x),states=p.m.choices['states'],
                      changedStates=sum(k!=v for k,v in zip(startstate,p.m.choices['states'])))
            extra.append(dict(tag='letter',record=info,change=differences(x0,x,desc,0,1)))
        if cl%5==0:print('Crossed',c,len(bank),'frames',p.checks,'native',round(time.monotonic()-start,1),'s',flush=True)
    for cl,prompt in enumerate(p.prompts):
        for seed in range(args.seeds):
            item=dict(kind='natural',classId=cl,prompt=prompt,category=p.labels[cl],seed=seed)
            push(item,[16]if seed==0 else [])
    out.flush()
    assert len(bank)==tot
    lines(args.out/'frames.jsonl',bank);lines(args.out/'one-letter.jsonl',extra)
    put(args.out/'generation.json',dict(elapsed=time.monotonic()-start,shape=list(map(int,shape)),seedCount=args.seeds,
            classes=p.labels,reachable=p.reach,codes=p.codes,extra=len(extra),generated=len(bank),native=p.checks,
            verifiedPixels=p.checks*128*192,medianShapeMs=float(np.median(p.m.font.times)),pixels=sha(out),
            records=digest(args.out/'frames.jsonl'),probes=digest(args.out/'one-letter.jsonl')))
    print('Main samples',len(bank),'additional probes',len(extra),'HB checks',p.checks,flush=True)
def variance(args):
    begin=time.monotonic()
    m=read(args.out/'generation.json')
    shape=m['shape'];n,d=shape[1:3]
    rgb=np.load(args.out/'frames.npy',mmap_mode='r')
    rows=records(args.out/'frames.jsonl')
    grid=rgb[:np.prod(shape)].reshape(*shape,128,192,3)
    names=['mode','regions','fine']
    pairs=collections.defaultdict(list);perClass={}
    def changes(x):return {k:stats([r[k]for r in x])for k in x[0]}
    def compact(r):
        return dict(**changes(r),identical=sum(v['pixelPct']==0 for v in r),coarseBelow5=sum(v['coarseRMSE']<5 for v in r),
             coarseBelow12=sum(v['coarseRMSE']<12 for v in r),lumaAbove95=sum(v['lumaNCC']>.95 for v in r))
    naturalRows=rows[np.prod(shape):]
    for cl,c in enumerate(m['classes']):
        x=grid[cl]
        flat=x.reshape(-1,128,192,3);desc=descriptors(flat)
        sources=dict(raw=finite(x),coarse=finite(desc[0].reshape(n,d,d,-1)),structure=finite(desc[1].reshape(n,d,d,-1)),edges=finite(desc[2].reshape(n,d,d,-1)))
        clPairs=collections.defaultdict(list)
        indexes=np.arange(n*d*d).reshape(n,d,d)
        for axis,tag in enumerate(names):
            for case in np.moveaxis(indexes,axis,-1).reshape(-1,indexes.shape[axis]):
                # Pair all regional and local draws. Compare modes against the next cyclic mode once.
                slots=itertools.combinations(case,2) if axis or n<=4 else zip(case,np.roll(case,-1))
                for a,b in slots:clPairs[tag].append(differences(flat[a],flat[b],desc,a,b))
        natural=[r for r in naturalRows if r['classId']==cl]
        frames=rgb[[r['slot']for r in natural]]
        desc=descriptors(frames)
        for i,j in itertools.combinations(range(len(natural)),2):
            item=differences(frames[i],frames[j],desc,i,j)
            clPairs['seeds'].append(item)
            same=natural[i]['choices']['style']==natural[j]['choices']['style']
            clPairs['seedSameMode'if same else 'seedOtherMode'].append(item)
        for tag,items in clPairs.items():pairs[tag].extend(items)
        perClass[c]=dict(variances=sources,changes={k:compact(v)for k,v in clPairs.items()},
             modesInSeeds=len({r['choices']['style']for r in natural}),seedFrames=len({r['pixels']for r in natural}))
    for rec in records(args.out/'one-letter.jsonl'):pairs[rec['tag']].append(rec['change'])
    allvariance={}
    for name in ['raw','coarse','structure','edges']:
        sums=np.sum([m['variances'][name]for m in perClass.values()],0)
        allvariance[name]=dict(zip(names,(100*sums/max(sums.sum(),1.e-9)).tolist()))
    report=dict(shares=allvariance,paired={tag:compact(items)for tag,items in pairs.items()},categories=perClass,
         definitions='Nested variance of mode means, within-mode regional means and residual tape. Weighted by within-caption variance. Structure is normalized 24x16 luma. Edges use 24x16 gradient magnitude.',
         elapsed=time.monotonic()-begin)
    put(args.out/'variation.json',report)
    print('Variance',allvariance,flush=True)
    for tag,values in report['paired'].items():print(tag,{k:round(values[k]['median'],3)for k in ['coarseRMSE','lumaNCC','pixelPct']},values['identical'],'unchanged',flush=True)
if __name__=='__main__':
    args=cli();setup(args);once(Probe(args));variance(args)
