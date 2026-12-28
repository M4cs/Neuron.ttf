"""Read-only access to the Varbirds teachers and raster-free field positioning."""
from pathlib import Path
import json,hashlib
import numpy as np
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'out2x'
PLAN=json.loads((ROOT/'plan.json').read_bytes())
PALETTE=np.asarray(PLAN['palette'],dtype='u1')
TRANSPARENT=PLAN['clear']
RADIUS=PLAN['radius']
FACE=tuple(PLAN['face'])
NECK=tuple(PLAN['neck'])
BIRDS=tuple(g['noun'] for g in PLAN['groups'])
NOUNS=BIRDS
FACE_IDS={g['noun']:g['legacyId'] for g in PLAN['groups']}
SPLITS=('train','test_design')
DESIGNS={g['noun']:{s:[d['name'] for d in g['layouts'] if d['split']==s] for s in SPLITS} for g in PLAN['groups']}
PARTS={k:i for i,k in enumerate(('outline','head','beak','eye','neck','body','wing','tail','feet'))}

def verify():
    m=json.loads((OUT/'manifest.json').read_bytes())
    if m['shape']!=[48,128,192] or m['palette']!=PLAN['palette']:raise ValueError('Unexpected bird bank')
    for f,digest in m['hashes'].items():
        if hashlib.sha256((OUT/f).read_bytes()).hexdigest()!=digest:raise ValueError('Corrupt '+f)
    for f,digest in m['source'].items():
        if hashlib.sha256((ROOT/f).read_bytes().replace(b'\r\n',b'\n')).hexdigest()!=digest:
            raise ValueError('Changed source '+f)
    return m

def load(split='train',*,parts=False,verify_files=True):
    """Return rows, floating heads, full birds. Optional semantic layers come last."""
    if split is not None and split not in SPLITS:raise ValueError(split)
    if verify_files:verify()
    rows=[]
    for i,b in enumerate((OUT/'rows.jsonl').read_bytes().splitlines()):
        r=json.loads(b)
        bird=PLAN['groups'][i//4]
        design=bird['layouts'][i%4]
        if (r['id'],r['noun'],r['source'],r['split'])!=(i,bird['noun'],design['source'],design['split']):
            raise ValueError('Invalid bird row')
        if split is None or r['split']==split:rows.append(r)
    if len(rows)!={None:48,'train':36,'test_design':12}[split]:raise ValueError('Missing bird row')
    def take(k):
        x=np.memmap(OUT/(k+'.u8'),dtype='u1',mode='r',shape=(48,128,192))
        return x if split is None else x[[r['id'] for r in rows]]
    result=rows,take('heads'),take('bodies')
    return (*result,take('headParts'),take('bodyParts')) if parts else result

def place(field,x,y,facing='left'):
    """Translate the supplied field from (48,24) in 96-stage units. No teacher lookup.
    Accepts 128 x 192 labels or a normalized 128 x 192 x 17 field. Preserves dtype.
    Right-facing reflection is exact on the pixel grid, matching varmotion.
    """
    if facing not in ('left','right'):raise ValueError(facing)
    if hasattr(field,'detach'):field=field.detach().cpu().numpy()
    data=np.asarray(field)
    if data.shape not in ((128,192),(128,192,17)):raise ValueError('Expected 128 x 192 labels or 17 probabilities')
    if data.ndim==3 and (not np.isfinite(data).all() or data.min()<0 or np.max(np.abs(data.sum(-1)-1))>.005):
        raise ValueError('Expected normalized probabilities')
    if data.ndim==2 and (data.min()<0 or data.max()>16):raise ValueError('Expected palette indices 0 to 16')
    dx=round(2*((95-x if facing=='right' else x)-FACE[0]));dy=round(2*(y-FACE[1]))
    out=np.zeros_like(data)
    if data.ndim==2:out.fill(TRANSPARENT)
    else:out[...,TRANSPARENT]=1
    sy=max(0,-dy);sx=max(0,-dx);n=128-abs(dy);m=192-abs(dx)
    if n>0 and m>0:out[sy+dy:sy+dy+n,sx+dx:sx+dx+m]=data[sy:sy+n,sx:sx+m]
    return out if facing=='left' else out[:,::-1].copy()

def anchors(row,x,y,facing='left'):
    """Return 96-space stage landmarks of the translated profile."""
    if facing not in ('left','right'):raise ValueError(facing)
    s=-1 if facing=='right' else 1
    return {k:[x+s*(u-FACE[0]),y+v-FACE[1]] for k,(u,v) in row['anchors'].items()}
