"""Evaluate prior-neighbor signals, including genuinely dynamic substitutions when child neighbors become visible."""
from reconstruct import *
from prelook import ROLES
def resolve(name):
    choices=[(k,suf) for k in ROLES for suf in ('','Mode','Cold','Warm') if name==k+suf]
    assert len(choices)==1
    return choices[0]
def loadcodes(role):
    path=ROOT/f'fine-{role}.npz'
    report=read(ROOT/(role+'-prelook.json'))
    verify(path,report['groups'])
    d=get(path)
    return d['atlas'],d['labels'],d['groups'],int(d['radix'])
def dynamic(name,field,tape):
    role,_=resolve(name)
    atlas,labels,groups,radix=loadcodes(role)
    q=readtable(1,name)
    digit=tape[...,1]//2
    if role!='hybrid':
        ids=pair(groups,radix,[atlas[j,n] for j,n in enumerate(neighborhood(field,R))])
        return q[field,ids,digit]
    guess=head(1)['support'][:,0]
    assert np.array_equal(atlas[:,:R],labels[:,guess])
    z=guess[field]
    step=tape[...,0]//4
    for j in range(8):
        a,b,c=np.where(step==j)
        e=np.pad(z,[(0,0),(1,1),(1,1)],constant_values=12288)
        ctx=pair(groups,radix,(labels[0,e[a,b+1,c]],labels[1,e[a,b+1,c+2]],labels[2,e[a,b,c+1]],labels[3,e[a,b+2,c+1]]))
        z[a,b,c]=q[field[a,b,c],ctx,digit[a,b,c]]
    return z
def diagnose(role,field,truth):
    atlas,labels,groups,radix=loadcodes(role)
    y=ranks(field,truth,head(1)['support'],head(1)['counts'],12288)
    seen=np.flatnonzero(y>=0)
    t=np.random.default_rng(8127).integers(0,8,y.shape,dtype='uint8')
    a=[atlas[j,side] for j,side in enumerate(neighborhood(field,R))]
    if role=='hybrid':
        for j,(side,ts) in enumerate(zip(neighborhood(truth,12288),neighborhood(t,8))):
            a[j]=np.where(ts<t,labels[j,side],a[j])
    c=pair(groups,radix,a)
    path=OUT/f'fine-{role}-weights.npz'
    verify(path,read(ROOT/(role+'-prelook.json'))['sha256'])
    prob=get(path)['probability']
    row=field.ravel()[seen]
    ctx=c.ravel()[seen]
    target=y.ravel()[seen]
    ce=-np.log(prob[row,ctx,target])
    acc=(prob.argmax(-1)[row,ctx]==target)
    return dict(sites=int(y.size),retained=int(len(seen)),ce=float(ce.mean()),accuracy=float(acc.sum()/y.size))
NAMES=[role+suf for role in ROLES for suf in ('Mode','','Cold','Warm')]
def held():
    for name,digest in PINS_HELD.items():verify((BANK if name=='calibration-coarse.u16' else DATA)/name,digest)
    verify(DATA/'calibration.u8','8f8dced4c2c7b4e04c250690bc94ef3d522068bf40ba50503bfc81c54ad23688')
    truth=np.fromfile(DATA/'calibration.u8','uint8').reshape(-1,128,192)
    field=expand(np.fromfile(BANK/'calibration-coarse.u16','<u2').reshape(-1,16,24))
    child=np.fromfile(DATA/'calibration-fine.u16','<u2').reshape(-1,32,48)
    tape=np.random.default_rng(17316).integers(0,32,(*field.shape,2),dtype='uint16')
    assert hashlib.sha256(tape.tobytes()).hexdigest()==read(ROOT/'recovery.json')['tape']
    evidence={k:diagnose(k,field,child) for k in ROLES}
    answers={}
    for name in NAMES:
        z=dynamic(name,field,tape)
        x=image(z)
        row=observe(x,truth)
        row['token']=(z==child).mean((1,2))
        answers[name]=avg(row)
        print(name,round(evidence[resolve(name)[0]]['ce'],5),*(round(answers[name][k],6) for k in ['pixel','allF1','allInkF1','macroF1','fineF1','interiorF1','token']),flush=True)
    save(ROOT/'forecast-recovery.json',dict(teacher=evidence,freeChildGivenEncodedParent=answers))
def panel(i):
    q=locked(i)
    f=expand(q['parents'])
    base=image(q['children'])
    preview=image(readtable(1,'net')[f,0,8])
    meta=read(STYLE/'coarse/layout.json')['poses']
    results={}
    for name in ['net','mode','independent','edge','edgeMode','edge@25']+NAMES:
        z=dynamic(name,f,q['fine']) if name in NAMES else sample(1,name,f,q['fine'])
        x=image(z)
        row=enriched(x)
        row.update(sun(x,meta))
        row.update(pixelDelta=(base!=x).mean((1,2)),previewDelta=(preview!=x).mean((1,2)))
        results[name]=row
        print(LEVELS[i],name,*(round(float(row[k].mean()),5) for k in ['gridGap','macroExcess','fineExcess','macroInk','fineInk','edgeRate','strict','diskContrast','previewDelta']),flush=True)
    pairs=[('look','net'),('look','priorBit'),('look','lookPrior'),('hybrid','net'),('hybrid','edge'),('hybrid','lookPrior'),('hybridMode','mode'),('lookMode','mode')]
    save(ROOT/(LEVELS[i]+'-forecast.json'),dict(results={k:avg(v) for k,v in results.items()},
       paired={k+'__vs__'+n:paired(results[k],results[n]) for k,n in pairs}))
if __name__=='__main__':
    preflight();style_preflight()
    held()
    for i in [2,0]:panel(i)
