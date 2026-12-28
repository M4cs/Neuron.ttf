"""Exploratory class separation audit, train metadata and saved fixed-seed previews only.
No weight fitting, no held inputs, no model selection.
"""
from metrics import BASE,read,dump,classes,np,sha,pool
import model as p
import data,torch,itertools,sys
PAIRS=[('cat','dog'),('cat','panda'),('bird','butterfly'),('car','train'),('car','airplane'),
       ('ship','airplane'),('forest','sunset'),('roses','tulips')]
def unit(a):
    x=a.reshape(len(a),-1)
    return x/(np.sqrt((x*x).sum(1,keepdims=True))+1e-9)
def directions(x):
    return unit(x)@unit(x).T
def dist(x):
    a=x.astype('f8').reshape(len(x),-1)
    d=np.einsum('ij,ij->i',a,a)/a.shape[1]
    return np.maximum(0.,d[:,None]+d[None,:]-2*a@a.T/a.shape[1])**.5
def stats(a,names):
    table={}
    new=a[5:,5:]
    med=float(np.median(new[np.triu_indices(len(new),k=1)]))
    for l,r in PAIRS:
        d=float(a[names.index(l),names.index(r)])
        table[l+'-'+r]=dict(rms=d,relative=d/med)
    closest={}
    for j,k in enumerate(names):
        tmp=a[j].copy();tmp[j]=np.inf
        closest[k]=names[tmp.argmin()]
    return dict(medianNew=med,pairs=table,nearest=closest)
@torch.no_grad()
def features(path):
    net=p.load(path,device='cpu')
    labels=net.classes
    e=net.label.weight
    t=torch.tensor([.1,.3,.5,.7,.9,1.])
    phases=t[:,None]*net.freq
    z=net.cond(torch.cat([phases.sin(),phases.cos()],1))
    f=net.film(z[None]+e[:,None])
    # Inspect the class direction in FiLM, after combining with diffusion time.
    result={}
    for key,a in [('embedding',e),('film',f),('highNoiseFilm',f[:,-2:]),('lowNoiseFilm',f[:,:2])]:
        x=a[:-1].numpy()
        target=(a[:-1]-a[-1]).numpy()
        cs=directions(target)
        res=stats(dist(x),labels)
        res['relativeToNull']={k:float(np.sqrt((r*r).mean())) for k,r in zip(labels,target)}
        res['cosineOfNullDirections']={k+'-'+l:float(cs[labels.index(k),labels.index(l)]) for k,l in PAIRS}
        result[key]=res
    return result
def scalarize(x):
    return x@np.array([.299,.587,.114],dtype='f')
def normalized(x):
    return x-x.mean((2,3),keepdims=True)
def image_stats(bank,labels):
    # Same vs cyclically shifted seeds after pooling out high-frequency texture.
    z=bank.astype('f')
    y=scalarize(z)
    thumb=pool(y.reshape(-1,64,96,1),8).reshape(len(z),-1,8,12)
    lum=normalized(thumb)
    gy,gx=np.gradient(thumb,axis=(-2,-1))
    edge=np.hypot(gx,gy)
    result={}
    for name,x in (('rgb',z),('lumaCentered12x8',lum),('edges12x8',edge)):
        a=x.reshape(len(z),len(z[0]),-1)
        values=np.zeros((len(a),len(a)))
        for j,items in enumerate(a):
            for k in range(j):
                err=np.sqrt(((items-a[k])**2).mean(1))
                values[k,j]=values[j,k]=np.median(err)
        r=stats(values,labels)
        r['shiftedSeeds']={}
        for left,right in PAIRS:
            x=a[labels.index(left)];y=a[labels.index(right)]
            cross=np.median(np.sqrt(((x-np.roll(y,1,axis=0))**2).mean(1)))
            key=left+'-'+right
            r['shiftedSeeds'][key]=dict(median=float(cross),sameToShifted=r['pairs'][key]['rms']/float(cross))
        result[name]=r
    return result
def projection(data_dir,labels):
    cfg=read(data_dir/'config.json')
    assert sha((BASE/cfg['source']).read_bytes())==cfg['teacher']
    groups=[]
    for c in labels:
        with np.load(data_dir/(c+'.npz'),allow_pickle=False) as z:
            if groups:assert np.array_equal(ids,z['ids']) and np.array_equal(g,z['cfg'])
            else:ids=z['ids'];g=z['cfg']
            groups.append(z['x'])
    return image_stats(np.stack(groups),labels)
def exposures(updates):
    meta=read(BASE/'provenance.json')
    t=meta['training'];cfg=meta['config'];names=meta['classes']
    rows=[r for path in (p.FLOWERS,p.SOURCE) for r in read(path/'rows.json') if r['split']=='train']
    ids=np.array([names.index(r['category']) for r in rows])
    base=len(t['flowers']['trainIds'])
    _,plan,_=data.schedule(base,rows[base:],names,cfg['steps'],cfg['batch'],cfg['seed'])
    assert sha(plan)==t['scheduleHash']
    out={}
    for step in updates:
        counts=np.bincount(ids[plan[:step].ravel()])
        out[step]={c:dict(rows=int((ids==i).sum()),draws=int(m),expectedConditional=float(m*.86),
                    expectedConditionalPerPhoto=float(m*.86/(ids==i).sum()),
                    expectedDropCount=float(m*.14),dropStd=float(np.sqrt(m*.14*.86)))
                   for i,(c,m) in enumerate(zip(names,counts))}
    return out
def main():
    torch.set_num_threads(1)
    names=classes()
    steps=list(map(int,sys.argv[1:])) or [500,2000,5000,10000,15000,20000]
    result={step:features(BASE/f'ema-{step:06d}.pt') for step in steps}
    measures=projection(BASE.parent/'camera'/'lumen'/'c15',names)
    exp=exposures(steps)
    payload=dict(labels=names,estimatedDropProbability=.14,draws=exp,vectors=result,previewC15=measures)
    dump(BASE/('diagnosis-'+str(max(steps))+'.json'),payload)
    for step,res in result.items():
        print('Step',step,'relative distance to new-label median',[(k,round(v['relative'],3)) for k,v in res['film']['pairs'].items()])
    for k,z in measures.items():
        print(k,'relative distance to median',[(a,round(b['relative'],3)) for a,b in z['pairs'].items()])
    for k in ('cat','dog','car','bird','panda','sunset'):print(k,exp[15000][k])
if __name__=='__main__':main()
