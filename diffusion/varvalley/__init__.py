"""Split-first, read-only access to the Varvalley 192 x 128 source set."""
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
    if not src.is_file():raise FileNotFoundError('Run node build.mjs inside varvalley first.')
    m=json.loads(src.read_bytes())
    if m['shape']!=[128,128,192] or m['palette']!=PLAN['palette'] or m['split']!={'train':96,'test_design':32}:
        raise ValueError('Varvalley plan mismatch')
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
    if len(rows)!=(128 if split is None else m['split'][split]):raise ValueError('Row count mismatch')
    x=np.memmap(OUT/'scenes.u8',dtype='u1',mode='r').reshape(m['shape'])
    return rows,x if split is None else x[[r['id'] for r in rows]]

def support(row,scale=1):
    if scale not in (1,2):raise ValueError(scale)
    return {k:[a*scale,b*scale] for k,(a,b) in row['anchors'].items()}

def _read(row,key):
    idx=row['id'] if isinstance(row,dict) else row
    if idx not in range(128):raise ValueError('Use the global id from load()')
    return np.memmap(OUT/(key+'.u8'),mode='r',dtype='u1',shape=(128,128,192))[idx].copy()

def overlay(row,clipped=True):
    """Return the rainbow only. Index 16 is clear. Works with either member of a pair."""
    return _read(row,'overlay' if clipped else 'raw')

def depth(row):
    """0 sky, 1 far mountains, 2 close ridges, 3 water, 4 shore, 5 trees,
    6 architecture, 7 trail, 8 foreground. Independent of the arch."""
    return _read(row,'depth')

def bands(row):
    """Visible band labels 1..8, with 0 outside or on the rim."""
    return _read(row,'bands')

def apply_rainbow(base,row,sky=None):
    """By default use the matched source sky. For transfer supply the target sky mask."""
    base=np.asarray(base)
    if base.shape!=(128,192) or base.dtype!=np.uint8 or base.max()>15:raise ValueError('Expected an opaque 192 by 128 uint8 scene')
    if sky is None:sky=depth(row)==0
    sky=np.asarray(sky)
    if sky.dtype!=np.bool_ or sky.shape!=base.shape:raise ValueError('Expected a 128x192 boolean sky mask')
    extra=overlay(row,clipped=False)
    return np.where((extra!=16)&sky,extra,base)

def paired(split='train'):
    """Iterate (metadata for the rainbow, plain, rainbow) while preserving design membership."""
    rows,x=load(split)
    lookup={r['id']:i for i,r in enumerate(rows)}
    for r in rows:
        if r['rainbow']:yield r,x[lookup[r['pair']]],x[lookup[r['id']]]
