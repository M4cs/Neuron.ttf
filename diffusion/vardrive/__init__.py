"""Vardrive training-only artwork. A forward render needs Node and NumPy, no GPU."""
import atexit,hashlib,json,os,shutil,subprocess,threading
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parent
PLAN=json.loads((ROOT/'plan.json').read_bytes())
FREEZE=json.loads((ROOT/'freeze.json').read_bytes())
assert hashlib.sha256((ROOT/'plan.json').read_bytes().replace(b'\r\n',b'\n')).hexdigest()==FREEZE['plan']
TOADS=PLAN['toads']
CARS=PLAN['cars']
COLORS=tuple(PLAN['colors'])
LIGHTS=tuple(PLAN['lights'])
POSE_VALUES={k:tuple(v) for k,v in PLAN['pose'].items()}
PALETTE=np.asarray(PLAN['palette'],dtype=np.uint8)
PARTS={key:i for i,key in enumerate(PLAN['parts'])}
ACTOR_PARTS=tuple(range(1,PARTS['frontTire']))
CAR_PARTS=tuple(range(PARTS['frontTire'],len(PARTS)))
SPLITS={(g['toad'],g['car']):g['split'] for g in FREEZE['groups']}
WORLD_SPLITS={(g['toad'],g['car'],g['setting']):g['split'] for g in FREEZE['worlds']}
TRAIN_PAIRS=[k for k,v in SPLITS.items() if v=='train']
HELD_PAIRS=[k for k,v in SPLITS.items() if v=='test_pair']
TRAIN_SETTINGS=tuple(PLAN['trainingWorlds'])
HELD_SETTINGS=tuple(PLAN['reservedWorlds'])
TRAIN_POSES=range(PLAN['poseTrainStop'])
HELD_POSES=range(PLAN['poseTrainStop'],len(FREEZE['poses']))
def split_for(toad,car,setting=None):
    if setting is None:return SPLITS[toad,car]
    return WORLD_SPLITS[toad,car,setting]
def sample_controls(seed):
    return dict(FREEZE['poses'][int(seed)%len(FREEZE['poses'])])
def controls(row,seed=0,toad=None,car=None):
    """Resolve the five motion fields. Explicit profile controls override a whole or partial pose."""
    row=dict(row)
    if toad is None or car is None:
        opts=[(t,c) for t,c in TRAIN_PAIRS if (toad is None or toad==t) and (car is None or car==c)]
        if not opts:raise ValueError('Provide both names explicitly for a held-out design')
        toad,car=opts[(int(seed)*7+int(seed)//216)%len(opts)]
    v=sample_controls(seed)
    for k in v:
        if k in row:v[k]=int(row[k])
        if v[k]<min(POSE_VALUES[k]) or v[k]>max(POSE_VALUES[k]):raise ValueError((k,v[k]))
    q=dict(actor='toad',action='driving',object='convertible',toad=toad,car=car,design=toad,
        gesture='steering right' if v['steering']<0 else 'steering left',split=split_for(toad,car),
        color=str(row.get('color',PLAN['defaultColor'])),paint=int(row.get('paint',0)),light=str(row.get('light','sunset')),
        cx=int(row.get('cx',55)),cy=int(row.get('cy',41)),floor=int(row.get('floor',59)),
        view=str(row.get('view','profile')),facing=str(row.get('facing','left')),**v)
    if q['view']!='profile' or q['facing'] not in ('left','right'):raise ValueError('Profile camera only')
    if q['color'] not in COLORS or q['paint'] not in range(4) or q['light'] not in LIGHTS:raise ValueError(q)
    if row.get('setting'):q.update(setting=str(row['setting']),worldSplit=split_for(toad,car,row['setting']))
    return q

_process=None
_owner=None
_lock=threading.Lock()
def close():
    global _process
    if _process is not None and _owner==os.getpid():
        child=_process;_process=None
        if child.stdin:child.stdin.close()
        try:child.wait(timeout=5)
        except subprocess.TimeoutExpired:child.terminate();child.wait(timeout=5)
        if child.stdout:child.stdout.close()
atexit.register(close)

def _request(record):
    global _process,_owner
    if _process is None or _owner!=os.getpid() or _process.poll() is not None:
        node=shutil.which('node')
        if not node:raise RuntimeError('Training renderer requires Node 22 or later')
        _process=subprocess.Popen([node,str(ROOT/'worker.mjs')],cwd=ROOT,
           stdin=subprocess.PIPE,stdout=subprocess.PIPE,bufsize=65536,
           creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        _owner=os.getpid()
    child=_process
    child.stdin.write(json.dumps(record,ensure_ascii=True,allow_nan=False,separators=(',',':')).encode()+b'\n')
    child.stdin.flush()
    response=child.stdout.readline()
    if not response:raise RuntimeError('No response from vardrive/worker.mjs')
    meta=json.loads(response)
    if 'error' in meta:raise ValueError(meta['error'])
    if record.get('anchorsOnly'):return meta['anchors']
    raw=child.stdout.read(2*192*128)
    if len(raw)!=2*192*128:raise RuntimeError('Incomplete Vardrive frame')
    a,b=np.frombuffer(raw,dtype='u1').reshape(2,128,192).copy()
    return a,b,meta['anchors']

def geometry(row,seed=0,toad=None,car=None):
    """Compute physical joints in 96 by 64 coordinates, with no rasterization."""
    with _lock:return _request(dict(**controls(row,seed,toad,car),anchorsOnly=True))

def render(row,seed=0,toad=None,car=None):
    """Return foreground, visible part IDs and physical anchors in 96 by 64 units."""
    with _lock:return _request(controls(row,seed,toad,car))

def render_train(row,seed=0,toad=None,car=None):
    """Reject all held designs, pairs, poses and city, including explicit pose overrides."""
    q=controls(row,seed,toad,car)
    v={k:q[k] for k in POSE_VALUES}
    if q.get('worldSplit',q['split'])!='train' or v not in FREEZE['poses'][:PLAN['poseTrainStop']]:
        raise ValueError('Reserved or off-grid training combination')
    with _lock:return _request(q)
