"""CPU-only, no held imagery. Preserve codebook, palette, grammar, quantile and fine noise."""
from harbortiers import *
from native import Iris,Font
from scipy.spatial import cKDTree

D=ROOT/'layers/harbor-transfer'
BANK=BASE/'ambient59'
GRID=ROOT/'camera/comparisons/heldmode'
RNGFONT='09fe9b82b548906453d759ecc87275aeb5b734cb2336a66f6483987ce119801a'
PETS=slice(192,256)
L=np.array([.299,.587,.114],np.float32)
def rms(x,axis=(-3,-2,-1)):
    return np.mean(x*x,axis=axis)**.5
def coarse(x,tile=4):
    return x.reshape(-1,64//tile,tile,96//tile,tile,3).mean((2,4))
def shown(x):
    return x.reshape(-1,64,2,96,2,3).mean((2,4),dtype='f4')
def corr(x,y):
    x=x.reshape(len(x),-1);y=y.reshape(len(y),-1)
    x=x-x.mean(1)[:,None];y=y-y.mean(1)[:,None]
    return (x*y).mean(1)/np.sqrt(np.maximum(1.e-8,(x*x).mean(1)*(y*y).mean(1)))
def losses(x,t):
    d=x-t;g=x@L;r=t@L
    ed=lambda m:np.stack([np.diff(m,axis=1)[:,:,:-1],np.diff(m,axis=2)[:,:-1]],-1)
    e=ed(g);f=ed(r)
    return dict(rgb=rms(d),coarse=rms(coarse(d)),faceCrop=rms(d[:,14:50,28:68]),
        edge=rms(e-f),edgeCos=corr(e,f),luma=corr(g,r),energy=rms(e)/rms(f))
def stats(x):return dict(mean=float(np.mean(x)),median=float(np.median(x)),p90=float(np.percentile(x,90)))
def report(data):return {k:stats(v)for k,v in data.items()}
def classmeans(t):
    return t.reshape(64,2,8,64,96,3).mean(2,dtype='f4')
def inputs():
    assert digest(SRC/'Latent.ttf')==FONT and digest(GRID/'random.json')==RNGFONT
    assert digest(BANK/'result.json')=='2da928d6c4e9f87542f65899884b52ffc19053d9a4e42cc87ba8d3a813cd771a'
    assert digest(BASE/'centers.npy')=='2d928ee21ab96322be53374aa9824a4cc54b274ba776300fb559520db8de4c69'
    data=read(BANK/'result.json')
    assert data==read(SRC/'components.json')['teacher'] and data['classes'][6:8]==['cat','dog']
    samples=[]
    for j,expected in enumerate(data['digests']):
        a=np.load(BANK/f'latent{j:03}.npy',allow_pickle=False)
        assert sha(a)==expected and a.shape==(19,16,64,96,3)
        samples.append(a[6:8])
    teach=np.stack(samples,1).reshape(64,2,8,64,96,3)
    center=np.load(BASE/'centers.npy').reshape(4096,4,3)
    clusters=np.fromfile(SRC/'clusters.u16','<u2').reshape(-1,2,2,64,96)
    assert sha(clusters)==read(SRC/'components.json')['posterior']
    mean=classmeans(teach)
    field=center.mean(1)[clusters[PETS][:,[0,1],[0,1]]]
    direct=rms(mean-field).mean(1);swapped=rms(mean[:,::-1]-field).mean(1)
    switch=swapped<direct
    teach[switch]=teach[switch,::-1]
    target=classmeans(teach)
    return teach,target,clusters,center,dict(switch=switch.tolist(),ordered=stats(np.minimum(direct,swapped)),opposite=stats(np.maximum(direct,swapped)))
def panel(key):
    if key=='random':
        p=read(GRID/'random.json')['results']['harbor']
        x=np.load(GRID/'harbor-random.npy')
        rows=p['cases']
    else:
        assert key=='ordinary'
        p=read(GRID/'harbor.json');x=np.load(GRID/'harbor.npy')
        rows=[r for r in p['rows']if r['native']]
    assert sha(x)==p['digest'] and p['font']==FONT
    x=x.reshape(-1,128,192,3)
    assert len(rows)==len(x)
    assert all(sha(y)==r.get('rgb',r.get('pixels')) for y,r in zip(x,rows))
    idx=np.array([r['choices']['style']-192 for r in rows])
    bit=np.array([r['choices']['states'][2]%2 for r in rows])
    mixed=np.array([len(set(r['choices']['states']))>1 for r in rows])
    return rows,shown(x),idx,bit,mixed
def expectation(source=SRC):
    # A context-weighted prediction under independent equally likely bright/dark neighbors.
    # All reveal times are equiprobable. A neighbor with the same reveal time is masked.
    token=np.fromfile(source/'transition.u16','<u2').reshape(4096,81,32)
    _,book,palette=loadcode(source)
    pts=palette[book].astype('f4')
    masses=np.zeros(81,'f4')
    cols=(np.arange(81)[:,None]//np.array([1,3,9,27]))%3
    for t in range(16):
        masses+=np.array([1-t/16,t/32,t/32])[cols].prod(1)/16
    assert np.allclose(masses.sum(),1)
    cond=[];uncertainty=[]
    for arr in np.array_split(token,16):
        rgb=pts[arr]
        mean=np.einsum('njkbc,j->nbc',rgb,masses,optimize=True)/32
        variance=(rgb.mean(3)**2).mean((2,3))@masses-np.square(mean.mean(1)).mean(1)
        cond.append(mean);uncertainty.append(variance)
    return np.concatenate(cond),np.maximum(0,np.concatenate(uncertainty))
def summarize():
    teach,target,clusters,center,alignment=inputs()
    expected,noise=expectation()
    print('fitted response group assignment',alignment['ordered'],alignment['opposite'])
    old=clusters[PETS][:,[0,1],[0,1]]
    print('teacher individual to group mean RMSE',stats(rms(teach.astype('f4')-target[:,:,None])))
    print('group mean to expected RGB',stats(rms(target-expected.mean(1)[old])))
    print('quantile std',stats(noise[old]**.5))
    for key in ['random','ordinary']:
        rows,x,idx,bit,mix=panel(key)
        print(key,len(x),'mixed',int(mix.sum()))
        for part in [~mix,mix]:
            select=target[idx[part],bit[part]]
            print('mixed'if part is mix else'coherent',{k:round(float(v.mean()),4)for k,v in losses(x[part],select).items()})
            print('reference to center, RGB expectation, native',*[stats(rms(x[part]-source[old[idx[part],bit[part]]]))for source in [center.mean(1),expected.mean(1)]])

def calibration(target,old,centers,moments=None):
    # Keep the same decoder, sampler and site count. Reassign a spatial address to
    # a trained posterior with appropriate expected native color and contrast.
    mu,var=expectation() if moments is None else moments
    rgb=mu.mean(1);hf=mu-rgb[:,None]
    sourceEdges=centers-centers.mean(1,keepdims=True)
    tree=cKDTree(rgb)
    result=old.copy()
    for index in range(len(old)):
        source=old[index]
        query=target[index].reshape(-1,3)
        _,neighbors=tree.query(query,k=12,workers=1)
        ids=np.column_stack((source.ravel(),neighbors))
        err=((rgb[ids]-query[:,None])**2).mean(-1)
        edge=((hf[ids]-sourceEdges[ids[:,:1]])**2).mean((-1,-2))
        energy=err+.30*edge+.35*var[ids]
        result[index]=ids[np.arange(len(query)),energy.argmin(1)].reshape(2,H,W)
    return result

def apply(d,keep_old=False):
    assert d.parent==D and d!=SRC and not d.exists()
    t,target,clusters,c,alignment=inputs()
    prior=read(SRC/'prior.json')
    ring=prior['ring']
    # Control quantile rounding: 31:1 smoothing introduces mixed states.
    # For this intervention only, use MAP for both outer wings of the two pets.
    for row in range(384,512):
        assert ring['bridge'][row][row%2]==[row]*32
        for wing in ring['wings'][row]:
            assert wing.count(row)==31
            if not keep_old:wing[:]=[row]*32
    old=clusters[PETS][:,[0,1],[0,1]]
    ref=calibration(target,old,c)
    print('projection changed fraction',float(np.mean(old!=ref)),flush=True)
    for bit in [0,1]:clusters[PETS,bit,bit]=ref[:,bit]
    d.mkdir()
    for file in ['codec.json','transition.u16','sampler.json','decoder.u16','direction.u16','world.u16','independent.u16',*CREDITS]:
        shutil.copyfile(SRC/file,d/file)
    put(d/'prior.json',prior)
    clusters.tofile(d/'clusters.u16')
    put(d/'fit.json',dict(source=FONT,labels=['cat','dog'],training=digest(BANK/'result.json'),projection=digest(d/'clusters.u16'),
        coherent=not keep_old,noise=.35,contrast=.30,nearest=12,change=float(np.mean(old!=ref)),assignment=alignment))
    compile_font(d)
def compile_font(d):
    assert d.parent==D and not (d/'Latent.ttf').exists()
    with (d/'compile.log').open('xb')as log:
        cmd=['node','--max-old-space-size=5400',str(COMPILER),str(d),str(d),'--layers','--pair']
        res=subprocess.run(cmd,cwd=HERE,stdout=log,stderr=subprocess.STDOUT)
    if res.returncode:raise RuntimeError((d/'compile.log').read_text()[-2000:])
    print(d.name,digest(d/'Latent.ttf'),(d/'Latent.ttf').stat().st_size,flush=True)
def build():
    assert D==ROOT/'layers/harbor-transfer'
    notices(D,SRC)
    apply(D/'projection')


def compare(key):
    dest=D/key
    assert not dest.exists()
    dst=D/'projection'
    original=Iris(SRC,False)
    trial=Iris(dst,False)
    assert np.array_equal(original.draw,trial.draw)
    oldFields=original.r;newFields=trial.r
    ring=trial.b
    rows,baseline,idx,bit,mix=panel(key)
    results=[];natives=[];begin=time.monotonic()
    for i,r in enumerate(rows):
        line=trial.text(r['prompt'],r['seed'])
        assert sha(line.encode())==r['text']
        original_idx=list(original.sample(line))[-1][1]
        assert sha(original.palette[original_idx])==r.get('rgb',r.get('pixels'))
        trial.r=newFields;trial.b=ring
        trial_idx=list(trial.sample(line))[-1][1]
        assert len(set(trial.choices['states']))==1 and trial.choices['states'][2]==r['choices']['states'][2]
        actual=trial.font.shape(line,trial.steps)
        assert np.array_equal(actual,trial_idx)
        full=trial.palette[actual]
        natives.append(full)
        if mix[i]:
            trial.r=oldFields
            coherent_only=trial.palette[list(trial.sample(line))[-1][1]]
            trial.r=newFields;trial.b=original.b
            projection_only=trial.palette[list(trial.sample(line))[-1][1]]
        else:
            coherent_only=original.palette[original_idx]
            projection_only=full
        results.append(shown(np.stack([coherent_only,projection_only,full])))
        if i%32==31:print(key,i+1,round(time.monotonic()-begin,2),'s',flush=True)
    controls=[]
    for phrase in original.prior['prompts']:
        if phrase in ['a cat','a dog']:continue
        line=trial.text(phrase,53)
        a=original.font.shape(line,16)
        b=trial.font.shape(line,16)
        assert np.array_equal(a,b)
        controls.append(dict(phrase=phrase,indices=sha(a)))
    dest.mkdir()
    np.save(dest/'native.npy',np.stack(natives))
    np.save(dest/'reduced.npy',np.stack(results))
    notices(dest,SRC)
    put(dest/'runs.json',dict(panel=key,source=FONT,candidate=digest(dst/'Latent.ttf'),native=digest(dest/'native.npy'),
        reduced=digest(dest/'reduced.npy'),nativeSeeds=[r['seed']for r in rows],medianShapeMs=float(np.median(trial.font.times)),
        checks=len(natives),nonPet=controls,seconds=time.monotonic()-begin))
    print(key,len(rows),'unscreened native verified',flush=True)


def distances(x,t):
    # Every donor is a TRAIN-only synthetic teacher not a photo test target.
    per=[rms(q[None]-a.reshape(16,H,W,3).astype('f4')) for q,a in zip(x,t)]
    return np.stack(per).reshape(-1,2,8)
def interval(x):
    # Same seed and style indices for both labels. Resample the 32 style blocks.
    v=x.reshape(2,32,-1).mean((0,2))
    draw=np.random.default_rng(618892).integers(32,size=(10000,32))
    return dict(delta=float(v.mean()),bounds=np.percentile(v[draw].mean(1),[2.5,97.5]).tolist())
def evaluate(key):
    dest=D/key
    run=read(dest/'runs.json')
    rows,x,idx,bit,mix=panel(key)
    teach,target,clusters,center,alignment=inputs()
    assert digest(dest/'native.npy')==run['native']and digest(dest/'reduced.npy')==run['reduced']
    test=np.load(dest/'reduced.npy')
    assert np.array_equal(shown(np.load(dest/'native.npy')),test[:,-1])
    gold=target[idx,bit]
    names=['harbor','coherence','projection','both']
    examples=[x,*test.transpose(1,0,2,3,4)]
    measurements={}
    for name,y in zip(names,examples):
        per=distances(y,teach[idx])
        m=losses(y,gold)
        m['meanBranchDraw']=per[np.arange(len(idx)),bit].mean(-1)
        m['nearestOf16']=per.min((1,2))
        m['closestMean']=rms(y[:,None]-target[idx]).min(1)
        m['edgeAmplitude']=rms((np.diff(y@L,axis=1))[...,None])
        m['totalMSE']=m['rgb']**2
        measurements[name]=m
    summaries={}
    for part,sub in [('all',idx>=0),('cat',idx<32),('dog',idx>=32),('coherent',~mix),('mixed',mix)]:
        s={a:report({k:v[sub]for k,v in b.items()})for a,b in measurements.items()}
        summaries[part]=dict(count=int(sub.sum()),metrics=s)
        print(part, int(sub.sum()),'RGB | face | coarse | closest16 | gradient RMSE | gradient cos | energy ratio')
        for a in names:
            print(a,*[round(s[a][k]['mean'],4) for k in ['rgb','faceCrop','coarse','nearestOf16','edge','edgeCos','energy']])
    ci={a:{k:interval(m[k]-measurements['harbor'][k])for k in m}for a,m in measurements.items() if a!='harbor'}
    wins={k:int((measurements['both'][k]<v).sum())for k,v in measurements['harbor'].items()}
    for k in ['rgb','coarse','nearestOf16','edge','edgeCos']:print(k,ci['both'][k],wins[k])
    share=float(measurements['harbor']['totalMSE'][mix].sum()/measurements['harbor']['totalMSE'].sum())
    refs=stats(rms(teach.astype('f4')-target[:,:,None]))
    print('mixed MSE share',share)
    stats_file=dest/'summary.json'
    proof=dict(key=key,source=FONT,candidate=run['candidate'],checks=run['checks'],metrics=summaries,delta=ci,
               lowerCount=wins,mixedMseShare=share,teacherSpread=refs,
               details={a:{k:v.tolist()for k,v in m.items()}for a,m in measurements.items()})
    if stats_file.exists():assert read(stats_file)==proof
    else:put(stats_file,proof)
    return proof


def subfields(teacher,anchors,direction):
    # teacher is [styles,2,8,64,96,3], ordered by the aligned central bit.
    # The three odd vertices now control the within-cluster shape, tone and texture.
    # Each neighboring even vertex carries the same central identity bit.
    assert teacher.dtype==np.uint8 and teacher.shape[1:]==(2,8,H,W,3)
    n=len(teacher)
    assert anchors.shape==(n,2,H,W)
    axis=np.clip((np.arange(W)+.5)/16-.5,0,5-1.e-6)
    assert (direction==np.floor(axis)[None,:]).all()
    prediction=np.full((n,2,2,H,W,3),np.nan,'f4')
    proxy=np.full((n,2,2,H,W),65535,'<u2')
    outcome=[]
    for j in [1,3,5]:
        x=np.clip(1-np.abs(axis-j),0,1)
        amplitude=(.5-.5*np.cos(x*np.pi)).astype('f4')
        cols=np.flatnonzero((direction[0]==j-1)|(direction[0]==j))
        for style in range(n):
            for bit in range(2):
                t=np.take(teacher[style,bit],cols,axis=2).astype('f4')
                mean=t.mean(0)
                e=t-mean
                fine=(e*amplitude[cols][None,None,:,None]).reshape(8,-1).astype('f8')
                cov=fine@fine.T
                vals,vecs=np.linalg.eigh(cov)
                q=vecs[:,-1];q=q-q.mean()
                q=q*(.90/q[np.abs(q).argmax()]) if np.max(np.abs(q))>1.e-8 else np.zeros(8)
                # At peak, max observation weight 1.90/8 and effective support >= 4.42.
                # The shift fades to zero at each neighboring even vertex.
                weights=np.stack([1-q,1+q])*.125
                assert weights.min()>=.01249 and weights.max()<=.23751
                support=1/np.sum(weights*weights,1)
                assert support.min()>4.41
                delta=(q.astype('f4')@fine.astype('f4')).reshape(mean.shape)/8
                outcome.append([style,bit,j,round(float(vals[-1]/max(1.e-8,vals.sum())),6),
                                round(float(support.min()),5),round(float(rms(delta)),5)])
                for sense in [0,1]:
                    goal=mean+delta*(2*sense-1)
                    for left in [True,False]:
                        at=np.flatnonzero(direction[0,cols]==(j-1 if left else j))
                        if not len(at):continue
                        a,b=(bit,sense)if left else(sense,bit)
                        prediction[style,a,b][:,cols[at]]=goal[:,at]
                        proxy[style,a,b][:,cols[at]]=anchors[style,bit][:,cols[at]]
    assert np.isfinite(prediction).all() and prediction.min()>=-.001 and prediction.max()<=255.001
    assert proxy.max()<4096 and np.array_equal(prediction[:,0,0,:,:8],prediction[:,0,1,:,:8])
    assert np.array_equal(prediction[:,1,0,:,:8],prediction[:,1,1,:,:8])
    return prediction.reshape(-1,2,H,W,3),proxy.reshape(-1,2,H,W),outcome

def steer(ring,slot):
    assert ring['V']==2 and ring['S']==6 and 'wings'in ring
    lo=slot*2
    for row in [lo,lo+1]:
        assert len(ring['wings'][row])==2 and len(ring['bridge'][row])==2
        ring['wings'][row]=[[row]*32 for _ in range(2)]
        # With both endpoints equal, the diagonal bridge samples the direction sign.
        # Other entries can remain untouched. They cannot be reached in this mode.
        ring['bridge'][row][row%2]=[lo]*16+[lo+1]*16

def varied_build():
    d=D/'grove'
    assert not d.exists()
    teacher,target,clusters,c,alignment=inputs()
    prior=read(SRC/'prior.json')
    for slot in range(PETS.start,PETS.stop):steer(prior['ring'],slot)
    fields=clusters[PETS]
    old=fields[:,[0,1],[0,1]]
    goals,proxy,stats0=subfields(teacher,old,np.fromfile(SRC/'direction.u16','<u2').reshape(H,W))
    print('regional support and PC variance',np.min(stats0,0),np.median(stats0,0),flush=True)
    ref=calibration(goals,proxy,c).reshape(fields.shape)
    fields[:]=ref
    d.mkdir()
    for file in ['codec.json','transition.u16','sampler.json','decoder.u16','direction.u16','world.u16','independent.u16',*CREDITS]:
        shutil.copyfile(SRC/file,d/file)
    put(d/'prior.json',prior);clusters.tofile(d/'clusters.u16')
    put(d/'fit.json',dict(source=FONT,labels=['cat','dog'],training=digest(BANK/'result.json'),projection=digest(d/'clusters.u16'),
        noise=.35,contrast=.30,nearest=12,amplitude=.90,assignment=alignment,pca=stats0))
    compile_font(d)


def test_regional():
    trial=Iris(D/'grove',False)
    ref=Iris(SRC,False)
    assert np.array_equal(trial.draw,ref.draw)
    common=[i for i in range(19*32)if not 192<=i<256]
    assert np.array_equal(ref.r.reshape(-1,4,H,W)[common],trial.r.reshape(-1,4,H,W)[common])
    for key in ['wings','bridge','even']:
        for j in common:
            slots=[2*j,2*j+1]if key!='even'else[j]
            assert all(ref.b[key][u]==trial.b[key][u]for u in slots)
    for k,v in ref.b.items():
        if k not in ['wings','bridge']:assert v==trial.b[k]
    external=[]
    for phrase in ref.prior['prompts']:
        if phrase in ['a cat','a dog']:continue
        line=trial.text(phrase,53)
        a=ref.font.shape(line,16);b=trial.font.shape(line,16)
        assert np.array_equal(a,b)
        external.append(dict(phrase=phrase,indices=sha(a)))
    print('Non-pet single seed native checks',len(external),flush=True)
    for key in ['random','ordinary']:
        path=D/key
        assert not (path/'grove-native.json').exists()
        rows,x,idx,bit,mix=panel(key)
        natives=[];details=[]
        for i,r in enumerate(rows):
            line=trial.text(r['prompt'],r['seed'])
            assert sha(line.encode())==r['text']
            seq=list(trial.sample(line))
            states=trial.choices['states']
            assert all(states[j]==r['choices']['states'][2] for j in [0,2,4])
            for step in (range(17)if i in [0,len(rows)//2]and key=='random'else[16]):
                actual=trial.font.shape(line,step)
                assert np.array_equal(actual,seq[step][1])
            arr=trial.palette[actual];natives.append(arr)
            details.append(dict(prompt=r['prompt'],seed=r['seed'],text=r['text'],rgb=sha(arr),states=states))
            if i%64==63:print(key,'native',i+1,flush=True)
        if (path/'grove.npy').exists():assert np.array_equal(np.load(path/'grove.npy'),np.stack(natives))
        else:np.save(path/'grove.npy',np.stack(natives))
        put(path/'grove-native.json',dict(source=FONT,seeded=len(rows),model=digest(D/'grove/Latent.ttf'),
            actual=digest(path/'grove.npy'),otherSubjects=external,cases=details))
    print('native validation complete',len(trial.font.times),'shapes',flush=True)


def variation(key):
    rows,x,idx,bit,mix=panel(key)
    path=D/key
    teach,target,clusters,c,alignment=inputs()
    source=np.load(GRID/('harbor-random.npy'if key=='random'else'harbor.npy')).reshape(-1,128,192,3)
    first=np.load(path/'native.npy')
    second=np.load(path/'grove.npy')
    native=read(path/'grove-native.json')
    assert digest(path/'grove.npy')==native['actual']and digest(D/'grove/Latent.ttf')==native['model']
    gold=target[idx,bit]
    out={}
    for name,arr in [('harbor',source),('projection',first),('grove',second)]:
        y=shown(arr)
        err=losses(y,gold)
        err['nearestOf16']=distances(y,teach[idx]).min((1,2))
        err['hfPixels']=rms(arr.astype('f4')-y.repeat(2,1).repeat(2,2))
        err['teacherClosestMean']=rms(y[:,None]-target[idx]).min(1)
        pm=np.arange(len(arr)).reshape(64,-1)
        x1,x2=np.triu_indices(pm.shape[1],k=1)
        a=pm[:,x1].ravel();b=pm[:,x2].ravel()
        groups={}
        for lab,sel in [('all',np.ones(len(a),bool)),('fixedCenter',bit[a]==bit[b]),('switchCenter',bit[a]!=bit[b])]:
            delta=y[a[sel]]-y[b[sel]]
            u=coarse(y[a[sel]],8);v=coarse(y[b[sel]],8)
            large=(rms(u-v)>12)&(1.-corr(u@L,v@L)>.05)
            groups[lab]=dict(count=int(sel.sum()),rmse=stats(rms(delta)),coarse=stats(rms(u-v)),large=int(large.sum()))
        out[name]=dict(metrics=report(err),groups=groups)
        if name=='harbor':base=err
        else:
            out[name]['delta']={k:interval(err[k]-base[k])for k in err}
            out[name]['lower']={k:int(np.sum(err[k]<base[k]))for k in err}
        print(name,{k:round(float(v.mean()),4)for k,v in err.items()})
        print('variation',[(k,v['count'],v['large'],round(v['coarse']['mean'],3),round(v['rmse']['mean'],3))for k,v in groups.items()])
    print('regional lower',out['grove']['lower'])
    loc=path/'variation-grove.json'
    if loc.exists():assert read(loc)==out
    else:put(loc,out)

def odd_test():
    # Change only the sign of each odd quantile, preserving all 12,288 local digits.
    model=Iris(D/'grove',False)
    rows,old,idx,bit,mix=panel('random')
    actual=np.load(D/'random/grove.npy')
    details=read(D/'random/grove-native.json')['cases']
    groups={}
    for digit in [2,4,6]:
        scores=[];sample=[]
        for i,r in enumerate(rows):
            line=model.text(r['prompt'],r['seed'])
            k=line.index('|')+1+digit
            edit=line[:k]+model.alphabet[model.alphabet.index(line[k])^16]+line[k+1:]
            z=list(model.sample(edit))[-1][1]
            before=details[i]['states']
            assert [q for q in range(6)if before[q]!=model.choices['states'][q]]==[digit-1]
            if i%16==0:
                assert np.array_equal(model.font.shape(edit,16),z)
                sample.append(dict(index=i,sha=sha(edit.encode()),pixels=sha(z)))
            x,y=shown(np.stack([actual[i],model.palette[z]]))
            d=x-y
            scores.append([float(rms(d)),float(rms(coarse(d)[0])),float(np.mean(np.any(d!=0,axis=2)))])
        groups[str(digit+1)]=dict(metrics={t:stats(v)for t,v in zip(['rmse','coarse','fractionChanged'],np.asarray(scores).T)},native=sample)
        print('digit',digit+1,groups[str(digit+1)]['metrics'],flush=True)
    loc=D/'odd-grove.json'
    if loc.exists():assert read(loc)==groups
    else:put(loc,groups)

def project_training(prior,grid,teacher,style_ids,direction,centers,kind='grove',moments=None):
    """Return a new prior and a uint16 cluster stack. No writes to caller-owned arrays or disk.
    teacher[N,2,8,64,96,3] RGB uint8 contains TRAIN responses in central-bit order.
    style_ids[N] maps the rows to the existing shared global style slots.
    grid[styles,2,2,64,96] is the baseline native field.
    direction[64,96] is the horizontal six-node ring assignment.
    centers[4096,4,3] contains the original condition vectors, in 0..255 units.
    moments=(mean[4096,4,3],variance[4096]) refers to the actual exported sampler.
    """
    import copy
    p=copy.deepcopy(prior);out=grid.copy()
    slots=np.asarray(style_ids)
    assert grid.dtype==np.uint16 and grid.shape[1:]==(2,2,H,W)
    assert slots.ndim==1 and slots.dtype.kind in 'iu'and len(set(slots))==len(slots)
    assert 0<=slots.min() and slots.max()<len(grid)
    assert teacher.shape==(len(slots),2,8,H,W,3) and teacher.dtype==np.uint8
    assert len(p['ring']['even'])==len(grid) and p['R']==4096 and p['K']==12288
    assert centers.shape==(4096,4,3)and direction.shape==(H,W)
    assert kind in ('grove','projection')
    selected=out[slots]
    anchor=selected[:,[0,1],[0,1]]
    assert anchor.max()<4096
    if kind=='grove':
        for sid in slots:steer(p['ring'],int(sid))
        pred,proxy,info=subfields(teacher,anchor,direction)
        out[slots]=calibration(pred,proxy,centers,moments).reshape(selected.shape)
    else:
        for sid in slots:
            for node in [2*int(sid),2*int(sid)+1]:
                p['ring']['wings'][node]=[[node]*32 for _ in range(2)]
                p['ring']['bridge'][node][node%2]=[node]*32
        labels=calibration(teacher.mean(2,dtype='f4'),anchor,centers,moments)
        for bit in [0,1]:out[slots,bit,bit]=labels[:,bit]
        info=[]
    return p,out,info

def verify_replay(command):
    teacher,means,grid,c,assignment=inputs()
    prior=read(SRC/'prior.json');direction=np.fromfile(SRC/'direction.u16','<u2').reshape(H,W)
    new,r,info=project_training(prior,grid,teacher,np.arange(192,256),direction,c,command)
    assert new==read(D/command/'prior.json')
    assert sha(r)==digest(D/command/'clusters.u16')
    print('Reusable projection matches',command,sha(r),flush=True)

def board():
    # Plot native outcomes unchanged, beside their eight-response mean.
    rows,x,idx,bit,mix=panel('random')
    path=D/'random';goal=inputs()[1][idx,bit]
    evidence=np.load(GRID/'harbor-random.npy').reshape(-1,128,192,3)
    initial=np.load(path/'native.npy');second=np.load(path/'grove.npy')
    errors=np.stack([rms(shown(img)-goal) for img in [evidence,initial,second]],1)
    delta=errors[:,2]-errors[:,0]
    cases=[];payload=[]
    for sub in [idx<32,idx>=32]:
        regular=np.flatnonzero(sub&~mix)
        regular=regular[np.argsort(delta[regular])]
        for i,label in [(np.flatnonzero(sub&mix)[0],'First mixed'),(regular[len(regular)//2],'Typical'),(regular[-1],'Weakest change')]:
            data=np.stack([np.rint(goal[i]).astype('u1').repeat(2,0).repeat(2,1),evidence[i],initial[i],second[i]])
            payload.append(data.tobytes())
            cases.append(dict(row=int(i),seed=rows[i]['seed'],label=label,subject=rows[i]['prompt'][2:],errors=errors[i].tolist()))
    dest=D/'comparison.png'
    assert not dest.exists()
    js=r"""
    const sharp=require('sharp'),fs=require('fs'),{Resvg}=require('@resvg/resvg-js')
    sharp.concurrency(1)
    ;(async()=>{
      const rows=JSON.parse(process.argv[1]), bytes=fs.readFileSync(0)
      const svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1596" height="1884"><rect width="100%" height="100%" fill="#0c181d"/>']
      const txt=(x,y,m,s,c='#f4f5eb')=>svg.push('<text x="'+x+'" y="'+y+'" font-family="Arial" font-size="'+s+'" fill="'+c+'">'+m+'</text>')
      txt(18,33,'Harbor     /     A fixed teacher and three native font samplers',25)
      txt(18,61,'Each row uses one prompt and noise tape. Scores are RGB RMSE to the mean of eight training responses, after 2 × 2 pooling.',17,'#86e6cd')
      ;['Teacher mean (96 × 64)','Original Harbor','Projection with center fixed','Grove with regional variation'].forEach((s,j)=>txt(18+393*j,96,s,19))
      const panels=[]
      for(const [i,row] of rows.entries()){
        const y=110+i*286
        txt(18,y+276,row.subject+' '+row.seed+'    /    '+row.label,16,'#86e6cd')
        for(let j=0;j<4;j++){
          const x=18+393*j,b=192*128*3*(i*4+j)
          const input=await sharp(bytes.subarray(b,b+192*128*3),{raw:{width:192,height:128,channels:3}}).resize(384,256,{kernel:'nearest'}).png().toBuffer()
          panels.push({input,left:x,top:y})
          if(j)txt(x,y+276,row.errors[j-1].toFixed(2)+' RMSE',16)
        }
      }
      txt(18,1860,'Private CPU experiment    /    TF Flowers CC BY 2.0    ·    PD12M Commons CC0    ·    Source notices adjacent. These cases are illustrative.',16,'#bed0d1')
      svg.push('</svg>')
      const img=new Resvg(svg.join(''),{font:{loadSystemFonts:false,fontFiles:['C:/Windows/Fonts/arial.ttf'],defaultFontFamily:'Arial'}}).render().asPng()
      await sharp(img).composite(panels).removeAlpha().png().toFile(process.argv[2])
    })().catch(e=>{console.error(e);process.exit(1)})
    """
    subprocess.run(['node','-e',js,json.dumps(cases),str(dest)],input=b''.join(payload),cwd=HERE,check=True)
    put(D/'comparison.json',dict(cases=cases,sha256=digest(dest)))


def seal():
    assert digest(SRC/'Latent.ttf')==FONT
    assert digest(GRID/'harbor.json')=='5cb1f1b17d5e38332f0202d7c1f4a6316f15d6f31f2888d50c96dd88e6f7441a'
    hashes={}
    def take(path):
        h=digest(path);hashes[path.relative_to(D).as_posix()]=h;return h
    for name in ['comparison.png','comparison.json','odd-grove.json',*CREDITS]:take(D/name)
    assert digest(D/'comparison.png')==read(D/'comparison.json')['sha256']
    for variant,expected in [('projection','7d42091d5dfa05020219a28d3d087389fdd66a109bc1f7c7914d868d5f5662b5'),
                             ('grove','dbc5445cc640e616354945c78e84d7cce5f47c02901abeffd78dd4cce67903f3')]:
        q=D/variant
        assert digest(q/'Latent.ttf')==expected
        assert (q/'Latent.ttf').stat().st_size==(SRC/'Latent.ttf').stat().st_size
        assert read(q/'fit.json')['projection']==digest(q/'clusters.u16')
        for name in [*CREDITS,'decoder.u16','transition.u16','direction.u16','world.u16','sampler.json','codec.json']:
            assert digest(q/name)==digest(SRC/name)
        for item in q.iterdir():
            if item.is_file():take(item)
    for key in ['random','ordinary']:
        where=D/key
        meta=read(where/'grove-native.json')
        assert meta['model']==digest(D/'grove/Latent.ttf')
        assert len(meta['otherSubjects'])==17 and meta['seeded']==len(panel(key)[0])
        assert read(where/'runs.json')['candidate']==digest(D/'projection/Latent.ttf')
        for name in ['grove-native.json','grove.npy','native.npy','reduced.npy','runs.json','summary.json','variation-grove.json',*CREDITS]:take(where/name)
    for member in read(D/'odd-grove.json').values():assert len(member['native'])==8
    manifest=dict(archive=hashes,source={name:digest(HERE/name)for name in ['HARBOR-TRANSFER.md','harbor_transfer.py']},
        compiler=digest(COMPILER),baseline=FONT,active=['projection','grove'],gridRandom=digest(GRID/'random.json'),
        gridOrdinary=digest(GRID/'harbor.json'),teacher=digest(BANK/'result.json'))
    path=D/'receipt.json'
    if path.exists():assert read(path)==manifest
    else:put(path,manifest)
    print('Verified',len(hashes),'private artifacts, seal',digest(path))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('task',choices=['rebuild','measure','check','replay','diagnose'])
    command=p.parse_args().task
    if command=='diagnose':summarize()
    if command=='rebuild':
        build()
        for key in ['random','ordinary']:compare(key);evaluate(key)
        varied_build();test_regional()
        for key in ['random','ordinary']:variation(key)
        odd_test();board();seal()
    if command in ['measure','replay']:
        for key in ['random','ordinary']:evaluate(key);variation(key)
        if command=='replay':
            for variant in ['projection','grove']:verify_replay(variant)
            odd_test()
    if command in ['measure','replay','check']:seal()

