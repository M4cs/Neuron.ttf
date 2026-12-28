"""Varhare training renderer. Compatible with the Varcast foreground contract."""
from pathlib import Path
import atexit,hashlib,json,os,shutil,subprocess,threading
import numpy as np
if __package__ and '.' in __package__:
    from .. import varcast as base
    from ..varcast.contact import contact
else:
    import varcast as base
    from varcast.contact import contact

ROOT=Path(__file__).resolve().parent
PLAN=json.loads((ROOT/'plan.json').read_bytes())
FREEZE=json.loads((ROOT/'freeze.json').read_bytes())
assert hashlib.sha256((ROOT/'plan.json').read_bytes().replace(b'\r\n',b'\n')).hexdigest()==FREEZE['plan']
assert PLAN['base']==base.FREEZE['selection']
RABBITS=ROBOTS=PLAN['rabbits']
BIKES=PLAN['bikes']
COLORS=tuple(PLAN['colors'])
LIGHTS=base.LIGHTS
POSE_VALUES=base.POSE_VALUES
sample_controls=base.sample_controls
PALETTE=base.PALETTE
PARTS={**base.PARTS,'ear':14,'tail':13}
ACTOR_PARTS=base.ACTOR_PARTS
BIKE_PARTS=base.BIKE_PARTS
SPLITS={(r['rabbit'],r['bike']):r['split'] for r in FREEZE['groups']}
WORLD_SPLITS={(r['rabbit'],r['bike'],r['setting']):r['split'] for r in FREEZE['worlds']}
TRAIN_PAIRS=[k for k,v in SPLITS.items() if v=='train']
HELD_PAIRS=[k for k,v in SPLITS.items() if v=='test_pair']
TRAIN_SETTINGS=tuple(PLAN['trainingWorlds'])
HELD_SETTINGS=tuple(PLAN['reservedWorlds'])
def split_for(rabbit,bike,setting=None):
    if setting is None:return SPLITS[rabbit,bike]
    return WORLD_SPLITS[rabbit,bike,setting]
def controls(row,seed=0,robot=None,bike=None,*,rabbit=None):
    """Resolve the selected actor as a rabbit, even for a legacy borrowed fox body."""
    row=dict(row)
    if robot is not None and rabbit is not None and robot!=rabbit:raise ValueError('Conflicting rabbit names')
    rabbit=robot if rabbit is None else rabbit
    if rabbit is None or bike is None:
        opts=[(r,b) for r,b in TRAIN_PAIRS if (rabbit is None or rabbit==r) and (bike is None or bike==b)]
        if not opts:raise ValueError('Explicit names required for a held-out design')
        rabbit,bike=opts[(int(seed)*7+int(seed)//216)%len(opts)]
    row.setdefault('color',PLAN['defaultColor'])
    if row['color'] not in COLORS:raise ValueError(('The Unified rabbit palette includes',COLORS))
    # Inherit only the engineering controls, never any generated robot art.
    q=base.controls(row,seed,'relay',bike)
    q.pop('robot')
    q.update(actor='rabbit',rabbit=rabbit,bike=bike,split=split_for(rabbit,bike))
    if row.get('setting'):q['worldSplit']=split_for(rabbit,bike,row['setting'])
    return q
_lock=threading.Lock()
_proc=None
_owner=None
def close():
    global _proc
    if _proc is not None and _owner==os.getpid():
        proc=_proc;_proc=None
        proc.stdin.close()
        try:proc.wait(timeout=5)
        except subprocess.TimeoutExpired:proc.terminate();proc.wait(timeout=5)
        proc.stdout.close()
atexit.register(close)
def _request(p):
    global _proc,_owner
    if _proc is None or _proc.poll() is not None or _owner!=os.getpid():
        node=shutil.which('node')
        if not node:raise RuntimeError('Node 22 or later required for the training renderer')
        _proc=subprocess.Popen([node,str(ROOT/'worker.mjs')],cwd=ROOT,stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                 bufsize=65536,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        _owner=os.getpid()
    _proc.stdin.write(json.dumps(p,allow_nan=False,separators=(',',':')).encode()+b'\n')
    _proc.stdin.flush()
    data=_proc.stdout.readline()
    if not data:raise RuntimeError('No response from varhare/worker.mjs')
    rec=json.loads(data)
    if 'error' in rec:raise ValueError(rec['error'])
    if p.get('anchorsOnly'):return rec['anchors']
    buf=_proc.stdout.read(2*128*192)
    if len(buf)!=2*128*192:raise RuntimeError('Incomplete Varhare response')
    x,parts=np.frombuffer(buf,dtype='u1').reshape(2,128,192).copy()
    return x,parts,rec['anchors']
def geometry(row,seed=0,robot=None,bike=None,*,rabbit=None):
    with _lock:return _request({**controls(row,seed,robot,bike,rabbit=rabbit),'anchorsOnly':True})
def render(row,seed=0,robot=None,bike=None,*,rabbit=None):
    with _lock:return _request(controls(row,seed,robot,bike,rabbit=rabbit))
def render_train(row,seed=0,robot=None,bike=None,*,rabbit=None):
    """Strict route for training. Reject all design holdouts and mountain settings."""
    q=controls(row,seed,robot,bike,rabbit=rabbit)
    if q.get('worldSplit',q['split'])!='train':raise ValueError('Reserved training combination')
    with _lock:return _request(q)
