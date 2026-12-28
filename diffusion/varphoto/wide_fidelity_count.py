"""Nested training-count ablation. The last two correlated responses remain evaluation-only.

A previously fitted eight-response model is used solely as a separate reference
for native rendering drift. Its training examples include the holdout and its
own score is therefore excluded from the held-response comparison.
"""
from wide_fidelity_review import *

COUNTS=(1,2,3,4,6)
ALL=COUNTS+(8,)
LOCKED=dict(SETTINGS)['tied']

def verify_seeds(first):
    rng=np.random.default_rng(6892129)
    seeds={}
    for i in range(24):
        a=int(rng.integers(1000,2**30))
        b=a^64
        one=first.text('a fox',a)
        two=first.text('a fox',b)
        bits=[first.alphabet.index(line.split('|')[1][3])//16 for line in (one,two)]
        assert set(bits)=={0,1}
        seeds[i]=[a,b] if bits[0]==0 else [b,a]
    return seeds

def readout(pix,held,full,mean,xt):
    # Score each held-out response individually, then average within center.
    scores=stats([measures(pix,u) for u in held])
    return dict(heldRGB=scores['rgb'],heldSSIM=scores['ssim'],heldEdgeCos=scores['edgeCos'],
                heldRawRGB=float(np.mean([rms(xt-u) for u in held])),
                toFullCenter=rms(pix-mean),toFullRender=rms(pix.astype('f')-full),
                toFullRenderSSIM=measures(pix,full)['ssim'],prefixToMean=rms(xt-mean))

def estimate(tag):
    out=STUDY/tag
    assert tag.isalnum() and out.parent==STUDY and not out.exists()
    out.mkdir()
    first=Iris(STUDY/'coherent',False)
    f=FidelityFitter(2,**LOCKED)
    seeds=verify_seeds(first)
    x=np.load(DATA/'samples.npy',mmap_mode='r')
    assert x.shape==(24,1,2,8,128,192,3)
    catalog=read(DATA/'classes.json')
    records=[]
    for i in range(len(x)):
        prompt=first.prior['prompts'][19+i]
        data=x[i,0]
        # Fit strictly nested prefixes. The separate full reference is read
        # from its own earlier build, never used to fit a smaller field.
        address={n:f.project(data[:,:n].mean(1,dtype='f')) for n in COUNTS}
        address[8]=first.r[(608+i)*4:(609+i)*4:3]
        for center,seed in enumerate(seeds[i]):
            p,step,roll=tape(first,seed)
            assert p[3]//16==center
            line=first.text(prompt,seed)
            held=data[center,6:8]
            mean=data[center].mean(0,dtype='f')
            pred={n:sim(first,k[center],step,roll) for n,k in address.items()}
            assert np.array_equal(pred[8],first.palette[list(first.sample(line))[-1][1]])
            row=dict(index=i,center=center,seed=seed,prompt=prompt,tape=sha(line.encode()),
                     name=catalog[i]['name'],held=[sha(t) for t in held],
                     drift=rms(data[center].astype('f')-mean),trials={})
            for n in ALL:
                pix=pred[n]
                metrics=readout(pix,held,pred[8],mean,data[center,:n].mean(0,dtype='f'))
                if n==8:
                    metrics={k:v for k,v in metrics.items() if not k.startswith('held')}
                row['trials'][n]=dict(field=sha(address[n][center]),pixels=sha(pix),
                                      metrics=metrics)
            records.append(row)
    results={n:stats([r['trials'][n]['metrics'] for r in records]) for n in ALL}
    for k,v in results.items():print(k,' '.join(f'{a}={b:.4f}' for a,b in v.items()),flush=True)
    boot={}
    # Paired bootstrap at the noun level: each of the two centers stays together.
    rng=np.random.default_rng(11409)
    pick=rng.integers(24,size=(3000,24))
    for n in COUNTS:
        delta=np.array([r['trials'][n]['metrics']['heldRGB']-r['trials'][6]['metrics']['heldRGB'] for r in records])
        pool=delta.reshape(24,2).mean(1)
        ci=np.percentile(pool[pick].mean(1),[2.5,97.5]).tolist()
        boot[n]=dict(extraRMSEvsSix=float(delta.mean()),pairedNounCI=ci)
    print('vs 6',boot,flush=True)
    write(out/'estimated.json',dict(sizes=COUNTS,sourceDigest=sha(DATA/'samples.npy'),
           fitParameters=LOCKED,source=sha(Path(__file__)),fitCode=sha(Path(__file__).with_name('wide_fidelity.py')),
           rows=records,overview=results,paired=boot))

def compiled(tag):
    out=STUDY/tag
    assert tag.isalnum() and out.parent==STUDY and out.is_dir()
    plan=read(out/'estimated.json')
    assert plan['source']==sha(Path(__file__)) and plan['sourceDigest']==sha(DATA/'samples.npy')
    records=plan['rows']
    rows,batch,provenance=native.bank(DATA)
    x=np.load(DATA/'samples.npy',mmap_mode='r')
    imgs=[];evidence=[]
    for count in ALL:
        if count!=8:
            class Prefix(FidelityFitter):
                def local_model(self,raw):
                    assert raw.shape==(2,count,128,192,3)
                    return raw.mean(1,dtype='f'),*controls(locked=True),float(count)
            native.Fitter=lambda threads:Prefix(threads,**LOCKED)
            sub=out/f'n{count}'
            meta=dict(provenance,kind='teacher response prefixes',n=count,
                      sourceStudy=sha(Path(__file__)),sourceFit=sha(Path(__file__).with_name('wide_fidelity.py')),
                      sourceShape=provenance['shape'],shape=[24,1,2,count,128,192,3])
            meta['fullBank']=meta.pop('samples')
            meta['samples']=sha(np.ascontiguousarray(x[:,:,:,:count]))
            native.build(sub,rows,lambda i,j:np.ascontiguousarray(batch(i,j)[:,:count]),meta,2,bank_dir=DATA)
        else:sub=STUDY/'coherent'
        m=Iris(sub,False)
        scores=[]
        assert sha(sub/'transition.u16')==sha(SRC/'transition.u16')
        assert sha(sub/'decoder.u16')==sha(SRC/'decoder.u16')
        with (sub/'clusters.u16').open('rb') as q:
            assert sha(q.read((SRC/'clusters.u16').stat().st_size))==sha(SRC/'clusters.u16')
        for i,r in enumerate(records):
            line=m.text(r['prompt'],r['seed'])
            res=r['trials'][str(count)]
            assert sha(line.encode())==r['tape']
            p=native_frame(m,line)
            assert sha(p)==res['pixels'] and m.choices['states'][2]%2==r['center']
            assert sha(m.r[4*m.choices['style']+3*r['center']])==res['field']
            scores.append(p)
        print('checked',count,len(scores),'native renders',flush=True)
        evidence.append(dict(n=count,digest=sha(sub/'Latent.ttf'),bytes=(sub/'Latent.ttf').stat().st_size,
                             checked=len(scores),medianMs=float(np.median(m.font.times))))
        imgs.append(scores)
        del m
    report=dict(records=sha(out/'estimated.json'),fullReference=sha(STUDY/'coherent/Latent.ttf'),
                fonts=evidence,nativeFrames=sum(r['checked']for r in evidence))
    write(out/'verified.json',report)
    for src in NOTICES:shutil.copyfile(BASE/src,out/src)
    order=sorted(range(len(records)),key=lambda i:records[i]['drift'])
    panels=[]
    for j in [0,12,24,35,43,46,47]:
        i=order[j];r=records[i]
        panels.append((r['name'],r['seed'],[imgs[k][i] for k in (0,1,3,4,5)]))
    board(out/'count.png',panels,'Harbor    /    How much does each local training draw add?',
          'Same seed in every column. Rows ordered by within-design variation, from the lowest spread to the highest.',
          ['1 response','2 responses','4 responses','6 responses','8 responses'],
          'All columns are TTF output. The 8-response reference includes the two reserved responses and is excluded from holdout scores.')

if __name__=='__main__':
    with threadpool_limits(limits=1):
        if sys.argv[1]=='estimate':estimate(sys.argv[2])
        elif sys.argv[1]=='compile':compiled(sys.argv[2])
        else:raise ValueError(sys.argv[1])
