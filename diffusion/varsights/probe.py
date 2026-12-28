"""Palette-independent probe on paired 192x128 landscapes. CPU, NumPy and Pillow."""
import os
for key in ('OPENBLAS','OMP','MKL','NUMEXPR'): os.environ[key+'_NUM_THREADS']='1'
from pathlib import Path
from collections import Counter
from hashlib import sha256
import numpy as np
import json,re,sys

HERE=Path(__file__).resolve().parent
D=HERE.parent
L=D/'latent/detail'
V=D/'vareval'
PLACES=['mountains','city','sea cliffs','cherry grove']
H=72
def digest(p):
    h=sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()
def load(p):return json.loads(p.read_bytes())
def references():
    train=[];held={};hashes={}
    def source(root,j,b,manifest):
        for name in (j,b):
            hashes[str((root/name).relative_to(D))]=digest(root/name)
            assert hashes[str((root/name).relative_to(D))]==manifest['hashes'][name]
        tags=[json.loads(v) for v in (root/j).read_bytes().splitlines()]
        data=np.memmap(root/b,dtype='u1',mode='r').reshape(-1,128,192)
        assert len(tags)==len(data)
        return tags,data
    root=L/'overparts'
    plans=load(D/'scenestudy/plan.json')
    reserved={tuple(t) for t in load(L/'unibank/split.json')['excluded']}
    for part in ['train','calibration']:
        rows,x=source(root,part+'.jsonl',part+'.u8',load(root/'manifest.json'))
        for i,r in enumerate(rows):
            if r['action']!='riding':continue
            assert r['split']==part and r['design'] in plans['actors'][r['actor']]['train']
            assert r['action']!=plans['held'][r['actor']]
            assert (r['actor'],r['action'],r['setting']) not in reserved
            target=held.setdefault('overlandCalibration',[]) if part=='calibration' else (
                held.setdefault('overlandLowView',[]) if r['view']=='low side' else train)
            target.append((PLACES.index(r['setting']),x[i].copy()))
    root=L/'vardata/strong10'
    designs=load(D/'varworld/split.json')['designs']
    rows,x=source(root,'rows.jsonl','world.u8',load(root/'record.json'))
    used=Counter()
    for i,t in enumerate(rows):
        r=t['world'];a=t['subject'];p=r['setting']
        if r['action']!='riding' or p not in PLACES:continue
        assert r['design'] in designs[p]['train'] and (a['actor'],a['action'],p) not in reserved
        if r['view']!='profile':
            target=held.setdefault('varworldSideViews',[])
        elif a['source']=='varcast':
            k=(p,r['light'],r['design'])
            j=used[k];used[k]+=1
            cut=7 if r['design'] in designs[p]['train'][:2] else 6
            if j>=cut+6:continue
            target=train if j<cut else held.setdefault('varworldProfile',[])
        else:continue
        target.append((PLACES.index(p),x[i].copy()))
    def arrays(items):
        y,x=zip(*items)
        return np.stack(x),np.array(y)
    assert len(train)==768 and len(held['varworldProfile'])==360
    h={sha256(x[:H]).digest() for _,x in train}
    assert all(sha256(x[:H]).digest() not in h for g in held.values() for _,x in g)
    return arrays(train),{key:arrays(items) for key,items in held.items()},hashes

def tiles(x):return x[:,:H].reshape(-1,6,12,16,12).transpose(0,1,3,2,4)
def describe(x):
    # Directed changes in disjoint 12x12 tiles, no palette IDs, luminance or road.
    a=tiles(x)
    v=[]
    for d in [1,4,7]:
        for diff in [a[...,d:,:]!=a[...,:-d,:],a[...,:,d:]!=a[...,:,:-d],
                     a[...,d:,d:]!=a[...,:-d,:-d],a[...,d:,:-d]!=a[...,:-d,d:]]:
            v.append(diff.mean(axis=(-2,-1)))
    return np.stack(v,-1)
def coarse(x):
    # Directional distances between 4x4 histograms. Invariant to all within-cell permutations.
    a=x[:,:H].reshape(-1,18,4,48,4).transpose(0,1,3,2,4).reshape(-1,16)
    h=np.bincount((a+16*np.arange(len(a),dtype='i4')[:,None]).ravel(),minlength=len(a)*16)
    a=h.reshape(len(x),6,3,16,3,16).transpose(0,1,3,2,4,5).astype('f4')/16
    v=[]
    for d in [1,2]:
        for diff in [a[...,d:,:,:]-a[...,:-d,:,:],a[...,:,d:,:]-a[...,:,:-d,:],
                     a[...,d:,d:,:]-a[...,:-d,:-d,:],a[...,d:,:-d,:]-a[...,:-d,d:,:]]:
            v.append(np.abs(diff).sum(-1).mean(axis=(-2,-1))*.5)
    return np.stack(v,-1).astype('f8')
def fit(x,y,describe=coarse):
    v=describe(x)
    mu=v.mean(axis=0)
    sd=v.std(axis=(0,1,2))
    def z(a):return np.clip((a-mu)/sd,-3.,3.)
    u=z(v).reshape(len(x),-1)
    targets=np.eye(4)[y]-.25
    weight=np.linalg.solve(u@u.T+np.eye(len(x))*u.shape[1]*.5,targets)
    weights=(u.T@weight).reshape(*mu.shape,4)
    def apply(x):return np.einsum('nhwc,hwck->nhwk',z(describe(x)),weights)
    return apply
def scores(f,valid=None):
    if valid is not None:return (f*valid[...,None]).mean(axis=(1,2))*96
    return f.sum(axis=(1,2))
def metrics(v,y):
    p=v.argmax(1);mask=y==0
    auc=((v[mask,0,None]>v[~mask,0]).mean()+.5*(v[mask,0,None]==v[~mask,0]).mean())
    return dict(n=len(y),positives=int(mask.sum()),accuracy=round(float((p==y).mean()),3),tp=round(float((p[mask]==0).mean()),3),fp=round(float((p[~mask]==0).mean()),3),auc=round(float(auc),3),
        pos=round(float(v[mask,0].mean()),3),neg=round(float(v[~mask,0].mean()),3))
def rnd(x):return round(float(x),4)
def tab(v):
    return dict(votes=dict(Counter(PLACES[k] for k in v.argmax(1))),
                mountainGap=rnd((v[:,0]-v[:,1:].max(1)).mean()))
def gradients(a):
    p=a.reshape(a.shape[0]//4,4,48,4).transpose(0,2,1,3).reshape(-1,16)
    h=np.bincount((p+16*np.arange(len(p))[:,None]).ravel(),minlength=len(p)*16).reshape(-1,48,16)/16
    return np.concatenate([np.abs(np.diff(h,axis=i)).sum(-1).ravel() for i in (0,1)])
def variety(a,b,valid=None):
    if valid is None:valid=np.ones_like(a,bool)
    ah,bh=[np.bincount(q[valid],minlength=16)/valid.sum() for q in (a,b)]
    g=[gradients(q) for q in (a,b)]
    mask=valid.reshape(valid.shape[0]//4,4,48,4).all(axis=(1,3))
    keep=np.r_[(mask[1:]&mask[:-1]).ravel(),(mask[:,1:]&mask[:,:-1]).ravel()]
    change=np.abs(g[0]-g[1])[keep].sum()/max(np.maximum(*g)[keep].sum(),1e-9)
    exact=np.concatenate([(np.diff(a,axis=i)!=0).ravel() for i in (0,1)])
    other=np.concatenate([(np.diff(b,axis=i)!=0).ravel() for i in (0,1)])
    fg=np.r_[(valid[1:]&valid[:-1]).ravel(),(valid[:,1:]&valid[:,:-1]).ravel()]
    return dict(changedLabels=rnd((a[valid]!=b[valid]).mean()),paletteTV=rnd(.5*np.abs(ah-bh).sum()),
                coarseBoundaryChange=rnd(change),fineEdgeFlip=rnd((exact[fg]!=other[fg]).mean()))
def ridge(luma):
    # Sunset only. Strongest downward light-to-dark transition, excluding outer trees.
    u=np.lib.stride_tricks.sliding_window_view(luma,(5,5)).mean((-1,-2))
    w=u[18:58,14:-14]-u[23:63,14:-14]
    h=w.argmax(0)+23
    return dict(medianY=rnd(np.median(h)),medianDrop=rnd(np.median(w.max(0))),
        jumpRate=rnd((np.abs(np.diff(h))>5).mean()),lightLevel=rnd(luma[:20].mean()))
def meanrows(rows):return {k:rnd(np.mean([r[k] for r in rows])) for k in rows[0]}
def run(key,probes,held):
    if not re.fullmatch('[a-zA-Z0-9_-]+',key):raise ValueError(key)
    folder=V/key
    r=load(folder/'run.json');q=r['prompts']['robot']
    assert digest(V/'panel.json')==r['panel'] and digest(folder/'robot.npz')==q['archive']
    assert q['meaning']['setting']=='mountains' and q['meaning']['light']=='sunset'
    with np.load(folder/'robot.npz') as pack:
        x={k:pack[k] for k in ('emptyWorld','counterfactual','pixels','alpha','palette')}
    loc=np.array([u['worldRow'] for u in q['controls']])
    ids,first=np.unique(loc,return_index=True)
    groups=[np.flatnonzero(loc==a) for a in ids]
    out=dict(input=q['archive'],panel=r['panel'],render=r['render'],rows=ids.tolist(),
             seeds=[i.tolist() for i in groups],meaning=q['meaning'])
    p=x['pixels'];c=x['counterfactual'];b=x['emptyWorld']
    bg=(x['alpha']<32)&(p==c)
    valid=tiles(bg).all(axis=(-2,-1))
    out.update(visiblePixelFraction=rnd(bg[:,:H].mean()),visibleTileFraction=rnd(valid.mean()),
         uniqueFixedNoiseWorlds=len(np.unique(b.reshape(len(b),-1),axis=0)))
    luma=x['palette']@np.array([.2126,.7152,.0722])
    out['sunsetRidge']=[ridge(luma[t]) for t in b[first]]
    for k,probe in probes.items():
        a=scores(probe(b[first]))
        vis=scores(probe(p),valid)
        assert np.allclose(vis,scores(probe(c),valid))
        data=dict(fixedNoiseWorlds=[tab(t[None]) for t in a],
            composedVisible=tab(vis),visibleByWorld=[tab(vis[g]) for g in groups],
            isolatedMatchedTapes=tab(scores(probe(c))))
        f,y=held[k]
        test=np.einsum('nhwc,mhw->mnc',f,valid,optimize=True)
        data['referenceMaskedSameWay']=metrics(test.reshape(-1,4),np.tile(y,len(valid)))
        out[k]=data
    from itertools import combinations
    contrasts=list(combinations(first,2))
    out['worldDifferences']={}
    for name,a,z in [('upperSky',0,20),('ridgeZone',20,H),('pavement',108,128)]:
        raw=[variety(b[i,a:z],b[j,a:z]) for i,j in contrasts]
        noise=[variety(b[i,a:z],c[i,a:z]) for i in range(len(b))]
        pairs=[(i,j) for i,j in combinations(range(16),2) if loc[i]!=loc[j] and
            q['controls'][i]['actorRow']==q['controls'][j]['actorRow']]
        actual=[variety(p[i,a:z],p[j,a:z],bg[i,a:z]&bg[j,a:z]) for i,j in pairs]
        out['worldDifferences'][name]=dict(isolatedMatchedNoise=meanrows(raw) if raw else None,
            noiseAtSameWorld=meanrows(noise),sameActorVisible=meanrows(actual) if actual else None,
            matchedActorPairs=len(pairs))
    print(key,out['fine']['composedVisible'],out['coarse']['composedVisible'],
          [t['medianDrop'] for t in out['sunsetRidge']])
    return out

def main(names):
    (x,y),held,hashes=references()
    probes={'fine':fit(x,y,describe),'coarse':fit(x,y,coarse)}
    data=dict(referenceSHA256=hashes,train=len(y),classes=PLACES,validation={})
    control={}
    for k,probe in probes.items():
        ref={g:metrics(scores(probe(u)),t) for g,(u,t) in held.items()}
        a,t=held['varworldProfile']
        assert np.allclose(probe(a),probe(15-a))
        assert np.allclose(probe(a),probe(np.where((np.arange(128)>=72)[None,:,None],0,a)))
        ref.update(mirror=metrics(scores(probe(a[:,:,::-1])),t),
            rowSorted=metrics(scores(probe(np.sort(a,axis=2))),t),
            rowShuffled=metrics(scores(probe(np.random.default_rng(6502).permuted(a,axis=2))),t))
        data['validation'][k]=ref
        control[k]=(np.concatenate([probe(u) for u,t in held.values()]),np.concatenate([t for _,t in held.values()]))
    data['runs']={name:run(name,probes,control) for name in names}
    from PIL import Image
    allrows=[]
    for name in names:
        with np.load(V/name/'robot.npz') as d:
            first=[g[0] for g in data['runs'][name]['seeds']]
            indices=[first[0],first[-1]]
            panel=np.hstack([d[k][i] for i in indices for k in ('emptyWorld','pixels')])
            allrows.append(d['palette'][panel])
    Image.fromarray(np.vstack(allrows)).resize((1536,256*len(names)),Image.Resampling.NEAREST).save(HERE/'survey.png')
    (HERE/'results.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')
if __name__=='__main__':
    main(sys.argv[1:] or ['unified','varsize10','varnarrow10','varstrong10'])

