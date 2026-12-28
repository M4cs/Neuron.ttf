"""Exhaustive duplicate checks and structural diagnostics. CPU only."""
import os,sys
for k in ('OPENBLAS','MKL','OMP','NUMEXPR'):os.environ[k+'_NUM_THREADS']='1'
import json,hashlib
from pathlib import Path
from collections import Counter
import numpy as np
import PIL
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import varweather as vw

def sha(b):return hashlib.sha256(b).hexdigest()
def seal(name,report):
    p=ROOT/name
    b=(json.dumps(report,indent=2,sort_keys=True)+'\n').encode()
    if p.is_file():
        assert json.loads(p.read_bytes())==report,name+' changed'
    else:p.write_bytes(b)

def edge_masks(x):
    # A pair of bits per site, one for each possible edge direction.
    dx=np.zeros_like(x,bool);dy=dx.copy()
    dx[:,:,1:]=x[:,:,1:]!=x[:,:,:-1]
    dy[:,1:,:]=x[:,1:,:]!=x[:,:-1,:]
    return np.packbits(np.stack([dx,dy],axis=1).reshape(len(x),-1),axis=-1)

def pair_report(indices,distances):
    d=distances[indices]
    i=int(np.argmin(d))
    return dict(pairs=len(d),min=round(float(d[i]),7),mean=round(float(d.mean()),7),
                median=round(float(np.median(d)),7),closest=[int(z[i]) for z in indices])

def main():
    m=vw.verify()
    rows,x=vw.load(None)
    assert len(rows)==384 and x.dtype==np.uint8 and x.min()==0 and x.max()==15
    assert len({r['sha256'] for r in rows})==384
    assert np.array_equal(vw.PALETTE,np.asarray(m['palette'],dtype='u1'))
    for r,image in zip(rows,x):
        assert sha(image.tobytes())==r['sha256']
        assert r['light']==vw.LIGHTS[r['world']][r['tone']]
        assert r['design'] in vw.DESIGNS[r['setting']][r['split']]
        assert not r['prop'] and r['object']=='none'
        assert r['features']['floorOnly'] and r['features']['contactY']==104
        for px,py in vw.support(r,scale=2).values():
            assert 64<=px-2<=px+2<129 and 102<=py-2<=py+2<107
    seeds=Counter(r['seed'] for r in rows)
    assert len(seeds)==192 and set(seeds.values())=={2}
    assert len({(r['world'],r['layout'],r['tone'],r['variant']) for r in rows})==384
    splitsets=[]
    for split in vw.SPLITS:
        tags,imgs=vw.load(split)
        assert np.array_equal(imgs,x[[r['id'] for r in tags]])
        splitsets.append([{r[q] for r in tags} for q in ('source','seed','sha256')])
    assert all(not (a & b) for a,b in zip(*splitsets))
    edges=edge_masks(x)
    n=len(x)
    count=np.array([k.bit_count() for k in range(256)],np.uint8)
    def ones(a):
        b=np.bitwise_count(a) if hasattr(np,'bitwise_count') else count[a]
        return b.sum(-1,dtype=np.int32)
    sizes=ones(edges)
    labels=np.zeros((n,n),'i4')
    edge=np.zeros((n,n),'f8')
    for i in range(n-1):
        labels[i,i+1:]=(x[i+1:]!=x[i]).sum((1,2),dtype=np.int32)
        overlap=ones(np.bitwise_and(edges[i+1:],edges[i]))
        edge[i,i+1:]=1-overlap/(sizes[i+1:]+sizes[i]-overlap)
    distance=labels/(128*192)
    def same(k):
        v=np.array([r[k] for r in rows])
        return v[None,:]==v[:,None]
    masks={
        'all':np.ones_like(labels,bool),
        'crossSplit':~same('split'),
        'withinSettingCrossSplit':same('setting')&~same('split'),
        'withinSettingDifferentLayout':same('setting')&~same('source'),
        'pairedLight':same('seed'),
        'withinLayoutSameLight':same('source')&same('tone'),
        'withinSettingDifferentSeed':same('setting')&~same('seed')
    }
    def analyze(mask):
        i=np.where(np.triu(mask,1))
        return dict(labels=pair_report(i,distance),edges=pair_report(i,edge),
                    belowOnePercent=int((labels[i]*100<128*192).sum()))
    summaries={k:analyze(v) for k,v in masks.items()}
    assert summaries['all']['labels']['pairs']==73536
    assert summaries['all']['belowOnePercent']==0
    details={}
    for world,name in enumerate(vw.SETTINGS):
        use=np.array([r['world']==world for r in rows])
        v=use[:,None]&use[None,:]
        details[name]={k:analyze(v&masks[k]) for k in ['pairedLight','withinLayoutSameLight','withinSettingCrossSplit']}
    report=dict(rows=len(rows),distinctSeeds=len(seeds),layoutCounts=dict(train=18,test_design=6),
                source=sha((vw.OUT/'manifest.json').read_bytes()),split=m['split'],summaries=summaries,
                settings=details,contactStrip=dict(bbox=[64,102,129,107],frames=384,anchors=1152),
                channelCounts=np.bincount(x.reshape(-1),minlength=16).tolist())
    seal('audit.json',report)
    seal('freeze.json',m)
    print('Checked all 73,536 pairs for under 1% label changes. Count',summaries['all']['belowOnePercent'])
    for k,v in summaries.items():print(k,v['labels']['pairs'],v['labels']['min'],v['edges']['min'])
    print('Environment',sys.version.split()[0],np.__version__,PIL.__version__)
if __name__=='__main__':main()
