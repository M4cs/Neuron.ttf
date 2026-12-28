"""CPU-only cat and instrument training art. The font never loads this package."""
from pathlib import Path
import atexit,hashlib,json,os,shutil,subprocess,threading
import numpy as np
if __package__ and '.' in __package__:
    from .. import varcast as base
else:
    import varcast as base
from .contact import contact

ROOT=Path(__file__).resolve().parent
PLAN=json.loads((ROOT/'plan.json').read_bytes())
FREEZE=json.loads((ROOT/'freeze.json').read_bytes())
assert hashlib.sha256((ROOT/'plan.json').read_bytes().replace(b'\r\n',b'\n')).hexdigest()==FREEZE['plan']
assert PLAN['base']==base.FREEZE['selection']
CATS=ROBOTS=PLAN['cats']
INSTRUMENTS=PROPS=BIKES=PLAN['instruments']
COLORS=tuple(PLAN['colors'])
LIGHTS=tuple(PLAN['lights'])
POSE_VALUES=base.POSE_VALUES
sample_controls=base.sample_controls
PALETTE=base.PALETTE
PARTS={k:i for i,k in enumerate(PLAN['parts'])}
PARTS.update(nearGrip=32,farGrip=31,footpeg=28)
ACTOR_PARTS=tuple(range(1,15))
PROP_PARTS=INSTRUMENT_PARTS=tuple(range(15,35))
SPLITS={(r['cat'],r['instrument']):r['split'] for r in FREEZE['groups']}
WORLD_SPLITS={(r['cat'],r['instrument'],r['setting']):r['split'] for r in FREEZE['worlds']}
TRAIN_PAIRS=[k for k,v in SPLITS.items() if v=='train']
HELD_PAIRS=[k for k,v in SPLITS.items() if v=='test_pair']
TRAIN_SETTINGS=tuple(PLAN['trainingWorlds'])
HELD_SETTINGS=tuple(PLAN['reservedWorlds'])
def split_for(cat,instrument,setting=None):
    return SPLITS[cat,instrument] if setting is None else WORLD_SPLITS[cat,instrument,setting]
def controls(row,seed=0,cat=None,instrument=None,*,robot=None,bike=None,prop=None):
    row=dict(row)
    if cat and robot and cat!=robot:raise ValueError('Conflicting cat IDs')
    if len(set(x for x in (instrument,bike,prop) if x is not None))>1:raise ValueError('Conflicting instrument IDs')
    cat=cat or robot or row.get('cat')
    instrument=instrument or bike or prop or row.get('instrument')
    if cat is None or instrument is None:
        opts=[(r,b) for r,b in TRAIN_PAIRS if (cat is None or cat==r) and (instrument is None or instrument==b)]
        if not opts:raise ValueError('Provide both IDs for a held-out design')
        cat,instrument=opts[(int(seed)*7+int(seed)//216)%len(opts)]
    v=sample_controls(seed)
    for k in v:
        if k in row:v[k]=str(row[k]) if k=='gesture' else int(row[k])
        if v[k] not in POSE_VALUES[k]:raise ValueError((k,v[k]))
    p=dict(actor='cat',action='playing keys',cat=cat,instrument=instrument,design=cat,split=split_for(cat,instrument),
        color=str(row.get('color',PLAN['defaultColor'])),paint=int(row.get('paint',0)),
        light=str(row.get('light','dawn')),cx=int(row.get('cx',57)),cy=int(row.get('cy',40)),floor=int(row.get('floor',55)),
        facing=str(row.get('facing','left')),view=str(row.get('view','profile')),**v)
    if p['color'] not in COLORS or p['paint'] not in range(4) or p['light'] not in LIGHTS:raise ValueError(p)
    if p['view']!='profile' or p['facing'] not in ('left','right'):raise ValueError('Profile camera only')
    if row.get('setting'):p.update(setting=row['setting'],worldSplit=split_for(cat,instrument,row['setting']))
    return p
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
    if not data:raise RuntimeError('No response from varkeys/worker.mjs')
    rec=json.loads(data)
    if 'error' in rec:raise ValueError(rec['error'])
    if p.get('anchorsOnly'):return rec['anchors']
    buf=_proc.stdout.read(2*128*192)
    if len(buf)!=2*128*192:raise RuntimeError('Incomplete Varkeys response')
    x,parts=np.frombuffer(buf,dtype='u1').reshape(2,128,192).copy()
    return x,parts,rec['anchors']
def geometry(row,seed=0,cat=None,instrument=None,**kw):
    with _lock:return _request({**controls(row,seed,cat,instrument,**kw),'anchorsOnly':True})
def render(row,seed=0,cat=None,instrument=None,**kw):
    with _lock:return _request(controls(row,seed,cat,instrument,**kw))
def render_train(row,seed=0,cat=None,instrument=None,**kw):
    q=controls(row,seed,cat,instrument,**kw)
    if q.get('worldSplit',q['split'])!='train':raise ValueError('Reserved training combination')
    with _lock:return _request(q)
