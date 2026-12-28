"""Generate free samples from the input strings alone. Diagnostics compare matched outputs, never receive a matching image."""
from tables import *
def locked(i):
    name='public' if i==0 else 'style'
    data=get(OUT/(name+'.npz'))
    lock=read(ROOT/(name+'.json'))
    for k,v in data.items():assert hashlib.sha256(v.tobytes()).hexdigest()==lock['hashes'][k]
    return data
def tex(x):
    """Both axes weighted equally. Fine splits are odd multiples of four. Macro splits are multiples of eight."""
    n=len(x)
    c=x[:,1:-1,1:-1]
    up=x[:,:-2,1:-1]
    strict=(c!=up)&(x[:,2:,1:-1]==up)&(x[:,1:-1,:-2]==up)&(x[:,1:-1,2:]==up)
    singleton=np.ones_like(c,bool)
    for dy in range(3):
        for dx in range(3):
            if (dy,dx)!=(1,1):singleton&=c!=x[:,dy:dy+c.shape[1],dx:dx+c.shape[2]]
    out=dict(singleton=singleton.sum((1,2)),strict=strict.sum((1,2)))
    for z in [x,x.transpose(0,2,1)]:
        e=z[:,:,1:]!=z[:,:,:-1]
        out['edgeRate']=out.get('edgeRate',0)+.5*e.mean((1,2))
        col=np.arange(1,z.shape[2])%8
        row=np.arange(1,z.shape[1])%8
        incoming=e[:,:-1]
        down=e[:,1:]
        bent=down.copy()
        bent[:,:,1:]|=down[:,:,:-1]
        bent[:,:,:-1]|=down[:,:,1:]
        stay=(z[:,:-1,1:]==z[:,1:,1:])&(z[:,:-1,:-1]==z[:,1:,:-1])
        same=incoming&stay
        bend=incoming&bent
        for key,col_ix,row_ix in [('macro',col==0,row==0),('fine',col==4,row==4),('inside',col%4!=0,row%4!=0)]:
            out[key+'Rate']=out.get(key+'Rate',0)+.5*e[:,:,col_ix].mean((1,2))
            den=np.maximum(1,incoming[:,row_ix].sum((1,2)))
            out[key+'Ink']=out.get(key+'Ink',0)+.5*same[:,row_ix].sum((1,2))/den
            out[key+'Bend']=out.get(key+'Bend',0)+.5*bend[:,row_ix].sum((1,2))/den
    for key in ['macro','fine']:
        out[key+'Excess']=out[key+'Rate']-out['insideRate']
    return out
def sun(x,labels):
    """Fixed daylight, dusk, dawn and moon disk ink at the known anchor. This is a localization proxy, not ground truth masks."""
    sx,sy=np.array([(2*r['sunX'],2*r['sunY']) for r in labels],int).T
    yy,xx=np.mgrid[-16:17,-16:17]
    yy=(sy[:,None,None]+yy[None]).clip(0,127)
    xx=(sx[:,None,None]+xx[None]).clip(0,191)
    center=x[np.arange(len(x))[:,None,None],yy,xx]
    ink=np.array([7 if r['light']=='daylight' else 8 for r in labels],dtype='uint8')
    disk=center==ink[:,None,None]
    dist=(yy-sy[:,None,None])**2+(xx-sx[:,None,None])**2
    core=dist<=8**2
    ring=dist>=14**2
    inner=(core&disk).sum((1,2))/core.sum((1,2))
    outer=(ring&disk).sum((1,2))/ring.sum((1,2))
    return dict(diskCore=inner,diskContrast=inner-outer,diskMiss=(inner<.05).astype(float))
def compare(a,b):
    active=a!=b
    linked=np.zeros_like(active,bool)
    linked[:,1:]|=active[:,:-1]
    linked[:,:-1]|=active[:,1:]
    linked[:,:,1:]|=active[:,:,:-1]
    linked[:,:,:-1]|=active[:,:,1:]
    return dict(changed=active.mean((1,2)),alone=(active&~linked).sum((1,2)))
def avg(row):return {k:float(v.mean()) for k,v in row.items()}
def paired(first,other):
    d={k:(first[k]-other[k]).reshape(96,8).mean(1) for k in first if k in other}
    dt=np.array(list(d.values()))
    draws=np.random.default_rng(842).multinomial(96,np.full(96,1/96),4000)
    lo,hi=np.percentile(dt@draws.T/96,[2.5,97.5],axis=1)
    return {k:dict(delta=float(v.mean()),lo=float(lo[j]),hi=float(hi[j])) for j,(k,v) in enumerate(d.items())}
def variants():
    return list(dict.fromkeys([('net','net')]+[(a,'net') for a in METHODS]+[('net',a) for a in METHODS]+[(a,a) for a in METHODS]+[('edge','edgeWarm'),('edgeMode','edgeWarm'),('edgeCold','edge')]))
def cohort(i):
    t=time.perf_counter()
    f=locked(i)
    cases=variants()
    shown=image(f['children'])
    meta=read(STYLE/'coarse/layout.json')['poses']
    preview=readtable(1,'net')[:,0,8]
    results={}
    keep={}
    for a,b in cases:
        if a not in keep:keep[a]=generate(i,a,f['fields'],f['coarse'])
        p=keep[a]
        field=expand(p)
        z=generate(1,b,field,f['fine'])
        if (a,b)==('net','net'):assert np.array_equal(p,f['parents']) and np.array_equal(z,f['children'])
        x=image(z)
        row=tex(x)
        row.update(sun(x,meta))
        row.update(macroDelta=(p!=f['parents']).mean((1,2)),fineDelta=(z!=f['children']).mean((1,2)),
                    pixelDelta=(x!=shown).mean((1,2)))
        row.update(compare(x,image(preview[field])))
        name=a+'-'+b
        results[name]=row
        print(LEVELS[i],name,*(round(float(row[k].mean()),5) for k in ['macroExcess','fineExcess','macroInk','fineInk','edgeRate','strict','diskContrast','changed']),round(time.perf_counter()-t,1),flush=True)
    np.savez_compressed(OUT/(LEVELS[i]+'-measurements.npz'),**{k+'__'+metric:v for k,row in results.items() for metric,v in row.items()})
    targets={'edge-edge':['net-net','mode-mode','independent-independent','binary-binary','edgeMode-edgeMode'],
             'edge-net':['net-net','binary-net','independent-net'],'net-edge':['net-net','net-binary','net-independent','net-mode'],
             'net-net':['mode-mode','independent-independent','netMode-netMode','blank-blank','net-mode'],
             'edge-edgeWarm':['net-net','edge-edge','net-netWarm'],'net-edgeWarm':['net-netWarm','net-net']}
    tests={k+'__vs__'+n:paired(results[k],results[n]) for k,refs in targets.items() for n in refs}
    save(ROOT/(LEVELS[i]+'-panel.json'),dict(models={k:avg(row) for k,row in results.items()},paired=tests,rows=768))
def reference():
    path=DATA/'calibration.u8'
    verify(path,'8f8dced4c2c7b4e04c250690bc94ef3d522068bf40ba50503bfc81c54ad23688')
    x=np.fromfile(path,'uint8').reshape(-1,128,192)
    labels=[json.loads(s) for s in (DATA/'calibration.jsonl').read_bytes().splitlines()]
    row=tex(x)
    row.update(sun(x,labels))
    save(ROOT/'texture.json',dict(rows=len(x),sha=sha(path),nativeArtwork=avg(row)))
    print('held art',avg(row),flush=True)
if __name__=='__main__':
    preflight();style_preflight()
    for i in [2,0]:cohort(i)
    reference()
