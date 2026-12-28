"""Independent human profile alternatives for offline visual training."""
from pathlib import Path
import numpy as np
import hashlib,json
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'out'
PLAN=json.loads((ROOT/'plan.json').read_bytes())
DESIGNS=tuple(PLAN['designs'])
PALETTE=np.uint8(PLAN['palette'])
FACE=tuple(PLAN['face'])
MOUTH=tuple(PLAN['mouth'])
TRANSPARENT=16
def load(split='train',*,verify=True,pilot=False):
    if split in ('test_design','held'):split='test'
    if split not in ('train','test',None):raise ValueError(split)
    src=ROOT/'pilot' if pilot else OUT
    manifest=json.loads((src/'manifest.json').read_bytes())
    if verify:
        assert hashlib.sha256((ROOT/'plan.json').read_bytes()).hexdigest()==manifest['plan']
        for name,h in manifest['hashes'].items():
            if hashlib.sha256((src/name).read_bytes()).hexdigest()!=h:raise ValueError('Mismatched '+name)
    rows=[json.loads(v) for v in (src/'rows.jsonl').read_bytes().splitlines()]
    x=np.fromfile(src/'heads.u8',dtype='u1').reshape(manifest['shape'])
    ids=[r['id'] for r in rows if split is None or split==r['split']]
    assert all(r['id']==i and r['layout']==i and r['design']==DESIGNS[i] and i in PLAN['split'][r['split']] for i,r in enumerate(rows))
    return [rows[i] for i in ids],x[ids]
