"""Shared constants and split-safe loading. Training reads controls only."""
import os
os.environ['OPENBLAS_NUM_THREADS']='2'
os.environ['MKL_NUM_THREADS']='2'
import sys,json,hashlib
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
LAT=ROOT.parent/'latent';FIELD=LAT/'detail/cast-model';WIDE=LAT/'detail/wide'
EV=ROOT.parent/'casteval';ART=ROOT.parent/'caststudy'
sys.path.insert(0,str(LAT))
def read(p):return json.loads(p.read_bytes())
def save(p,v):p.write_bytes((json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode())
def rows(p):return [json.loads(s) for s in p.read_text(encoding='utf8').splitlines()]
def store_rows(p,r):p.write_bytes((''.join(json.dumps(x,sort_keys=True)+'\n' for x in r)).encode())
def sha(p):
    with p.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
M=read(FIELD/'settings.json')
PLAN=read(ART/'plan.json')
CASES=read(EV/'protocol.json')['cases']
PARTS=['hip','eye','nearGrip','farGrip','nearFoot','farFoot','item0','item1','neck']
COMMANDS=['posture','bounce','reach','neckX','neckY','gesture','steering','keySpan']
DYNAMIC=[1,2,3,4,5,8]
LIMBS=[2,3,4,5,8]
DIGITS=10
COL=M['columns'];VOC=M['vocab']
def encode(q):
    return np.array([[VOC[k].index(r[k]) for k in COL] for r in q],dtype='int64')
def name(t):
    return [{k:VOC[k][int(v)] for k,v in zip(COL,r)} for r in t]
def column(t,k):
    return np.array(VOC[k])[t[:,COL.index(k)]]
def only_train():
    p=FIELD/'controls.npz'
    assert M['controls']==sha(p)
    assert M['selection']==read(ART/'out/manifest.json')['hashes']['rows.jsonl']
    with np.load(p) as f:
        tags=f['tags'].astype('int64'); pts=f['pts'].astype(float);ids=f['ids']
        coeffs=(f['w'],f['z'])
    assert len(ids)==15840 and len(np.unique(ids))==15840
    # Rebuild row ID membership solely from the split declared before rendering.
    ids_expected=[]
    n=0
    for actor,spec in PLAN['actors'].items():
        for design in spec['train']+spec['test']:
            for action in PLAN['actions']:
                for _ in range(16):
                    for variant in range(12):
                        if design in spec['train'] and action!=PLAN['held'][actor] and variant!=11:
                            ids_expected.append(n)
                        n+=1
    assert np.array_equal(ids,np.asarray(ids_expected))
    for a,b,d in zip(column(tags,'actor'),column(tags,'action'),column(tags,'design')):
        assert PLAN['held'][a]!=b and d in PLAN['actors'][a]['train']
    assert pts.shape==(15840,9,2)
    return tags,pts,ids,coeffs
def wide_pose(tags,w,z):
    # Match latent/castdata.cast_pose without importing the training stack.
    def concat(keys):
        return np.column_stack([np.ones(len(tags)),*[np.eye(len(VOC[k]))[tags[:,COL.index(k)]] for k in keys]])
    face=concat(['design','action','pose','posture','bounce','neckX','neckY'])@w
    coords=np.einsum('na,nab->nb',concat(COMMANDS),z[tags[:,COL.index('action')]]).reshape(-1,9,2)
    coords[:,1]=face.reshape(-1,9,2)[:,1]
    return np.rint(coords).astype('int16')
def hardware():
    import torch
    torch.set_num_threads(2)
    torch.backends.cuda.matmul.allow_tf32=False;torch.backends.cudnn.allow_tf32=False
    if not torch.cuda.is_available():return 'cpu'
    torch.cuda.set_per_process_memory_fraction(min(.18,4.5*1024**3/torch.cuda.get_device_properties(0).total_memory))
    return 'cuda'
