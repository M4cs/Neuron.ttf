"""Offline, transparent sports and resting poses. No heads are in these source layers."""
from __future__ import annotations
from pathlib import Path
import hashlib,json
from functools import lru_cache
from types import SimpleNamespace
import numpy as np
from .contacts import contact
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'out2x'
PLAN=json.loads((ROOT/'plan.json').read_bytes())
FREEZE=json.loads((ROOT/'freeze.json').read_bytes())
if hashlib.sha256((ROOT/'plan.json').read_bytes().replace(b'\r\n',b'\n')).hexdigest()!=FREEZE['plan']:
    raise ValueError('Varmotion plan changed after freeze')
ACTIONS=tuple(PLAN['actions'])
DESIGNS=PLAN['designs']
COSTUMES=tuple(DESIGNS['train']+DESIGNS['test'])
TRAIN_DESIGNS=tuple(DESIGNS['train'])
HELD_DESIGNS=tuple(DESIGNS['test'])
COLORS=tuple(PLAN['colors'])
GESTURES=tuple(PLAN['poses']['train']+PLAN['poses']['test'])
TRAIN_POSES=tuple(PLAN['poses']['train'])
HELD_POSES=tuple(PLAN['poses']['test'])
PARTS={name:i for i,name in enumerate(PLAN['parts'])}
ROLES=np.array(FREEZE['roles'],dtype='u1')
PALETTE=np.array(FREEZE['palette'],dtype='u1')
RADIUS=PLAN['radius']
TRANSPARENT=PLAN['transparent']

def split_for(design,gesture):
    if design not in COSTUMES or gesture not in GESTURES:raise ValueError((design,gesture))
    if design in HELD_DESIGNS:return 'test_both' if gesture in HELD_POSES else 'test_design'
    return 'test_pose' if gesture in HELD_POSES else 'train'

def load(path=OUT,verify=False):
    """Return memmap-backed .back, .front, .backParts, .frontParts plus .rows."""
    path=Path(path)
    m=json.loads((path/'manifest.json').read_bytes())
    if m['selection']!=FREEZE['selection'] or m['border'] or m['unique']!=1536:raise ValueError('Unverified corpus')
    if verify:
        for name,sha in m['hashes'].items():
            h=hashlib.sha256()
            with (path/name).open('rb') as f:
                for x in iter(lambda:f.read(1<<20),b''):h.update(x)
            if h.hexdigest()!=sha:raise ValueError('Checksum mismatch on '+name)
    rows=[json.loads(line) for line in (path/'rows.jsonl').read_bytes().splitlines()]
    shape=tuple(m['shape'])
    if shape!=(1536,128,192) or any(r['id']!=i for i,r in enumerate(rows)) or len(rows)!=shape[0]:
        raise ValueError('Bad shape or metadata order')
    mm=lambda name:np.memmap(path/(name+'.u8'),mode='r',dtype='u1',shape=shape)
    return SimpleNamespace(**{key:mm(key) for key in ('back','front','backParts','frontParts')},
        rows=rows,palette=PALETTE,roles=ROLES,manifest=m)

@lru_cache(maxsize=1)
def _data():return load()

def controls(row=None,seed=0,design=None):
    """Pose numbers are explicit. Seed defaults to pose 0, independent of split."""
    row={} if row is None else dict(row)
    action=row.get('action',row.get('verb',ACTIONS[0]))
    design=design or row.get('design',row.get('costume',COSTUMES[0]))
    tag=row.get('gesture',row.get('pose',int(seed)%8))
    if isinstance(tag,str) and not tag.isdecimal():tag=PLAN['actions'][action].index(tag)
    gesture=int(tag)
    color=row.get('color',COLORS[0])
    split=split_for(design,gesture)
    idx=((ACTIONS.index(action)*len(COSTUMES)+COSTUMES.index(design))*len(GESTURES)+gesture)*len(COLORS)+COLORS.index(color)
    facing=row.get('facing','left')
    if facing not in ('left','right'):raise ValueError('Use left or right')
    original=_data().rows[idx]
    if split!=original['split']:raise ValueError('Split mismatch')
    a={k:[95-x if facing=='right' else x,y] for k,(x,y) in original['anchors'].items()}
    return dict(original,facing=facing,anchors=a,face=a['face'],neck=a['neck'])

def render(row=None,seed=0,design=None,*,parts=False):
    """Return back, front, anchors. With parts=True return back, front, backParts, frontParts, anchors."""
    q=controls(row,seed,design)
    data=_data()
    def copy(x):
        layer=x[q['id']]
        return (layer if q['facing']=='left' else layer[:,::-1]).copy()
    layers=(copy(data.back),copy(data.front))
    if parts:layers+=(copy(data.backParts),copy(data.frontParts))
    return (*layers,q['anchors'])

def render_train(row=None,seed=0,design=None,*,parts=False):
    q=controls(row,seed,design)
    if q['split']!='train':raise ValueError('Reserved design or gesture')
    return render(q,parts=parts)

def geometry(row=None,seed=0,design=None):return controls(row,seed,design)['anchors']

def composite(back,head,front):
    """Categorical mode compositing, for inspecting labels. The head must already be placed."""
    if head.shape==(128,192,17):head=head.argmax(axis=2)
    if not (back.shape==head.shape==front.shape==(128,192)):raise ValueError('Expected 128 by 192 layers')
    return np.where(front!=TRANSPARENT,front,np.where(head!=TRANSPARENT,head,back)).astype('u1')
