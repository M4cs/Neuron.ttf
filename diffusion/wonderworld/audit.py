"""Independent CPU replay checks on both completed scene corpora."""
import os,sys,json
from itertools import combinations
from collections import Counter
from hashlib import sha256
from pathlib import Path
for key in ('OPENBLAS','MKL','OMP','NUMEXPR'):os.environ[key+'_NUM_THREADS']='1'
import numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import wonderworld as w

def near(x,rows):
    # Disjoint fingerprints, followed by full verification. 96 labels per group.
    n=len(x);pixels=x[0].size;ng=pixels//96;limit=(pixels-1)//100
    rng=np.random.default_rng(715487)
    perm=rng.permutation(pixels)
    weights=rng.bit_generator.random_raw(12)|np.uint64(1)
    sig=np.empty((ng,n),'u8')
    for j in range(0,n,64):
        v=x[j:j+64].reshape(-1,pixels)
        a=np.take(v,perm,axis=1).view('<u8').reshape(-1,ng,12)
        sig[:,j:j+64]=(a@weights).T
    pairs=[]
    for col in sig:
        idx=np.argsort(col).astype('i8')
        v=col[idx]
        for d in range(1,n):
            hit=np.flatnonzero(v[d:]==v[:-d])
            if not len(hit):break
            a,b=idx[hit],idx[hit+d]
            pairs.append(np.minimum(a,b)*n+np.maximum(a,b))
    result=dict(pairs=n*(n-1)//2,limit=limit,groups=ng,required=ng-limit,candidates=0,
        underOnePercent=0,crossSplit=0,examples=[])
    if pairs:
        keys,count=np.unique(np.concatenate(pairs),return_counts=True)
        for code in keys[count>=ng-limit]:
            i,j=divmod(int(code),n)
            result['candidates']+=1
            d=int(np.count_nonzero(x[i]!=x[j]))
            if d<=limit:
                result['underOnePercent']+=1
                result['crossSplit']+=int(rows[i]['split']!=rows[j]['split'])
                if len(result['examples'])<10:result['examples'].append([i,j,d])
    return result

def classify(rows):
    counts=Counter()
    sources={};seedset=set()
    for i,t in enumerate(rows):
        assert i==t['id']
        u,k,v,p= t['world'],t['layout'],t['variant'],int(t['prop'])
        assert i==((((u*6+k)*3+t['tone'])*16+v)*2+p)
        assert t['split']==('train' if k<4 else 'calibration' if k==4 else 'test_design')
        assert t['setting']==w.SETTINGS[u] and t['light']==w.LIGHTS[u][t['tone']]
        assert t['object']==(w.PROPS[u] if p else 'none')
        assert t['design'] in w.DESIGNS[t['setting']][t['split']]
        assert sources.setdefault(t['source'],t['split'])==t['split']
        seedset.add(t['seed']);counts[t['split']]+=1
        if p:
            old=rows[i-1]
            assert all(old[q]==t[q] for q in ('seed','split','source','layout','world','tone','variant'))
    assert len(seedset)==672 and len(sources)==42
    return dict(sources=len(sources),seedGroups=len(seedset),splits=counts,designSplit=Counter(sources.values()))

def report(scale):
    rows,x=w.load(None,scale)
    meta=classify(rows)
    assert x.shape==(4032,64*scale,96*scale) and x.max()==15
    hashes=[sha256(a).hexdigest() for a in x]
    assert hashes==[t['sha256'] for t in rows] and len(set(hashes))==len(x)
    meta['unique']=len(hashes)
    meta['duplicates']=near(x,rows)
    part,z,prop=w.layers(None,scale)
    assert part.max()<len(w.PLAN['parts']) and z.max()<=4 and not prop[::2].any()
    assert np.array_equal(prop.sum((1,2)),[t['overlayPixels'] for t in rows])
    for a in (x,z,part):
        for j in range(0,len(a),64):
            assert not ((a[j:j+64:2]!=a[j+1:j+64:2])&~prop[j+1:j+64:2]).any()
    delta=np.count_nonzero(x[::2]!=x[1::2],axis=(1,2))
    assert np.array_equal(delta,[t['changed'] for t in rows[1::2]]) and delta.min()>0
    meta['overlayPairs']=len(delta)
    meta['settings']={}
    for num,name in enumerate(w.SETTINGS):
        j=num*576;crop=slice(j,j+576)
        a=rows[j]
        left,top,right,floor=[int(round(v*scale/2)) for v in a['features']['safe']]
        support=[]
        for k in ('left','center','right'):
            px,py=[round(v*scale) for v in a['anchors'][k]]
            support.append(z[crop,py,px])
        occupied=(z[crop,top:floor,left:right]==4).mean((1,2))
        signals=np.stack(support)
        # Compare all 16 variant pairs at fixed class, design, light and optional-object state.
        yy=x[crop].reshape(6,3,16,2,-1)
        raw=np.concatenate([(yy[:,:,i]!=yy[:,:,k]).mean(-1).ravel() for i,k in combinations(range(16),2)])
        # Count coarse boundary changes in the same pairs. Adjacent tile histogram TV is label invariant.
        s=4*scale
        t=yy.reshape(-1,16,s,24,s).transpose(0,1,3,2,4).reshape(-1,s*s)
        h=np.bincount((t+16*np.arange(len(t),dtype='i4')[:,None]).ravel(),minlength=len(t)*16)
        h=h.reshape(-1,16,24,16).astype('i2')
        g=np.concatenate([np.abs(np.diff(h,axis=v)).sum(-1).reshape(len(h),-1) for v in (1,2)],axis=1)
        g=g.reshape(6,3,16,2,-1)
        geom=np.concatenate([(np.abs(g[:,:,i]-g[:,:,k]).sum(-1)/np.maximum(1,np.maximum(g[:,:,i],g[:,:,k]).sum(-1))).ravel()
                           for i,k in combinations(range(16),2)])
        d=delta[j//2:j//2+288]
        meta['settings'][name]=dict(sourceLayouts=6,rows=576,propPixelRange=[int(d.min()),int(d.max())],
              pairedVariantComparisons=len(raw),meanChanged=round(float(raw.mean()),4),
              meanCoarseBoundaryChange=round(float(geom.mean()),4),
              worstForegroundFractionInSuggestedZone=round(float(occupied.max()),4),
              foregroundAtAnchors=int((signals==4).sum()),supportAtAnchors=int((signals==3).sum()),anchorQueries=signals.size)
    # Guard against occasional decorative leaves or raindrops at the nominal support.
    centers=(.5+np.asarray([[q['anchors'][k] for k in ('left','center','right')] for q in rows])).astype('i4')
    valid={}
    for dy in range(-3,4):
        for dx in range(-3,4):
            local=z[np.arange(len(rows))[:,None],(centers[...,1]+dy)*scale,(centers[...,0]+dx)*scale]
            valid[dx,dy]=(local==3)|(np.arange(len(rows))[:,None]<576)
    return rows,x,meta,valid

if __name__=='__main__':
    assert np.array_equal(w.PALETTE,np.array([[23,20,38],[56,50,81],[116,73,151],[187,131,217],[119,56,70],[222,87,72],[255,150,84],[255,210,119],[255,241,201],[23,75,99],[37,138,150],[99,206,191],[182,231,219],[82,132,78],[178,207,95],[250,148,171]]))
    m={}
    a,x,m['192'],h=report(2)
    b,y,m['96'],l=report(1)
    assert all(all(u[k]==v[k] for k in ('id','source','split','variant','seed','prop','setting','design','tone','anchors')) for u,v in zip(a,b))
    adjustment={}
    for i,j in zip(*np.where(~(h[0,0]&l[0,0]))):
        target=('left','center','right')[j]
        x0,y0=(int(t+.5) for t in a[i]['anchors'][target])
        nearest=sorted([(dx*dx+dy*dy,abs(dy),dx,dy) for dx,dy in h if h[dx,dy][i,j] and l[dx,dy][i,j]])
        assert nearest
        _,_,dx,dy=nearest[0]
        adjustment.setdefault(str(i),{})[target]=[x0+dx,y0+dy]
    (HERE/'support.json').write_text(json.dumps(adjustment,separators=(',',':'))+'\n',encoding='utf8')
    m['pairedSupport']=dict(groundAnchors=(len(a)-576)*3,rowsAdjusted=len(adjustment),anchorsAdjusted=sum(map(len,adjustment.values())))
    m['pairedRows']=len(a)
    m['lowVsEvenPixelDecimation']=round(float(np.mean(x[:,::2,::2]!=y)),5)
    (HERE/'audit.json').write_text(json.dumps(m,indent=2)+'\n',encoding='utf8')
    for name,r in m.items():
        print(name,r['duplicates'] if name in ('192','96') else r)
    for sub,t in m['192']['settings'].items():print(sub,t)

