"""Offline composition sources. Arrays are native uint8 128-high by 192-wide."""
import json,hashlib
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'out2x'
PLAN=json.loads((ROOT/'plan.json').read_bytes())
ACTIONS=tuple(PLAN['settingsByGesture'])
NOUNS=tuple(PLAN['reservations'])
HELD=frozenset(PLAN['reservations'].items())
SPLITS=('train','test_transfer')
SETTINGS=tuple(PLAN['settings'])
def sha(path):
    with path.open('rb') as fp:
        h=hashlib.sha256()
        for part in iter(lambda:fp.read(1<<20),b''):h.update(part)
    return h.hexdigest()
def manifest():
    return json.loads((OUT/'manifest.json').read_bytes())
def load(split='train',*,verify=True):
    """Return local-list-indexed records and matching read-only memory map.
    Each record's id is the permanent global index in the original array."""
    if split is not None and split not in SPLITS:raise ValueError(split)
    m=manifest()
    if verify:
        if m['plan']!=hashlib.sha256((ROOT/'plan.json').read_bytes().replace(b'\r\n',b'\n')).hexdigest():raise ValueError('Plan changed')
        for name,digest in m['hashes'].items():
            if sha(OUT/name)!=digest:raise ValueError('Corrupt '+name)
    shape=tuple(m['shape'])
    x=np.memmap(OUT/'scenes.u8',mode='r',dtype='u1',shape=shape)
    assert shape[1:]==(128,192)
    a,b=(0,len(x)) if split is None else m['ranges'][split]
    rows=[]
    for i,line in enumerate((OUT/'rows.jsonl').read_bytes().splitlines()):
        if i<a or i>=b:continue
        r=json.loads(line)
        expected='test_transfer' if (r['noun'],r['action']) in HELD else 'train'
        if i!=r['id'] or r['split']!=expected or (split and split!=expected):raise ValueError('Invalid partition at '+str(i))
        if r['layout'] not in (0,1,2) or r['worldLayout'] not in (0,1,2) or r['gesture'] not in range(6):raise ValueError('Reserved source')
        rows.append(r)
    if len(rows)!=b-a:raise ValueError('Incomplete row labels')
    return rows,x[a:b]
