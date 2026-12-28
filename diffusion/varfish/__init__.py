"""Original fox-and-fishing-rod training data. Pure CPU. No font-time dependencies."""
from pathlib import Path
import json,hashlib
import numpy as np

ROOT=Path(__file__).resolve().parent
PLAN=json.loads((ROOT/'plan.json').read_bytes())
FREEZE=json.loads((ROOT/'freeze.json').read_bytes())
assert hashlib.sha256((ROOT/'plan.json').read_bytes().replace(b'\r\n',b'\n')).hexdigest()==FREEZE['plan']
FOXES=ROBOTS=PLAN['foxes']
PROPS=BIKES=PLAN['props']
COLORS=tuple(PLAN['colors'])
LIGHTS=tuple(PLAN['lights'])
POSE_VALUES={k:tuple(v) for k,v in PLAN['pose'].items()}
PALETTE=np.asarray([[23,20,38],[56,50,81],[116,73,151],[187,131,217],[119,56,70],[222,87,72],[255,150,84],[255,210,119],[255,241,201],[23,75,99],[37,138,150],[99,206,191],[182,231,219],[82,132,78],[178,207,95],[250,148,171]],dtype='u1')
PARTS={k:i for i,k in enumerate(PLAN['parts'])}
PARTS.update(handlebar=17,frontTire=15,rearTire=16,footpeg=28,bobber=20)
ACTOR_PARTS=tuple(range(1,15))
PROP_PARTS=BIKE_PARTS=tuple(range(15,35))
SPLITS={(r['fox'],r['prop']):r['split'] for r in FREEZE['groups']}
WORLD_SPLITS={(r['fox'],r['prop'],r['setting']):r['split'] for r in FREEZE['worlds']}
TRAIN_PAIRS=[k for k,v in SPLITS.items() if v=='train']
HELD_PAIRS=[k for k,v in SPLITS.items() if v=='test_pair']
TRAIN_SETTINGS=tuple(PLAN['trainingWorlds'])
HELD_SETTINGS=tuple(PLAN['reservedWorlds'])
def split_for(fox,prop,setting=None):
    return SPLITS[fox,prop] if setting is None else WORLD_SPLITS[fox,prop,setting]
def sample_controls(seed):
    q=(137*int(seed)+162)%216
    out={}
    for k,v in POSE_VALUES.items():
        out[k]=v[q%len(v)]
        q//=len(v)
    return out
CODES={tuple(sample_controls(q).values()):q for q in range(216)}
def controls(row,seed=0,fox=None,prop=None,*,robot=None,bike=None):
    row=dict(row)
    if fox and robot and fox!=robot or prop and bike and prop!=bike:raise ValueError('Conflicting designs')
    fox=fox or robot or row.get('fox')
    prop=prop or bike or row.get('prop')
    if fox is None or prop is None:
        opts=[(f,p) for f,p in TRAIN_PAIRS if (fox is None or f==fox) and (prop is None or p==prop)]
        if not opts:raise ValueError('Provide both IDs for a held design')
        fox,prop=opts[(int(seed)*7+int(seed)//216)%len(opts)]
    v=sample_controls(seed)
    for k in v:
        if k in row:v[k]=str(row[k]) if k=='gesture' else int(row[k])
        if v[k] not in POSE_VALUES[k]:raise ValueError((k,v[k]))
    p=dict(actor='fox',action='fishing',fox=fox,prop=prop,design=fox,split=split_for(fox,prop),
        color=str(row.get('color',PLAN['defaultColor'])),paint=int(row.get('paint',0)),
        light=str(row.get('light','dawn')),cx=int(row.get('cx',61)),cy=int(row.get('cy',42)),floor=int(row.get('floor',46)),
        facing=str(row.get('facing','left')),view=str(row.get('view','profile')),**v)
    if p['color'] not in COLORS or p['paint'] not in range(4) or p['light'] not in LIGHTS:raise ValueError(p)
    if p['view']!='profile' or p['facing'] not in ('left','right'):raise ValueError('Profile camera only')
    if row.get('setting'):p.update(setting=row['setting'],worldSplit=split_for(fox,prop,row['setting']))
    return p
def geometry(row,seed=0,fox=None,prop=None,**kwargs):
    from .paint import draw
    return draw(controls(row,seed,fox,prop,**kwargs),True)
def render(row,seed=0,fox=None,prop=None,**kwargs):
    from .paint import draw
    return draw(controls(row,seed,fox,prop,**kwargs))
def render_train(row,seed=0,fox=None,prop=None,**kwargs):
    from .paint import draw
    p=controls(row,seed,fox,prop,**kwargs)
    if p.get('worldSplit',p['split'])!='train' or CODES[tuple(p[k] for k in POSE_VALUES)]>=PLAN['poseTrainStop']:
        raise ValueError('Reserved Varfish combination')
    return draw(p)
def close():pass

from .contact import contact

