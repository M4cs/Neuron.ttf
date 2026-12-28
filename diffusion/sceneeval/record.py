"""Split-first indexing. No test examples or signatures enter either reader."""
from pathlib import Path
import os
os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
os.environ['OPENBLAS_NUM_THREADS']='2'
os.environ['MKL_NUM_THREADS']='2'
import json,hashlib
import numpy as np
ROOT=Path(__file__).resolve().parent
ART=ROOT.parent/'scenestudy'
LAT=ROOT.parent/'latent'
def read(p):return json.loads(p.read_bytes())
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,d):p.write_bytes((json.dumps(d,indent=2,sort_keys=True,allow_nan=False)+'\n').encode())
def rows(path):return [json.loads(q) for q in path.read_text(encoding='utf8').splitlines()]
PLAN=read(ART/'plan.json')
FREEZE=read(ART/'freeze.json')
assert FREEZE['selection']=='76b6a82255333c0864ccb61d457e8afe842bffe856bb139389fad370ce9af1db'
PARTS=['eye','hip','nearGrip','farGrip','nearFoot','farFoot','neck','nearElbow','farElbow','item0','item1']
FIELDS=['actor','design','color','action','pose','facing','gesture','object','bodyPaint','setting','light','view']
SEEDS=[5981,7127,8873]
ROLES=np.array([0,1,2,3,1,1,2,1],dtype='uint8')
REDUCE=np.array(FREEZE['roles'],dtype='uint8')
for j,keys in enumerate([['hand'],['foot'],['rod','controls'],['eye']]):
    for k in keys:REDUCE[PLAN['parts'].index(k)]=4+j
assert np.array_equal(ROLES[REDUCE],np.asarray(FREEZE['roles']))
def ids(split):
    assert split in ('train','calibration')
    selected=[]
    for i,g in enumerate(FREEZE['groups']):
        if g['split']!='train':continue
        assert g['design'] in PLAN['actors'][g['actor']]['train']
        assert g['action']!=PLAN['held'][g['actor']]
        for k in range(108):
            if (k%9==8)==(split=='calibration'):selected.append(i*108+k)
    assert len(selected)==PLAN['expected'][split]
    return np.array(selected)
def folder(s):
    assert s in (1,2)
    return ART/('out' if s==1 else 'out2x')
def records(split):
    index=ids(split)
    allowed=set(index.tolist())
    with (folder(1)/'rows.jsonl').open('rb') as f:
        rr=[json.loads(raw) for i,raw in enumerate(f) if i in allowed]
    assert len(rr)==len(index)
    for i,r in zip(index,rr):
        assert r['id']==i and r['split']==split
        assert r['design'] in PLAN['actors'][r['actor']]['train']
        assert r['action']!=PLAN['held'][r['actor']]
    return rr
def vocab(rr):
    return {k:sorted(set(r[k] for r in rr)) for k in FIELDS}
def arrays(s,split,labels=None):
    index=ids(split); rr=records(split)
    def gather(kind):
        a=np.memmap(folder(s)/(kind+'.u8'),mode='r',dtype='u1',shape=(3888,64*s,96*s))
        return a[index]
    labels=labels or vocab(rr)
    target=np.asarray([[labels[k].index(r[k]) for k in FIELDS] for r in rr],dtype='int64')
    anchors=np.asarray([[r['anchors'][k] for k in PARTS[:-2]+PLAN['endpoints'][r['action']]] for r in rr],dtype='int64')
    return labels,[gather('scenes'),REDUCE[gather('parts')],target,anchors]
if __name__=='__main__':
    assert not np.intersect1d(ids('train'),ids('calibration')).size
    stats={split:hashlib.sha256(ids(split).astype('<u4').tobytes()).hexdigest() for split in ('train','calibration')}
    spec=dict(source=FREEZE['selection'],allowed=stats,fields=FIELDS,vocab=vocab(records('train')),anchors=PARTS,
         source_part_to_category=REDUCE.tolist(),category_to_role=ROLES.tolist(),seeds=SEEDS)
    if (ROOT/'protocol.json').exists():assert read(ROOT/'protocol.json')==spec
    else:save(ROOT/'protocol.json',spec)
    print(stats)
