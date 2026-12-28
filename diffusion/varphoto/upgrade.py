"""Replace a measured subset of the offline response distribution, preserving
all other subject families exactly. One student, no per-class runtime route.
"""
from bank import *
def refresh(name,dest,rho=.993,sibling=1.,copies=16):
    configure();init()
    short=PH/name;d=PH/dest
    docs=short/'selection.json'
    sel=read(docs)
    path=identify(sel['source'])
    assert sha(path.read_bytes())==sel['teacher'] and 0<rho<=1 and 0<sibling<=1
    assert copies==16 and sel['n']==32
    items=list(sel['decisions'])
    assert set(items)<=set(NAMES)
    net=layoutnet.read_net(path)
    d.mkdir(exist_ok=True);credits(d)
    shutil.copyfile(STORE/'pd12/focused/CREDITS.txt',d/'COMMONS-CREDITS.txt')
    params=dict(teacher=sel['teacher'],source=sel['source'],classes=items,shortlist=name,
            selection=sha(docs.read_bytes()),steps=sel['steps'],rho=rho,sibling=sibling,copies=copies,n=32)
    cfg=d/'config.json'
    if cfg.is_file():assert read(cfg)==params
    else:put(cfg,params)
    start=time.perf_counter()
    for k in items:
        rows=sel['decisions'][k]
        target=d/(k+'.npy')
        if target.exists():continue
        groups=[]
        assert len(rows)==32
        if min(r['seed'] for r in rows)<800000000:raise ValueError('must not reuse any test seeds')
        for i in range(0,len(rows),2):
            atom=[r['seed'] for r in rows[i:i+2] for _ in range(copies)]
            g=[r['cfg'] for r in rows[i:i+2] for _ in range(copies)]
            # Common offset scheme, disjoint from the source-selection and evaluation panels.
            ticks=[702006901+j*1090781+t*877 for j in range(i,i+2) for t in range(copies)]
            pair=[1005000000+j*1090781 for j in range(i,i+2) for t in range(copies)]
            if 'alternatives' in sel:
                assert sibling==1.
                partners=sel['alternatives'][k]
                routes=[pair[int(t>=copies//2)] for pair in zip(rows[i:i+2],partners[i:i+2]) for t in range(copies)]
                atom=[r['seed'] for r in routes];g=[r['cfg'] for r in routes]
                assert min(atom)>=800000000
            x=varvista.initial_noise(atom,'cuda')
            if sibling<1.:
                # Branch into equally populated sibling neighborhoods sharing global pose.
                w=torch.tensor([1. if (j%copies)<copies//2 else sibling for j in range(len(atom))],device='cuda').view(-1,1,1,1)
                x=x*w+varvista.initial_noise(pair,'cuda')*(1-w*w).sqrt()
            x=x*rho+varvista.initial_noise(ticks,'cuda')*math.sqrt(1-rho*rho)
            batch=varvista.draw(net,[k]*len(atom),ticks,steps=sel['steps'],cfg=g,initial=x)
            groups.append(batch.reshape(2,copies,64,96,3))
        frames=np.concatenate(groups)
        assert frames.shape==(32,copies,64,96,3)
        with target.with_suffix('.part').open('wb') as f:np.save(f,frames)
        os.replace(target.with_suffix('.part'),target)
        print(k,frames.shape,round(time.perf_counter()-start,1),flush=True)
    put(d/'responses.json',dict(**params,digests={k:sha(np.load(d/(k+'.npy'))) for k in items},queries=len(items)*32*copies,seconds=time.perf_counter()-start))
def combine(parent,sources,dest):
    """Combine per-category training cohorts into a new source for studio.py."""
    configure()
    orig=PH/parent
    meta=read(orig/'result.json');allnames=meta['classes']
    assert allnames==list(NAMES) and meta['n']==32 and meta['copies']==16
    d=PH/dest
    d.mkdir(exist_ok=True,parents=True)
    assert d.parent==PH and d!=orig
    table={};changes={};manifest={}
    # Colon-free selectors so the same grammar works with Windows paths.
    for part in sources:
        sid,_,tags=part.partition('+')
        folder=PH/sid
        src=read(folder/'responses.json')
        f=PH/src['shortlist']/'selection.json'
        assert sha(f.read_bytes())==src['selection']
        sel=read(f)
        assert src['steps']==meta['steps']
        for k in tags.split('+') if tags else src['classes']:
            assert k in src['classes'] and k not in table
            x=np.load(folder/(k+'.npy'),mmap_mode='r')
            assert sha(x)==src['digests'][k] and x.shape==(32,16,64,96,3)
            table[k]=x
            changes[k]=sid
            meta['seeds'][k]=sel['decisions'][k]
        manifest[sid]=src
    provenance=dict(original=dict(bank=parent,teacher=meta['teacher'],source=meta['source'],digest=sha((orig/'result.json').read_bytes())),
                    replacements=changes,new=manifest)
    digest=sha(json.dumps(provenance,sort_keys=True).encode())
    if (d/'sources.json').exists():assert read(d/'sources.json')==provenance
    else:put(d/'sources.json',provenance)
    put(d/'selection.json',dict(decisions=meta['seeds'],parents=provenance))
    digests=[]
    for j in range(32):
        x=np.load(orig/f'latent{j:03}.npy')
        assert sha(x)==meta['digests'][j]
        for k,arr in table.items():x[allnames.index(k)]=arr[j]
        np.save(d/f'latent{j:03}.npy',x);digests.append(sha(x))
    meta.update(teacher=digest,source='refine/multi',shortlist=dest,selection=sha((d/'selection.json').read_bytes()),digests=digests,
        sources=provenance,rhoByCohort=True,queries=32*16*len(allnames),split='training only, composite provenance, no held seeds')
    meta.pop('seconds',None)
    credits(d);shutil.copyfile(STORE/'pd12/focused/CREDITS.txt',d/'COMMONS-CREDITS.txt')
    put(d/'result.json',meta)
    print('Updated',changes,'preserved',len(allnames)-len(table),'query rows',meta['queries'],digest)
if __name__=='__main__':
    if sys.argv[1]=='combine':
        combine(sys.argv[2],sys.argv[4:],sys.argv[3])
    else:
        p=argparse.ArgumentParser()
        p.add_argument('name');p.add_argument('dest')
        p.add_argument('--rho',type=float,default=.993);p.add_argument('--sibling',type=float,default=1.)
        a=p.parse_args();refresh(**vars(a))
