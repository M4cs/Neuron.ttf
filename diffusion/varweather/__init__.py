"""Split-first, read-only access to the Varweather 192 x 128 source set."""
from pathlib import Path
from hashlib import sha256
import json
import numpy as np

ROOT=Path(__file__).resolve().parent
PLAN=json.loads((ROOT/'plan.json').read_bytes())
PALETTE=np.asarray(PLAN['palette'],dtype='u1')
SETTINGS=[r['name'] for r in PLAN['groups']]
PROPS=['none']*len(SETTINGS)
LIGHTS=[PLAN['lights'].copy() for _ in PLAN['groups']]
SPLITS=('train','test_design')
DESIGNS={g['name']:{s:[u['name'] for u in g['layouts'] if u['split']==s] for s in SPLITS} for g in PLAN['groups']}
OUT=ROOT/'out2x'

def folder(scale=2):
    if scale!=2:raise ValueError('This corpus is native 192 x 128 only')
    return OUT

def manifest(scale=2):
    src=folder(scale)/'manifest.json'
    if not src.is_file():raise FileNotFoundError('Run python -B build.py inside varweather first.')
    m=json.loads(src.read_bytes())
    if m['shape']!=[384,128,192] or m['palette']!=PLAN['palette'] or m['split']!={'train':288,'test_design':96}:
        raise ValueError('Varweather plan mismatch')
    return m

def verify(scale=2):
    m=manifest(scale)
    for f,h in m['hashes'].items():
        if sha256((OUT/f).read_bytes()).hexdigest()!=h:raise ValueError(f+' checksum mismatch')
    for f,h in m['source'].items():
        if sha256((ROOT/f).read_bytes().replace(b'\r\n',b'\n')).hexdigest()!=h:raise ValueError(f+' source mismatch')
    return m

def load(split='train',scale=2,*,verify_files=True):
    """Return metadata and aligned uint8 [N,128,192] images. IDs keep the full-source order."""
    if split is not None and split not in SPLITS:raise ValueError(split)
    m=verify(scale) if verify_files else manifest(scale)
    rows=[]
    for i,s in enumerate((OUT/'rows.jsonl').read_bytes().splitlines()):
        r=json.loads(s)
        g=PLAN['groups'][r['world']]
        l=g['layouts'][r['layout']]
        if (i,r['setting'],r['source'],r['split'],r['design'])!=(r['id'],g['name'],l['source'],l['split'],l['name']):
            raise ValueError('Unexpected layout or row order')
        if split is None or r['split']==split:rows.append(r)
    if len(rows)!=(384 if split is None else m['split'][split]):raise ValueError('Row count mismatch')
    x=np.memmap(OUT/'scenes.u8',dtype='u1',mode='r').reshape(m['shape'])
    return rows,x if split is None else x[[r['id'] for r in rows]]

def support(row,scale=1):
    if scale not in (1,2):raise ValueError(scale)
    return {k:[a*scale,b*scale] for k,(a,b) in row['anchors'].items()}
