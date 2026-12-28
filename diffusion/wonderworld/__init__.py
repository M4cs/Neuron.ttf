"""Read-only, split-first access to the original Wonderworld training corpus."""
from pathlib import Path
from hashlib import sha256
import json,zlib
import numpy as np

ROOT=Path(__file__).resolve().parent
PLAN=json.loads((ROOT/'plan.json').read_bytes())
PALETTE=np.asarray(PLAN['palette'],dtype='u1')
SETTINGS=[r['name'] for r in PLAN['groups']]
PROPS=[r['prop'] for r in PLAN['groups']]
LIGHTS=[r['lights'] for r in PLAN['groups']]
SPLITS=('train','calibration','test_design')
DESIGNS={w['name']:{k:[q['name'] for q in w['layouts'] if q['split']==k] for k in SPLITS} for w in PLAN['groups']}

def folder(scale=2):
    if scale not in (1,2):raise ValueError('Native scales are 1 (96) and 2 (192)')
    return ROOT/('out2x' if scale==2 else 'out')
def digest(p):
    h=sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):h.update(b)
    return h.hexdigest()
def manifest(scale=2):
    path=folder(scale)/'manifest.json'
    if not path.is_file():raise FileNotFoundError('Build the local source corpus with node build.mjs')
    m=json.loads(path.read_bytes())
    if m['selection']!=PLAN['selection'] or m['shape']!=[4032,64*scale,96*scale] or m['palette']!=PLAN['palette']:
        raise ValueError('Wonderworld plan mismatch')
    return m
def verify(scale=2):
    m=manifest(scale);root=folder(scale)
    for name,h in m['hashes'].items():
        if digest(root/name)!=h:raise ValueError('Checksum mismatch for '+name)
    for name,h in m['source'].items():
        if sha256((ROOT/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest()!=h:
            raise ValueError('Source mismatch for '+name)
    return m
def _rows(split,scale):
    if split is not None and split not in SPLITS:raise ValueError(split)
    m=manifest(scale);root=folder(scale)
    tags=[]
    with (root/'rows.jsonl').open('rb') as f:
        for i,b in enumerate(f):
            r=json.loads(b)
            entry=PLAN['groups'][r['world']]['layouts'][r['layout']]
            if r['id']!=i or r['split']!=entry['split'] or r['source']!=entry['source']:raise ValueError('Design split mismatch')
            if split is None or r['split']==split:tags.append(r)
    if len(tags)!=(m['shape'][0] if split is None else m['split'][split]):raise ValueError('Wrong row count')
    return tags
def load(split='train',scale=2,*,verify_files=True):
    """Return (metadata, uint8[n, H, W]). IDs refer to the full source order."""
    if verify_files:verify(scale)
    tags=_rows(split,scale)
    x=np.memmap(folder(scale)/'scenes.u8',dtype='u1',mode='r').reshape(-1,64*scale,96*scale)
    return tags,x if split is None else x[[q['id'] for q in tags]]
def layers(split='train',scale=2):
    """Return (parts, depth, prop visible) in the same order as load()."""
    tags=_rows(split,scale)
    h,w=64*scale,96*scale
    p=np.empty((len(tags),h,w),'u1');d=np.empty_like(p);v=np.empty(p.shape,bool)
    with (folder(scale)/'layers.z').open('rb') as f:
        for j,r in enumerate(tags):
            f.seek(r['layerOffset'])
            x=np.frombuffer(zlib.decompress(f.read(r['layerBytes'])),dtype='<u2').reshape(h,w)
            p[j]=x&63;d[j]=(x>>6)&7;v[j]=(x&512)>0
    return p,d,v

def support(row,scale=1):
    """Closest joint 96/192 supports on the requested raster, 96-unit by default."""
    if not hasattr(support,'_adjustments'):
        path=ROOT/'support.json'
        if not path.exists():raise FileNotFoundError('Run python -B audit.py to verify support coordinates')
        support._adjustments=json.loads(path.read_bytes())
    if scale not in (1,2):raise ValueError(scale)
    values={**row['anchors'],**support._adjustments.get(str(row['id']),{})}
    return {name:[int(v+.5)*scale for v in point] for name,point in values.items()}

