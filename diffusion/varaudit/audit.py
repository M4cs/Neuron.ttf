"""Exhaustive <1% palette-label screen for the 192px Unified student. NumPy only."""
from pathlib import Path
from collections import Counter, defaultdict
from hashlib import sha256
import json, os, re, sys, time, itertools
for lib in ('OMP','OPENBLAS','MKL','NUMEXPR'):
    os.environ[lib+'_NUM_THREADS']='1'
import numpy as np

HERE=Path(__file__).resolve().parent
D=HERE.parent
DETAIL=D/'latent/detail'
P=128*192
LIMIT=(P-1)//100
GROUPS=256
SEED=250309
rng=np.random.default_rng(SEED)
ORDER=rng.permutation(P)
# Frozen Varcast / Varhare pose coding, decoded independently from subject fields.
POSE_KEYS=('lean','bend','reach','pitch','gesture')
POSES={t[::-1]:(pow(137,-1,216)*(i-162))%216 for i,t in enumerate(itertools.product(
    ('tucked','upright'),(-2,0,2),(-2,0,2),(-2,0,2),(-10,-8,-6,-4)))}
WEIGHT=rng.bit_generator.random_raw(P//GROUPS//8)|np.uint64(1)

def signature(x):
    # Equal groups always have equal fingerprints. Collisions only add verification.
    y=np.take(x.reshape(-1,P),ORDER,axis=1).view('<u8').reshape(-1,GROUPS,len(WEIGHT))
    return y@WEIGHT

def candidates(sig,ntrain):
    # <=245 changed pixels leaves at least 11 out of 256 disjoint groups equal.
    n=len(sig[0])
    hits=[]
    for s in sig:
        order=s.argsort().astype('i8')
        v=s[order]
        for d in range(1,n):
            i=np.flatnonzero(v[d:]==v[:-d])
            if not len(i): break
            a,b=order[i],order[i+d]
            lo,hi=np.minimum(a,b),np.maximum(a,b)
            hits.append((lo*n+hi)[lo<ntrain])
    if not hits: return []
    keys,counts=np.unique(np.concatenate(hits),return_counts=True)
    return [divmod(int(k),n) for k in keys[counts>=GROUPS-LIMIT]]

def nearest_mask(pool,frame,refs):
    # Exact among unique masks. Area difference and 8x8 tile count L1 lower-bound Hamming.
    idx=list(pool.values())
    tile=np.empty((len(idx),16*24),'i1')
    bits=np.empty((len(idx),P//8),'u1')
    for i,j in enumerate(idx):
        mask=frame(j)[1]
        tile[i]=mask.reshape(16,8,24,8).sum((1,3)).ravel()
        bits[i]=np.packbits(mask)
    pop=np.unpackbits(np.arange(256,dtype='u1')[:,None],axis=1).sum(1).astype('u1')
    counts=tile.sum(axis=1)
    order=np.argsort(counts,kind='stable')
    area=counts[order]
    best=(P+1,None,None)
    for offset in range(1,len(order)):
        ii=np.flatnonzero(area[offset:]-area[:-offset]<best[0])
        if not len(ii):break  # Sorted areas can only diverge further as offset grows.
        a,b=order[ii],order[ii+offset]
        keep=np.flatnonzero(np.abs(tile[a]-tile[b]).sum(axis=1)<best[0])
        if not len(keep):continue
        a,b=a[keep],b[keep]
        dist=pop[bits[a]^bits[b]].sum(axis=1)
        k=int(dist.argmin())
        best=(int(dist[k]),refs[idx[a[k]]],refs[idx[b[k]]]) if dist[k]<best[0] else best
        if best[0]==1:break
    return best

def selftest():
    x=np.zeros((7,P),'u1')
    for i,k in enumerate([0,0,1,245,246,256,P]):
        x[i,ORDER.reshape(GROUPS,-1).T.flatten()[:k]]=1
    expected=[(i,j) for i in range(5) for j in range(i+1,7) if np.count_nonzero(x[i]!=x[j])<=LIMIT]
    mask=x[1:].astype(bool)
    assert nearest_mask(dict(enumerate(range(len(mask)))),lambda i:(None,mask[i]),list(range(len(mask))))[0]==1
    for sig in (signature(x).T,np.zeros((GROUPS,len(x)),'u8')):
        assert [(i,j) for i,j in candidates(sig,5) if np.count_nonzero(x[i]!=x[j])<=LIMIT]==expected

def load(p): return json.loads(p.read_bytes())
def digest(p):
    h=sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()
def mmap(p):return np.memmap(p,mode='r',dtype='u1').reshape(-1,P)
def readrows(p):
    with p.open('rb') as lines:
        for line in lines: yield json.loads(line)

def audit(key):
    t=time.monotonic()
    if not re.fullmatch('[a-zA-Z0-9_-]+',key):raise ValueError(key)
    root=DETAIL/'vardata'/key
    if not (root/'record.json').is_file():sys.exit(f'{key} not sealed. Wait until record.json is present.')
    record=load(root/'record.json')
    plan=load(root/'plan.json')
    assert digest(DETAIL/'unibank/split.json')==plan['source']['base']
    assert digest(root/'plan.json')==record['plan']
    for f in ('rows.jsonl','ids.txt','actor.u8','world.u8'):
        assert digest(root/f)==record['hashes'][f],f
    split=load(DETAIL/'unibank/split.json')
    meta=split['index']
    reserved={tuple(x) for x in split['excluded']}
    worlds=load(D/'varworld/split.json')['designs']
    plans={};legacy={};raw={};heldids={};base=[];held=[]
    for s,d in [('cast','caststudy'),('overland','scenestudy')]:
        p=D/d/'out2x'
        plans[s]=load(p.parent/'plan.json')
        hashes=load(p/'manifest.json')['hashes']
        assert hashes['scenes.u8']==meta[s]['high']
        for f in ('rows.jsonl','scenes.u8','masks.u8'):
            assert digest(p/f)==hashes[f],f
        raw[s]=mmap(p/'scenes.u8'),mmap(p/'masks.u8')
        legacy[s]=[(r['id'],r['split'],r['actor'],r['action'],r['setting'],r['design']) for r in readrows(p/'rows.jsonl')]
        heldids[s]=set(meta[s]['test'])
        assert len(legacy[s])==len(raw[s][0])==len(raw[s][1])
        assert all(legacy[s][i][1].startswith('test_') for i in heldids[s])
        base.extend(('base/'+s,i) for i in meta[s]['train'])
        held.extend(('test/'+s,i) for i in meta[s]['test'])
    assert len(base)==3456 and len(held)==3888
    actor,world=mmap(root/'actor.u8'),mmap(root/'world.u8')
    ids=(root/'ids.txt').read_text().splitlines()
    assert len(actor)==len(world)==len(ids)==record['size']
    refs=base.copy()
    poses=defaultdict(set);layouts=defaultdict(set)
    tests=Counter();examples={};exposure=Counter();reuse=Counter()
    def check(name,cond):
        if not cond:
            tests[name]+=1
            examples.setdefault(name,[label,i])
    def validate(s,j,triple,design):
        name,action,setting=triple
        check('reserved_triples',triple not in reserved)
        if s in legacy:
            m=plans[s]
            check('legacy_id',j not in heldids[s] and legacy[s][j]==(j,'train',*triple,design))
            check('legacy_design',design in m['actors'][name]['train'])
            check('legacy_action',action!=m['held'][name])
            reuse[s,j]+=1
        for branch in legacy:
            if branch!=s and plans[branch]['held'].get(name)==action:
                exposure[branch+'/'+name+'/'+action+' via '+label]+=1
    for label,i in base:
        src=label.split('/')[1]
        r=legacy[src][i]
        validate(src,i,r[2:5],r[5])
    for i,row in enumerate(readrows(root/'rows.jsonl')):
        a,w=row['subject'],row['world']
        s=a['source'] if a['source']!='over' else 'overland'
        label='extra/'+s
        triple=a['actor'],a['action'],a['setting']
        validate(s,a.get('row'),triple,a['design'])
        check('world_alignment',(a['action'],a['setting'],a['light'])==(w['action'],w['setting'],w['light']))
        check('world_design',w['design'] in worlds[w['setting']]['train'])
        layouts[label].add((w['setting'],w['design']))
        if s not in legacy:
            species={'varcast':'robot','varhare':'rabbit'}[s]
            if s not in plans: plans[s]=load(D/s/'plan.json')
            m=plans[s]
            check('rider_design',a['actor']==species and a['design']==a[species] in m[species+'s']['train'])
            check('bike_design',a['bike'] in m['bikes']['train'])
            check('rider_bike_pair',[a[species],a['bike']] not in m['heldPairs'])
            pose=POSES[tuple(a[k] for k in POSE_KEYS)]
            check('rider_pose',pose<200)
            poses[label].add((a[species],a['bike'],pose))
            if s=='varhare': check('hare_world',w['setting'] in m['trainingWorlds'] and w['setting'] not in m['reservedWorlds'])
        refs.append((label,i))
    n=len(refs)
    assert n==len(base)+len(actor)
    refs.extend(held)
    print(key,n,'training,',len(held),'reference. Input integrity checked.',flush=True)
    def frame(j):
        label,i=refs[j]
        stage,s=label.split('/')
        if stage=='extra':return np.where(actor[i]<16,actor[i],world[i]),actor[i]<16
        x,y=raw[s]
        return x[i],(y[i]==1)|(y[i]==2)
    sig=np.empty((GROUPS,len(refs)),'u8')
    samples=defaultdict(dict)
    counts=defaultdict(Counter)
    shared=Counter(foregrounds=0,silhouettes=0);matches=[]
    for k in range(0,len(refs),128):
        sub=range(k,min(k+128,len(refs)))
        x=np.empty((len(sub),P),'u1')
        for j in sub:
            img,mask=frame(j)
            x[j-k]=img
            silhouette=sha256(np.packbits(mask)).digest()
            fore=sha256(np.where(mask,img,np.uint8(16))).digest()
            if j>=n:
                shared['silhouettes']+=int(silhouette in counts['total','silhouettes'])
                shared['foregrounds']+=int(fore in counts['total','foregrounds'])
                if len(matches)<12 and silhouette in counts['total','silhouettes']:
                    first=next(v[silhouette] for v in samples.values() if silhouette in v)
                    matches.append([refs[first],refs[j],int(np.count_nonzero(frame(first)[0]!=img))])
                continue
            label,i=refs[j]
            sha=sha256(img).digest()
            if label.startswith('extra/'): assert sha.hex()==ids[i]
            samples[label].setdefault(silhouette,j)
            for keyname in ('total',label):
                for field,h in zip(('frames','foregrounds','silhouettes'),(sha,fore,silhouette)):
                    counts[keyname,field][h]+=1
        assert x.max()<16
        sig[:,k:k+len(sub)]=signature(x).T
    print(key,'indexed',len(refs),'in',round(time.monotonic()-t,1),'s',flush=True)
    trainPairs=n*(n-1)//2
    reports={a:dict(pairs=b,candidates=0,exact=0,nonExactUnder1pct=0,bySource=Counter(),examples=[])
             for a,b in [('train',trainPairs),('versusUnibankTest',n*len(held))]}
    for j,k in candidates(sig,n):
        r=reports['train' if k<n else 'versusUnibankTest']
        r['candidates']+=1
        d=int(np.count_nonzero(frame(j)[0]!=frame(k)[0]))
        if d<=LIMIT:
            r['exact' if d==0 else 'nonExactUnder1pct']+=1
            r['bySource'][' | '.join(sorted((refs[j][0],refs[k][0])))]+=1
            if len(r['examples'])<12:r['examples'].append([d,refs[j],refs[k]])
    del sig
    summary={}
    for label in ['total',*sorted(samples)]:
        result=summary[label]={'rows':sum(counts[label,'frames'].values())}
        for field in ('frames','foregrounds','silhouettes'):
            c=counts[label,field]
            result[field]={'unique':len(c),'equalPairs':sum(k*(k-1)//2 for k in c.values())}
        if label=='total':continue
        if label in poses: result['riderBikePoseTuples']=len(poses[label])
        if label in layouts: result['layoutFamilies']=len(layouts[label])
        pool=samples[label]
        picks=[pool[h] for h in sorted(pool)[:128]]
        if len(picks)<2:continue
        result['exactNearestDistinctMask']=nearest_mask(pool,frame,refs)
        arr=np.stack([frame(j)[0] for j in picks])
        result['sampledDistinctSilhouettes']=len(picks)
        best=(P+1,None,None)
        for j in range(1,len(arr)):
            diff=np.count_nonzero(arr[:j]!=arr[j],axis=1)
            i=int(diff.argmin())
            best=min(best,(int(diff[i]),refs[picks[i]],refs[picks[j]]))
        result['sampledNearestFrame']=best
    obj=dict(corpus=key,recordSHA256=digest(root/'record.json'),splitSHA256=digest(DETAIL/'unibank/split.json'),
        pixels=P,maxChanges=LIMIT,groups=GROUPS,permutationSeed=SEED,requiredMatches=GROUPS-LIMIT,
        trainingRows=n,originalTrainingRows=len(base),extraRows=len(actor),historicalTestRows=len(held),screen=reports,
        historicalTestRowsSharingTrainMasksOrActors=shared,matchingMaskExamples=matches,
        holdoutViolations=tests,exampleViolation=examples,crossSourceSemanticExposure=exposure,
        distinctLegacyActorRows=len(reuse),legacyActorRowUses=sum(reuse.values()),sourceSummary=summary,
        sampling='Only sampledNearestFrame uses the lowest 128 silhouette SHA256s within source. Exact mask minima use every unique silhouette. [changed pixels, [source,row], [source,row]].')
    if key=='joint50':
        small=DETAIL/'vardata/joint10'
        assert digest(small/'ids.txt')==load(small/'record.json')['hashes']['ids.txt']
        prefix=set((small/'ids.txt').read_text().splitlines())
        assert len(prefix)==6544 and prefix<=set(ids)
        obj['joint10RowsRetained']=len(prefix)+len(base)
    (HERE/(key+'.json')).write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n',encoding='utf8')
    print(key,round(time.monotonic()-t,2),'s',summary['total'],dict(tests),flush=True)
    for scope,r in reports.items():print(scope,{k:v for k,v in r.items() if k!='examples'})
    return any(tests.values()) or sum(reports['versusUnibankTest'][k] for k in ('exact','nonExactUnder1pct'))>0

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Verification requires assertions. Omit -O.')
    selftest()
    if len(sys.argv)<2:sys.exit('usage: python -B audit.py strong10 [joint10 joint50]')
    sys.exit(int(any([audit(k) for k in sys.argv[1:]])))

