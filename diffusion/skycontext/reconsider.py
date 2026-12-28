"""Numerical ablations only. Score amplification and synchronous confidence-gated mode substitution."""
from panel import *
def enriched(x):
    row=tex(x)
    row['gridGap']=row['macroRate']-row['fineRate']
    row['inkGap']=row['fineInk']-row['macroInk']
    return row
def gain(i,role,value):
    d=head(i)
    log=logits(i,role,d)
    p=logits(i,'marginal',d)
    with np.errstate(invalid='ignore'):
        scores=np.where(np.isfinite(p),p+(log-p)*value,-np.inf)
    return scores
def export(i):
    report={}
    s=head(i)['support']
    for role in ('binary','edge'):
        z=logits(i,role,head(i))
        mode=np.take_along_axis(s[:,None],z.argmax(2)[:,:,None],axis=2).squeeze(2)
        conf=np.exp(z.max(2))
        if role=='edge':assert np.array_equal(mode,readtable(i,'edgeMode')[:,:,0])
        path=OUT/f'{LEVELS[i]}-{role}-gate.npz'
        np.savez_compressed(path,mode=mode,conf=conf)
        report[role+'gate']=sha(path)
        del z
        for amp in [1.5,2.,3.]:
            name=role+str(int(amp*10))
            a=gain(i,role,amp)
            table=quantize(a,s,read(folder(i)/'sampler.json')['temperature'])
            path=tablepath(i,name)
            np.savez_compressed(path,q=table)
            report[name]=sha(path)
            del a
    return report
def parse(kind):
    name,_,gate=kind.partition('@')
    return name,None if not gate else int(gate)/100
def propose(i,role,r,z):
    tags,groups,radix=codes(i,role)
    ctx=pair(groups,radix,[tags[k,t] for k,t in enumerate(neighborhood(z,len(book(i))))])
    d=get(OUT/f'{LEVELS[i]}-{role}-gate.npz')
    return d['mode'][r,ctx],d['conf'][r,ctx]
def sample(i,kind,r,tape):
    name,gate=parse(kind)
    z=generate(i,name,r,tape)
    if gate is None:return z
    update,conf=propose(i,edge_role(name),r,z)
    return np.where(conf>=gate,update,z)
def matrix():
    rows=[('net','net'),('mode','mode'),('independent','independent'),('edgeCold','edgeCold'),
          ('edgeMode','edgeMode'),('netCold','netCold')]
    for role in ['binary','edge']:
        rows+=[(role,role)]
        for suffix in ['@0','@25','@50','@75','15','20','30']:
            rows+=[(role+suffix,role+suffix)]
            if role=='edge' and suffix in ['@25','20']:rows+=[(role+suffix,role),(role,role+suffix)]
    return rows
def test(i):
    f=locked(i)
    shown=image(f['children'])
    meta=read(STYLE/'coarse/layout.json')['poses']
    results={}
    for a,b in matrix():
        p=sample(i,a,f['fields'],f['coarse'])
        fields=expand(p)
        z=sample(1,b,fields,f['fine'])
        x=image(z)
        row=enriched(x)
        row.update(sun(x,meta))
        row.update(pixelDelta=(x!=shown).mean((1,2)),macroDelta=(p!=f['parents']).mean((1,2)),fineDelta=(z!=f['children']).mean((1,2)))
        name=a+'-'+b
        results[name]=row
        print(LEVELS[i],name,*(round(float(row[k].mean()),5) for k in ['gridGap','macroExcess','fineExcess','macroInk','fineInk','edgeRate','strict','diskContrast']),flush=True)
    np.savez_compressed(OUT/(LEVELS[i]+'-sweep.npz'),**{k+'__'+metric:v for k,row in results.items() for metric,v in row.items()})
    tests={k+'__vs__'+n:paired(results[k],results[n])
           for k in ['edge-edge','edge@25-edge@25','edge20-edge20','edgeCold-edgeCold','edgeMode-edgeMode']
           for n in ['net-net','mode-mode',k.replace('edge','binary') if 'Cold' not in k and 'Mode' not in k else 'edge-edge']}
    save(ROOT/(LEVELS[i]+'-sweep.json'),dict(models={k:avg(row) for k,row in results.items()},paired=tests,rows=768))
if __name__=='__main__':
    preflight();style_preflight()
    save(ROOT/'secondary.json',{LEVELS[i]:export(i) for i in [2,1,0]})
    for i in [2,0]:test(i)
