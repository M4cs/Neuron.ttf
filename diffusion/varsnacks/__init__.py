"""Original food-object fields. The held design is excluded by default."""
from pathlib import Path
import json, hashlib
import numpy as np

ROOT=Path(__file__).resolve().parent
PLAN=json.loads((ROOT/'plan.json').read_bytes())
GROUPS=PLAN['groups']
PALETTE=np.asarray(PLAN['palette'],dtype='u1')
TRANSPARENT=PLAN['clear']
CENTER=tuple(PLAN['center'])
NOUNS=tuple(g['noun'] for g in GROUPS)
OBJECT_IDS={g['noun']:g['legacyId'] for g in GROUPS}
ALIASES={s:g['noun'] for g in GROUPS for s in [g['noun'],*g['aliases']]}
PARTS={k:i for i,k in enumerate(PLAN['parts'])}
SPLITS=('train','test_design')

PROPS=json.loads((ROOT/'props.json').read_bytes())
EXTRAS=json.loads((ROOT/'extras.json').read_bytes())
RAMEN=json.loads((ROOT/'ramen.json').read_bytes())
ALL_GROUPS=GROUPS+PROPS['groups']+EXTRAS['groups']+RAMEN['groups']
ALL_NOUNS=tuple(g['noun'] for g in ALL_GROUPS)
ALL_OBJECT_IDS={g['noun']:g['legacyId'] for g in ALL_GROUPS}
ALL_ALIASES={s:g['noun'] for g in ALL_GROUPS for s in [g['noun'],*g['aliases']]}
PARTS={k:i for i,k in enumerate(PROPS['parts'])}
_BANKS={'food':('out',PLAN),'props':('out-props',PROPS),'extras':('out-extras',EXTRAS),'ramen':('out-ramen',RAMEN),'pilot':('rough',PLAN)}

def verify(*,pilot=False,bank='food'):
    key='pilot' if pilot else bank
    subdir,plan=_BANKS[key]
    folder=ROOT/subdir
    m=json.loads((folder/'manifest.json').read_bytes())
    if m['palette']!=PLAN['palette'] or (m.get('pilot',False) or m.get('preview',False))!=(key=='pilot') or m['shape'][1:]!=[48,48]:
        raise ValueError('Unexpected object bank')
    if key!='pilot' and m['shape'][0]!=len(plan['groups'])*4:raise ValueError('Missing objects')
    for f,digest in m['hashes'].items():
        if hashlib.sha256((folder/f).read_bytes()).hexdigest()!=digest:raise ValueError('Corrupt '+f)
    for f,digest in m['source'].items():
        if hashlib.sha256((ROOT/f).read_bytes().replace(b'\r\n',b'\n')).hexdigest()!=digest:
            raise ValueError('Changed source '+f)
    return m

def load(split='train',*,parts=False,verify_files=True,pilot=False,extended=False,bank='food'):
    """Return row metadata, u8[N,48,48] and optional visible semantic part IDs.
    With extended=True the order is food, props, extras, ramen. Source ID is null for new identities.
    """
    if split is not None and split not in SPLITS:raise ValueError(split)
    if pilot and bank!='food' or extended and (pilot or bank!='food'):raise ValueError('Conflicting bank selectors')
    if extended:
        a,b,c,d=(load(split,parts=parts,verify_files=verify_files,bank=k) for k in ('food','props','extras','ramen'))
        return (a[0]+b[0]+c[0]+d[0],*(np.concatenate([a[i],b[i],c[i],d[i]]) for i in range(1,len(a))))
    key='pilot' if pilot else bank
    if verify_files:verify(bank=key)
    subdir,plan=_BANKS[key]
    folder=ROOT/subdir
    lines=(folder/'objects.jsonl').read_bytes().splitlines()
    rows=[];which=[]
    for i,b in enumerate(lines):
        r=json.loads(b)
        g=plan['groups'][r['object']-plan.get('start',0)]
        d=g['layouts'][r['layout']]
        if (r['noun'],r['legacyId'],r['source'],r['split'])!=(g['noun'],g['legacyId'],d['source'],d['split']):
            raise ValueError('Unexpected object metadata')
        r.update(bank=key)
        r.setdefault('new',False)
        r.setdefault('objectOnly',False)
        if split is None or split==r['split']:rows.append(r);which.append(i)
    def take(name):
        x=np.fromfile(folder/(name+'.u8'),dtype='u1').reshape(len(lines),48,48)
        return x[which]
    result=rows,take('objects')
    return (*result,take('parts')) if parts else result
