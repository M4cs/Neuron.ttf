"""Read paired source layers with explicit, deterministic control IDs. No GPU."""
from pathlib import Path
from functools import lru_cache
from types import SimpleNamespace
import hashlib,itertools,json
import numpy as np

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'out2x'
PLAN=json.loads((ROOT/'plan.json').read_bytes())
ACTIONS=tuple(PLAN['actions'])
DESIGNS=PLAN['designs']
TRAIN_DESIGNS=tuple(DESIGNS['train'])
HELD_DESIGNS=tuple(DESIGNS['test'])
COSTUMES=TRAIN_DESIGNS+HELD_DESIGNS
TRAIN_POSES=tuple(PLAN['poses']['train'])
HELD_POSES=tuple(PLAN['poses']['test'])
GESTURES=TRAIN_POSES+HELD_POSES
COLORS=tuple(PLAN['colors'])
PARTS={name:i for i,name in enumerate(PLAN['parts'])}
ROLES=np.asarray(PLAN['roles'],dtype=np.uint8)
PALETTE=np.asarray(PLAN['palette'],dtype=np.uint8)
TRANSPARENT=PLAN.get('transparent',16)
RADIUS=PLAN.get('radius',11)
KEYS=('back','front','backParts','frontParts')
SHAPE=(len(ACTIONS)*len(COSTUMES)*len(GESTURES)*len(COLORS),128,192)
assert ROLES.shape==(len(PARTS),) and PALETTE.shape==(16,3)

def split_for(design,gesture):
    if design not in COSTUMES or gesture not in GESTURES:raise ValueError((design,gesture))
    if design in HELD_DESIGNS:return 'test_both' if gesture in HELD_POSES else 'test_design'
    return 'test_pose' if gesture in HELD_POSES else 'train'

def load(path=OUT,verify=False):
    """Read-only NumPy memmaps, pose metadata and optional full hashes."""
    path=Path(path)
    m=json.loads((path/'manifest.json').read_bytes())
    raw=(path/'rows.jsonl').read_bytes()
    rows=[json.loads(line) for line in raw.splitlines()]
    if tuple(m['shape'])!=SHAPE or len(rows)!=SHAPE[0]:raise ValueError('Mismatched corpus size')
    for n,r in enumerate(rows):
        if r['id']!=n:raise ValueError('Row IDs out of order')
    if verify:
        for n,names in enumerate(itertools.product(ACTIONS,COSTUMES,GESTURES,COLORS)):
            r=rows[n]
            if names!=tuple(r[k] for k in ('action','design','gesture','color')) or r['split']!=split_for(names[1],names[2]):
                raise ValueError('Control or split mismatch at row '+str(n))
            if r['anchors']['face']!=r['face'] or r['anchors']['neck']!=r['neck']:raise ValueError('Anchor mismatch')
        if 'plan' in m and m['plan']!=hashlib.sha256((ROOT/'plan.json').read_bytes().replace(b'\r\n',b'\n')).hexdigest():
            raise ValueError('Plan hash mismatch')
        for key in [k+'.u8' for k in KEYS]+['rows.jsonl']:
            h=hashlib.sha256()
            with (path/key).open('rb') as f:
                for block in iter(lambda:f.read(1<<20),b''):h.update(block)
            if h.hexdigest()!=m['hashes'][key]:raise ValueError('Hash mismatch for '+key)
    mm=lambda key:np.memmap(path/(key+'.u8'),mode='r',dtype='u1',shape=SHAPE)
    return SimpleNamespace(rows=rows,palette=PALETTE,roles=ROLES,parts=PARTS,manifest=m,**{key:mm(key) for key in KEYS})

@lru_cache(maxsize=1)
def _data():return load()

def controls(row=None,seed=0,design=None):
    q=dict(row or {})
    action=q.get('action',q.get('verb',ACTIONS[0]))
    design=design or q.get('design',q.get('costume',COSTUMES[0]))
    gesture=q.get('gesture',q.get('pose',GESTURES[int(seed)%len(GESTURES)]))
    if isinstance(gesture,str) and not gesture.isdecimal():gesture=PLAN['actions'][action].index(gesture)
    gesture=int(gesture)
    color=q.get('color',COLORS[0])
    n=((ACTIONS.index(action)*len(COSTUMES)+COSTUMES.index(design))*len(GESTURES)+GESTURES.index(gesture))*len(COLORS)+COLORS.index(color)
    old=_data().rows[n]
    if old['split']!=split_for(design,gesture):raise ValueError('Split mismatch')
    facing=q.get('facing','left')
    if facing not in ('left','right'):raise ValueError('Expected facing left or right')
    anchors={k:[95-x if facing=='right' else x,y] for k,(x,y) in old['anchors'].items()}
    return dict(old,facing=facing,anchors=anchors,face=anchors['face'],neck=anchors['neck'])

def render(row=None,seed=0,design=None,*,parts=False):
    """Return back, front[, backParts, frontParts], anchors at 96 by 64."""
    q=controls(row,seed,design)
    def layer(k):
        v=getattr(_data(),k)[q['id']]
        return (v[:,::-1] if q['facing']=='right' else v).copy()
    return tuple(layer(k) for k in (KEYS if parts else KEYS[:2]))+(q['anchors'],)

def render_train(row=None,seed=0,design=None,*,parts=False):
    q=controls(row,seed,design)
    if q['split']!='train':raise ValueError('Reserved pose or design')
    return render(q,parts=parts)

def geometry(row=None,seed=0,design=None):return controls(row,seed,design)['anchors']

def composite(back,head,front):
    """For artwork inspection. A head is already aligned to its face anchor."""
    if head.shape==(128,192,17):head=head.argmax(axis=2)
    if not (back.shape==head.shape==front.shape==(128,192)):raise ValueError('Expected 128 by 192 layers')
    return np.where(front!=TRANSPARENT,front,np.where(head!=TRANSPARENT,head,back)).astype('u1')

def form(noun):
    """Choose a body design independently of the trained head field."""
    return PLAN['profiles'][noun][0]

def plumage(noun,layout=0):
    """Suggested feather palette by Varbirds ordinal. Color remains an explicit control."""
    k=int(layout)
    if not 0<=k<=3:raise ValueError('Layout must be 0..3')
    return PLAN['profiles'][noun][k+1]
