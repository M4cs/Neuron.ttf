"""Evaluate two native fonts and save crossed trials only for Varpantry."""
from common import *
def factorial(m,p,r,t,roll):
    big=np.broadcast_to(t,(N,*t.shape));u=np.broadcast_to(roll,big.shape)
    start=time.perf_counter()
    full=list(replay(m,r[:,None],big,u))[-1]
    elapsed=(time.perf_counter()-start)*1e3/(N*N)
    q=dict(timing=t,roll=roll,full=full,r=r)
    return q,elapsed
def panel(m,k,runAll):
    p=ALL[k]
    r,actor,world,cover,info=layout(m,p)
    raw,t,roll=tapes(m,p)
    chains={label:list(replay(m,c,t,roll,keep_steps=True)) for label,c in [('normal',r),('fixed',r[0])]}
    if runAll:
        q,elapsed=factorial(m,p,r,t,roll)
        assert np.array_equal(q['full'][D,D],chains['normal'][-1]) and np.array_equal(q['full'][0],chains['fixed'][-1])
        np.savez_compressed(CACHE/('panel-'+str(k)+'.npz'),actor=actor,world=world,objectMask=cover,**q)
    else:elapsed=None
    times=[];record=[];checked=set();cost=[]
    for label,lines in [('normal',raw),('fixed',[held(s) for s in raw])]:
        for j,s in enumerate(lines):
            if j==0 and label=='fixed':continue
            stages=[m.steps] if runAll else []
            if j==0:stages=list(range(9)) if runAll else CONFIG['nativeCheckpoints']
            if j==5:stages=CONFIG['nativeCheckpoints']
            if not stages:continue
            a=time.perf_counter();tokens=list(m.sample(s));cost.append((time.perf_counter()-a)*1e3)
            for phase,(z,frame) in enumerate(tokens):
                assert np.array_equal(z,chains[label][phase][j])
                assert np.array_equal(decode(z,m.decoder),frame)
            for phase in stages:
                z=chains[label][phase][j]
                result,hbMs,ms=native_record(m,s,phase,z)
                record.append(dict(kind=label,tape=j,selector=0 if label=='fixed' else j,**result))
                if phase==8:times.append([hbMs,ms])
    # A selector-only probe changes one character of the literal input.
    if runAll:
        s=mixed(raw[0],5,m.alphabet)
        assert sum(i!=j for i,j in zip(raw[0],s))==1
        result,hbMs,ms=native_record(m,s,m.steps,q['full'][5,0])
        record.append(dict(kind='selectorOnly',tape=0,selector=5,**result))
        times.append([hbMs,ms])
    return dict(prompt=p,details=info,records=record),times,cost,elapsed
def collect(name):
    path=OUT/name
    checks=inputs(path)
    m=Sampler(path,path,trace=False)
    assert (m.n,m.w,m.h,m.steps,m.mask,m.alphabet)==(6144,96,64,8,4096,'ABCDEFGHIJKLMNOPQRSTUVWXYZ234567')
    assert np.array_equal(m.draw,m.draw[:,:,::4].repeat(4,2))
    tests=[];times=[];numeric=[];batched=[]
    for k in range(0 if name=='varpantry' else 3,len(ALL)):
        row,cost,numpyMs,batchMs=panel(m,k,name=='varpantry')
        tests.append(row);times.extend(cost);numeric.extend(numpyMs)
        if batchMs is not None:batched.append(batchMs)
        print(name,k,row['prompt'],row['details']['attachment'],len(row['records']),'native matches',flush=True)
    timing=dict(medianHB=float(np.median(np.array(times)[:,0])),medianShapeAndCheck=float(np.median(np.array(times)[:,1])),
                medianReference=float(np.median(numeric)),medianBatched=float(np.median(batched)) if batched else None)
    print(timing,flush=True)
    return dict(inputs=checks,cases=tests,timingMilliseconds=timing,frames=sum(len(rec['records']) for rec in tests),harfbuzz=hb.version_string())
def main():
    CACHE.mkdir(exist_ok=True)
    q={}
    for name in CONFIG['denseComparison']:
        q[name]=collect(name);gc.collect()
        publish('native-'+name+'.json',q[name])
    a,b=q['varfine'],q['varpantry']
    for key in 'training.npz sampler.json weights.npz decoder.u8 transition.u16 independent.u16 fusion.u16 worlds.u16 route.u16'.split():
        assert a['inputs'][key]==b['inputs'][key],key
    for before,after in zip(a['cases'],b['cases'][3:]):
        assert before['prompt']==after['prompt']
        hit={r['inputHash']+str(r['stage']):r for r in after['records']}
        print('Cross-model',before['prompt'],before['details']['fusedSHA']==after['details']['fusedSHA'],sum(hit[r['inputHash']+str(r['stage'])]==r for r in before['records']),flush=True)
if __name__=='__main__':main()
