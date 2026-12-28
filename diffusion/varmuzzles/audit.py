"""Evaluate the authored geometry, eye contours, actual contact ownership and split integrity."""
from pathlib import Path
from collections import Counter,defaultdict
import hashlib,itertools,json,os,sys
for k in ['OPENBLAS','NUMEXPR','MKL','OMP']:os.environ[k+'_NUM_THREADS']='1'
import numpy as np
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent))
import varmuzzles as z
import varfur as f
from varmotion import contacts as motion
from varmotor import contacts as motor

def digest(b):return hashlib.sha256(b).hexdigest()
def meta():
    files=['legacyteacher/approved.jsonl','legacyteacher/provenance.jsonl','latent/detail/vardata/nouns/lexicon.json']
    sources={}
    for k in files:
        b=(root.parent/k).read_bytes()
        sources[k]=digest(b.replace(b'\r\n',b'\n'))
        rows=list(map(json.loads,b.splitlines())) if k.endswith('.jsonl') else json.loads(b)
        for g in z.PLAN['groups']:
            r=rows[g['legacyId']]
            assert r['name']==g['noun'] and r['sourceId']==g['sourceId']
    return sources

def summary(vals):
    return {'min':round(float(np.min(vals)),5),'max':round(float(np.max(vals)),5),'median':round(float(np.median(vals)),5),'mean':round(float(np.mean(vals)),5)}

def portrait(sleep):
    rows,x,labels=z.load(None,sleeping=sleep,parts=True)
    used=set()
    diversity=[];shape=[]
    eye_area=[];low=[]
    for r,a,b in zip(rows,x,labels):
        assert r['source'] not in used;used.add(r['source'])
        assert r['face']==r['anchors']['face']==[48,24] and r['neck']==r['anchors']['neck']==[48,33]
        assert (a[66:69,96]!=16).all()
        assert all((c==16).all() for c in (a[0],a[-1],a[:,0],a[:,-1]))
        assert r['headSHA']==digest(a.tobytes()) and r['partSHA']==digest(b.tobytes())
        assert (a<=16).all() and np.array_equal(a==16,b==0)
        assert r['furDesign'] in f.TRAIN_DESIGNS and r['furColor'] in f.COLORS
        assert r['split']==('train' if r['layout']<3 else 'test_design')
        assert z.FACE_IDS[r['noun']]==r['legacyId']
        pupil=b==z.PARTS['eye']
        for side,sign in [('farEye',-1),('nearEye',1)]:
            u,v=r['anchors'][side]
            assert v==24 and pupil[round(v*2),round(u*2)]
            eye=pupil&((np.arange(192)-93)*sign>0)[None,:]
            eye_area.append(eye.sum())
            low.append(int((eye.reshape(64,2,96,2).sum((1,3))>=2).sum()))
            assert low[-1]>0
        probs=np.eye(17,dtype='f4')[a]
        for facing in ('left','right'):
            assert np.array_equal(z.place(probs,35,17,facing).argmax(-1),z.place(a,35,17,facing))
        assert np.array_equal(z.place(a,48,24),a)
        assert np.array_equal(z.place(a,47,24,'right'),a[:,::-1])
    assert len({(a!=16).tobytes() for a in x})==len(set(a.tobytes() for a in x))==56
    for start in range(0,56,4):
        for a,b in itertools.combinations(x[start:start+4],2):
            union=((a!=16)|(b!=16)).sum()
            diversity.append((a!=b).sum()/union)
            shape.append(((a!=16)^(b!=16)).sum()/union)
    train={r['id'] for r in z.load('train',sleeping=sleep)[0]}
    test={r['id'] for r in z.load('test_design',sleeping=sleep)[0]}
    assert len(train)==42 and len(test)==14 and not train&test
    return dict(sleeping=sleep,count=len(rows),uniqueModes=len(set(a.tobytes() for a in x)),uniqueMasks=len(set((a!=16).tobytes() for a in x)),
        pairCount=len(shape),maskJaccardDistance=summary(shape),changedInUnion=summary(diversity),
        eyeLabelArea=summary(eye_area),eyeCellsWithTwoSamples96=summary(low))

def joined():
    ds=f.load(verify=True)
    assert np.array_equal(z.PALETTE,f.PALETTE)
    groups=defaultdict(list)
    for q in ds.rows:groups[q['design'],q['color']].append(q)
    remap={k:np.array([k.IDS.get(name,127) for name in f.PARTS],'u1') for k in (motion,motor)}
    progress=Counter();areas=defaultdict(list);miss=defaultdict(list);tests=Counter()
    for sleeping in [False,True]:
        rows,heads,parts=z.load(None,parts=True,sleeping=sleeping)
        for r,h,p in zip(rows,heads,parts):
            compatible=groups[r['furDesign'],r['furColor']]
            assert len(compatible)==70
            for q in compatible:
                a=q['action'];i=q['id'];x,y=q['face'];key=[r['noun'],r['id'],a,q['gesture']]
                canonical=(a=='sleeping')==sleeping
                lower=ds.backParts[i];upper=ds.frontParts[i]
                solid=z.place(h,x,y)!=16
                painted=z.place(p,x,y)
                eyes=painted==z.PARTS['eye']
                face=(f.ROLES[lower]==1)|(f.ROLES[upper]==1)
                rect=np.s_[2*y+12:2*y+22,2*x-7:2*x+8]
                if not (solid[rect]&face[rect]).any():miss['neck'].append(key)
                if (solid.sum()!=(h!=16).sum() or solid[0].any() or solid[-1].any() or solid[:,0].any() or solid[:,-1].any()):miss['clip'].append(key)
                if (eyes&(upper!=0)).any():miss['eye'].append(key)
                progress['aligned']+=1
                if not canonical:continue
                progress['natural']+=1
                areas[a].append((solid&(upper==0)).sum()/solid.sum())
                if a not in ('cycling','riding','driving'):continue
                seg=np.where(upper!=0,upper,np.where(solid,0,lower))
                module=motion if a=='cycling' else motor
                for k,val in module.contact(remap[module][seg],q).items():
                    if k not in ('nearBar','farBar','nearGrip','farGrip','nearPedal','farPedal','footpeg','door','saddle','wheelHub'):continue
                    tests[a+'/'+k]+=1
                    if not val:miss[a+'/'+k].append(key)
    return dict(furSelection=ds.manifest['selection'],placements=progress,contactChecks=tests,visible={k:summary(v) for k,v in areas.items()},
        failures={k:dict(n=len(v),examples=v[:10]) for k,v in miss.items()})

if __name__=='__main__':
    report=dict(metadata=meta(),awake=portrait(False),sleep=portrait(True),composites=joined(),selection=z.verify()['selection'])
    print('Visible checks',report['composites']['placements'],'contacts',sum(report['composites']['contactChecks'].values()))
    print('Issues',report['composites']['failures'])
    dst=root/'audit.json';content=(json.dumps(report,indent=2,sort_keys=True)+'\n').encode()
    if dst.exists():assert dst.read_bytes()==content
    else:dst.write_bytes(content)
