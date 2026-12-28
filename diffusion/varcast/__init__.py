"""Training-only, original procedural robot/motorbike artwork. No font runtime dependencies."""
import atexit
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import threading

import numpy as np

ROOT=Path(__file__).resolve().parent
PLAN=json.loads((ROOT/'plan.json').read_bytes())
FREEZE=json.loads((ROOT/'freeze.json').read_bytes())
assert hashlib.sha256((ROOT/'plan.json').read_bytes().replace(b'\r\n',b'\n')).hexdigest()==FREEZE['plan']
ROBOTS=PLAN['robots']
BIKES=PLAN['bikes']
PALETTE=np.asarray(PLAN['palette'],dtype=np.uint8)
PARTS={key:i for i,key in enumerate(PLAN['parts'])}
ACTOR_PARTS=tuple(range(1,PARTS['frontTire']))
BIKE_PARTS=tuple(range(PARTS['frontTire'],len(PARTS)))
SPLITS={(r['robot'],r['bike']):r['split'] for r in FREEZE['groups']}
TRAIN_PAIRS=[k for k,v in SPLITS.items() if v=='train']
HELD_PAIRS=[k for k,v in SPLITS.items() if v=='test_pair']
POSE_VALUES={'lean':(-10,-8,-6,-4),'bend':(-2,0,2),'reach':(-2,0,2),'pitch':(-2,0,2),'gesture':('tucked','upright')}
COLORS=('silver','blue','red','bronze','purple','golden','rose','green')
LIGHTS=('daylight','sunset','moonlight')
def split_for(robot,bike):
    """train, test_pair, test_robot, test_bike, or test_both."""
    return SPLITS[robot,bike]

def sample_controls(seed):
    """Return a deterministic permutation of 216 motion controls without rendering."""
    q=(137*int(seed)+162)%216
    values={}
    for name,levels in POSE_VALUES.items():
        values[name]=levels[q%len(levels)]
        q//=len(levels)
    return values

def controls(row,seed=0,robot=None,bike=None):
    """Resolve train-only defaults and explicit overrides. No hidden per-seed variation."""
    row=dict(row)
    if robot is None or bike is None:
        options=[(r,b) for r,b in TRAIN_PAIRS if (robot is None or robot==r) and (bike is None or bike==b)]
        if not options:raise ValueError('Provide both names explicitly for held-out designs')
        robot,bike=options[(int(seed)*7+int(seed)//216)%len(options)]
    split=split_for(robot,bike)
    v=sample_controls(seed)
    for k in v:
        if k in row:v[k]=str(row[k]) if k=='gesture' else int(row[k])
    if v['gesture'] not in POSE_VALUES['gesture']:raise ValueError('Use tucked or upright')
    for k,a,b in [('lean',-10,-3),('bend',-2,2),('reach',-2,2),('pitch',-2,2)]:
        if not a<=v[k]<=b:raise ValueError((k,v[k]))
    p=dict(robot=robot,bike=bike,split=split,color=str(row.get('color','silver')),paint=int(row.get('paint',0)),
           light=str(row.get('light','daylight')),cx=int(row.get('cx',52)),cy=int(row.get('cy',38)),
           floor=int(row.get('floor',60)),facing=str(row.get('facing','left')),view=str(row.get('view','profile')),**v)
    if p['color'] not in COLORS or p['light'] not in LIGHTS or p['paint'] not in range(4):raise ValueError(p)
    if p['view']!='profile' or p['facing'] not in ('left','right'):raise ValueError('Profile camera only')
    return p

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
    if not response:raise RuntimeError('No response from varcast/worker.mjs')
    meta=json.loads(response)
    if 'error' in meta:raise ValueError(meta['error'])
    if record.get('anchorsOnly'):return meta['anchors']
    raw=child.stdout.read(2*192*128)
    if len(raw)!=2*192*128:raise RuntimeError('Incomplete Varcast frame')
    a,b=np.frombuffer(raw,dtype='u1').reshape(2,128,192).copy()
    return a,b,meta['anchors']

def geometry(row,seed=0,robot=None,bike=None):
    """Compute physical joints in 96 by 64 coordinates, with no rasterization."""
    with _lock:return _request(dict(**controls(row,seed,robot,bike),anchorsOnly=True))

def render(row,seed=0,robot=None,bike=None):
    """Return foreground, visible part IDs and physical anchors in 96 by 64 units."""
    with _lock:return _request(controls(row,seed,robot,bike))
