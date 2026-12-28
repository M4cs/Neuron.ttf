"""Paired source fidelity and ablations. Scores are computed only after all renders freeze."""
from settings import *
import argparse,csv
from collections import defaultdict

def edges(p):
    b=np.zeros_like(p,bool)
    b[:,:,:-1]|=p[:,:,1:]!=p[:,:,:-1]
    b[:,:-1]|=p[:,1:]!=p[:,:-1]
    return b

def dilation(v):
    w=np.pad(v,((0,0),(1,1),(1,1)))
    x=w[:,:,:-2]|w[:,:,1:-1]|w[:,:,2:]
    return x[:,:-2]|x[:,1:-1]|x[:,2:]

def spots(p):
    n,h,w=p.shape
    x=np.pad(p,((0,0),(1,1),(1,1)),mode='edge')
    z=np.ones_like(p,bool)
    for i,j in [(i,j) for i in range(3) for j in range(3) if (i,j)!=(1,1)]:
        z &= x[:,i:i+h,j:j+w]!=p
    return z

def count(x):
    return x.sum(axis=(1,2),dtype=np.int64)

def measure(x,y,u,pal):
    eq=x==y;ed=edges(x);ey=edges(y);sx=spots(x);sy=spots(y)
    prec=count(ed&dilation(ey))/np.maximum(1,count(ed))
    rec=count(ey&dilation(ed))/np.maximum(1,count(ey))
    tolerance=2*prec*rec/np.maximum(prec+rec,1e-10)
    d=dict(equal=count(eq),pixels=np.full(len(x),x.shape[1]*x.shape[2],np.int64),
           color=np.abs(pal[x]-pal[y]).sum(axis=(1,2,3),dtype=np.int64),
           edges=count(ed)+count(ey),overlapEdges=2*count(ed&ey),tolerance=tolerance,
           spots=count(sx),truthSpots=count(sy),spurious=count(sx&~sy&~eq),lost=count(sy&~sx&~eq))
    for bit,key in [(1,'actor'),(2,'visible'),(4,'portrait'),(8,'eyes'),(16,'anchor'),(0,'world')]:
        region=(u&bit)>0 if bit else (u&1)==0
        d[key+'Pixels']=count(region);d[key+'Equal']=count(eq&region)
    return d

def score(stats,ids):
    s={k:v[ids].sum() for k,v in stats.items()}
    n=len(ids)
    f=lambda num,den:round(float(num/den),7) if den else None
    result=dict(n=n,palette=f(s['equal'],s['pixels']),rgbMAE=f(s['color'],s['pixels']*3),exactEdgeF1=f(s['overlapEdges'],s['edges']),edgeF1=f(s['tolerance'],n))
    for k in ('actor','visible','portrait','eyes','anchor','world'):
        result[k]=f(s[k+'Equal'],s[k+'Pixels'])
    for k in ('spots','truthSpots','spurious','lost'):result[k]=f(s[k],n)
    return result

def wins(a,b,ids):
    z={}
    for k in ('equal','actorEqual','visibleEqual','eyesEqual','anchorEqual','spurious','lost','color','exactEdgeF1'):
        def val(d):
            if k=='exactEdgeF1':return d['overlapEdges'][ids]/d['edges'][ids]
            return d[k][ids]
        delta=(val(b)-val(a))*(-1 if k in ('spurious','lost','color') else 1)
        z[k]=[int((delta>0).sum()),int((delta==0).sum()),int((delta<0).sum())]
    return z

def loadrefs(out,split):
    with np.load(out/(split+'-reference.npz')) as f:y=f['pixels'];u=f['mask']
    refs=[json.loads(s) for s in (out/(split+'-reference.jsonl')).read_bytes().splitlines()]
    stamp=get(out/'reference.json')[split]
    assert sha(y)==stamp['targets'] and sha(u)==stamp['masks']
    assert all(r['index']==i for i,r in enumerate(refs))
    return refs,y,u

def groups(refs,split):
    ids=defaultdict(list)
    for i,r in enumerate(refs):
        if not r['available']:continue
        if split=='native':
            primary=r['subset']=='primary'
            matched=r['accepted']
            ids['primary' if primary else 'wording'].append(i)
            if not matched:ids['seaCliffs'].append(i)
            if matched:ids['corrected'].append(i)
            if not (primary and matched):continue
        ids['exact'].append(i);ids[r['family']].append(i)
        if split=='control':ids['olderPair' if r['noun']=='owl' else 'novelPairs'].append(i)
        ids['animal-'+r['noun']].append(i)
        ids['action-'+r['action']].append(i)
    return ids

def compute(models,out):
    checks=get(out/'numerical.json')['samplers']
    pal=np.int16(get(D/models[0]/'codec.json')['palette'])
    assert pal.shape==(16,3)
    summary={}
    for split in ('native','control'):
        refs,y,u=loadrefs(out,split);members=groups(refs,split)
        if split=='control':
            assert set(get(out/'overlap.json')['semanticHits'])=={'owl/driving'}
            fields=[json.loads(s) for s in (out/'captions.jsonl').read_bytes().splitlines()]
            for i,e in enumerate(fields):
                assert refs[i]['sourceId']==e['id']
                members['reachable' if e['corrected']['identical'] else 'outside'].append(i)
        good=np.array([i for i,r in enumerate(refs) if r['available']])
        allstats={}
        for name in models:
            with np.load(out/(name+'-'+split+'.npz')) as f:
                for method in ('mode','independent','full'):
                    tag=name+'/'+method
                    x=f[method]
                    assert sha(x)==checks[name][split]['pixels'][method]
                    stats={}
                    for start in range(0,len(good),40):
                        ii=good[start:start+40]
                        batch=measure(x[ii],y[ii],u[ii],pal)
                        if not stats:stats={k:np.zeros(len(refs),v.dtype) for k,v in batch.items()}
                        for k,v in batch.items():stats[k][ii]=v
                    allstats[tag]=stats
                    print(split,tag,score(stats,members['exact']),flush=True)
        with (out/(split+'-rows.csv')).open('w',encoding='ascii',newline='') as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow(['index','animal','seed','method',*stats])
            for k,s in allstats.items():
                for i in good:
                    r=refs[i];w.writerow([i,r['noun'],r['seed'],k,*[v[i] for v in s.values()]])
        result={}
        for label,ii in members.items():
            by={k:score(d,ii) for k,d in allstats.items()}
            unique=len({refs[i]['target'] for i in ii})
            result[label]=dict(unique=unique,scores=by)
            pairs={}
            if '-' not in label:
                for method in ('mode','independent','full'):
                    for name in models[1:]:
                        pairs[name+'-vs-'+models[0]+'/'+method]=wins(allstats[models[0]+'/'+method],allstats[name+'/'+method],ii)
                for name in models:
                    for other in ('mode','independent'):
                        pairs[name+'/full-vs-'+other]=wins(allstats[name+'/'+other],allstats[name+'/full'],ii)
                result[label]['winsTiesLosses']=pairs
        summary[split]=result
    put(out/'scores.json',summary)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--models',nargs='+',default=MODELS)
    ap.add_argument('--out',default='run')
    args=ap.parse_args()
    compute(args.models,directory(args.out))
