"""Original left-facing animal supervision. Native 192 x 128 anchor coordinates."""
import json,hashlib
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'out'
PLAN=json.loads((ROOT/'plan.json').read_bytes())
NAMES=tuple(PLAN['animals'])
NOUNS=NAMES
IDS={k:v[0] for k,v in PLAN['animals'].items()}
DESIGNS={k:tuple(v[1:]) for k,v in PLAN['animals'].items()}
PALETTE=np.uint8(PLAN['palette'])
TRANSPARENT=16
def manifest():return json.loads((OUT/'manifest.json').read_bytes())
def load(split='train',*,verify=True):
    if split not in (None,'train','test','test_design','held'):raise ValueError(split)
    split='test' if split in ('test_design','held') else split
    m=manifest()
    if verify:
        for name,digest in m['hashes'].items():
            if hashlib.sha256(((ROOT if name=='plan.json' else OUT)/name).read_bytes()).hexdigest()!=digest:
                raise ValueError('Unexpected file '+name)
    records=[json.loads(line) for line in (OUT/'rows.jsonl').read_bytes().splitlines()]
    pixels=np.fromfile(OUT/'scenes.u8',dtype='u1').reshape(m['shape'])
    assert len(records)==len(pixels)==4*len(NAMES)
    indices=[]
    for i,r in enumerate(records):
        if split and r['split']!=split:continue
        assert r['id']==i and r['layout'] in PLAN[r['split']]
        assert IDS[r['name']]==r['legacyId'] and DESIGNS[r['name']][r['layout']]==r['design']
        indices.append(i)
    return [records[i] for i in indices],pixels[indices]
rows=[json.loads(line) for line in (OUT/'rows.jsonl').read_bytes().splitlines()] if (OUT/'rows.jsonl').exists() else []
