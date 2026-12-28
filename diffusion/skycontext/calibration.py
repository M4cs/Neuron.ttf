"""Diagnostic likelihoods on held targets. Hidden sites see only earlier true neighbors. Never used by panels."""
from tables import *
PINS_HELD={
 'calibration-fine.u16':'279f24f2d35b693bef773e0118e380f9ec170e20f48ab19ff754ed01b8edc752',
 'calibration-coarse.u16':'4e44cd47071aa8a9bce1fce7c82c3cca74c58b6b3506ecd5e631b3393ae194cd',
 'calibration.jsonl':'0de08ba6a1269f2f1533ced089adde6d1e5f2713817f52fbc9213aa4a0e3fb72'}
def nearest(labels):
    a,b=[read(folder(j)/'layout.json') for j in [0,2]]
    assert a['names']==b['names']
    assert all(r[k]==s[k] for r,s in zip(a['poses'],b['poses']) for k in r)
    keys=['sunX','sunY','horizon','floor','cx']
    def matrix(table):return np.array([[r[k] for k in keys] for r in table],dtype='float64')
    slots=matrix(a['poses']).reshape(96,8,len(keys))
    ids=np.array([a['names'].index([r[k] for k in ['action','setting','light']]) for r in labels])
    diff=slots[ids]-matrix(labels)[:,None]
    scale=np.maximum(1.,slots[ids].std(axis=1,keepdims=True))
    losses=((diff/scale)**2*[2.8,1.2,2.2,1.,.7]).sum(2)
    return ids*8+np.argmin(losses,1)
def exposure(i,role,z,step):
    tags,groups,radix=codes(i,role)
    ops=zip(neighborhood(z,tags.shape[1]-1),neighborhood(step,8))
    return pair(groups,radix,[tags[k,neigh]*(nstep<step) for k,(neigh,nstep) in enumerate(ops)])
def score(i,key,r,z):
    d=head(i)
    y=ranks(r,z,d['support'],d['counts'],len(book(i)))
    fields=r.ravel()
    labels=z.ravel()
    good=np.flatnonzero(y>=0)
    step=np.random.default_rng(8126 if i!=1 else 8127).integers(0,8,z.shape,dtype='uint8')
    context={k:exposure(i,k,z,step).ravel() for k in ('binary','edge')}
    result={'stage':LEVELS[i],'retained':float(len(good)/r.size),'valid':len(good),'sites':r.size,'models':{}}
    for kind,roles in [('marginal',['mode','independent']),('net',['net','netMode','blank','netCold','netWarm']),('binary',['binary']),('edge',['edge','edgeMode','edgeCold','edgeWarm'])]:
        a=logits(i,kind,d)
        for empty in ([False,True] if kind=='net' else [False]):
            role='blank' if empty else kind
            b=context[edge_role(role)]
            if empty or kind=='marginal':b=np.zeros_like(b)
            counts={}
            sums=np.zeros(4,dtype='float64')
            for lo in range(0,len(good),32768):
                v=good[lo:lo+32768]
                raw=a[fields[v],b[v]]
                s=raw-raw.max(1,keepdims=True)
                target=y.ravel()[v]
                norm=np.exp(s).sum(1)
                ce=np.log(norm)-s[np.arange(len(s)),target]
                right=raw.argmax(1)==target
                sums+=[ce.sum(),right.sum(),np.sum(1/norm),np.sum(ce**2)]
            for name in roles:
                if (name=='blank')!=empty:continue
                tab=readtable(i,name)
                prob=(tab[fields,b]==labels[:,None]).mean(1)
                assert np.all(y.ravel()[prob>0]>=0)
                counts[name]={'nonzero':float((prob>0).mean()),'drawAccuracy':float(prob.mean())}
            result['models'][role]=dict(ce=float(sums[0]/len(good)),modeAccuracy=float(sums[1]/r.size),
                     meanConfidenceOnSupport=float(sums[2]/len(good)),q16=counts)
            print(key,role,'coverage, conditional NLL, top1, expected sampled',
                  round(result['retained'],5),round(sums[0]/len(good),6),round(sums[1]/r.size,6),
                  [round(v['drawAccuracy'],6) for v in counts.values()],flush=True)
        del a
    return result
def main():
    preflight();style_preflight()
    for name,digest in PINS_HELD.items():verify((BANK if name=='calibration-coarse.u16' else DATA)/name,digest)
    labels=[json.loads(x) for x in (DATA/'calibration.jsonl').read_bytes().splitlines()]
    assert len(labels)==1440
    idx=nearest(labels)
    src=OUT/'conditional.u16'
    verify(src,read(ROOT/'condition.json')['control'])
    cond=np.fromfile(src,'<u2').reshape(-1,16,24)
    coarse=np.fromfile(BANK/'calibration-coarse.u16','<u2').reshape(-1,16,24)
    fine=np.fromfile(DATA/'calibration-fine.u16','<u2').reshape(-1,32,48)
    controls=[(0,'geometry',cond,coarse),(0,'publicSlot',run_frozen()['fields'][idx],coarse),
        (2,'styleSlot',np.fromfile(STYLE/'coarse/layout.u16','<u2').reshape(-1,16,24)[idx],coarse),
        (1,'childGivenEncodedParent',expand(coarse),fine)]
    save(ROOT/'calibration.json',dict(rows=len(idx),inputs=PINS_HELD,slots=hashlib.sha256(idx.astype('<u2').tobytes()).hexdigest(),
         results={key:score(i,key,r,z) for i,key,r,z in controls}))
if __name__=='__main__':main()
