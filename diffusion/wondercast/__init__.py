"""Wondercast authored examples. The font never uses this training package."""
from __future__ import annotations
import atexit
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import threading
from functools import lru_cache
from types import SimpleNamespace
import numpy as np

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'out2x'
PLAN=json.loads((ROOT/'plan.json').read_bytes())
FREEZE=json.loads((ROOT/'freeze.json').read_bytes())
if hashlib.sha256((ROOT/'plan.json').read_bytes().replace(b'\r\n',b'\n')).hexdigest()!=FREEZE['plan']:
    raise ValueError('Changed Wondercast plan')
ACTORS=PLAN['actors']
ACTIONS=tuple(PLAN['actions'])
OBJECTS=PLAN['objects']
COLORS={a:tuple(m['colors']) for a,m in ACTORS.items()}
CANVASES=('wizard','landscape','empty')
PARTS={k:i for i,k in enumerate(PLAN['parts'])}
ROLES=np.asarray(FREEZE['roles'],dtype=np.uint8)
PALETTE=np.asarray(FREEZE['palette'],dtype=np.uint8)
TRANSPARENT=16
ACTOR_PARTS=tuple(int(i) for i in np.flatnonzero(ROLES==1))
PROP_PARTS=tuple(int(i) for i in np.flatnonzero(ROLES==2))
EFFECT_PARTS=tuple(int(i) for i in np.flatnonzero(ROLES==3))
GROUPS=FREEZE['groups']
LOOKUP={(r['actor'],r['action'],r['design']):i for i,r in enumerate(GROUPS)}
TRAIN_TRIPLES=[(r['actor'],r['action'],r['design']) for r in GROUPS if r['split']=='train']
HELD_TRIPLES=[(r['actor'],r['action'],r['design']) for r in GROUPS if r['split']=='test_action']

def split_for(actor,action,design=None,variant=None):
    """Design and tuple membership, optionally honoring reserved pose indices 7 and 15."""
    design=design or ACTORS[actor]['train'][0]
    base=GROUPS[LOOKUP[actor,action,design]]['split']
    return 'calibration' if base=='train' and variant in PLAN['calibration'] else base

def _mix(i):
    i=((i^(i>>16))*0x7feb352d)&0xffffffff
    i=((i^(i>>15))*0x846ca68b)&0xffffffff
    return i^(i>>16)

def controls(row=None,seed=0,design=None):
    """Resolve natural defaults and an optional matched canvas substitution.

    The seed indexes 16 authored pose/orientation variants. Supply variant directly
    to request one from the frozen corpus. Only colors in COLORS[actor] are valid.
    """
    row={} if row is None else dict(row)
    actor=row.get('actor',row.get('subject','red panda'))
    action=row.get('action',row.get('verb','eating'))
    design=design or row.get('design') or ACTORS[actor]['train'][0]
    key=actor,action,design
    if key not in LOOKUP:raise ValueError('Unknown actor, action or design '+repr(key))
    group=LOOKUP[key]
    color=row.get('color') or COLORS[actor][0]
    color_id=COLORS[actor].index(color)
    default=int(row.get('variant',int(seed)%16))
    if default not in range(16):raise ValueError('variant must be 0..15')
    gesture=int(row.get('gesture',default%8))
    facing=row.get('facing','left' if default<8 else 'right')
    if facing not in ('left','right') or gesture not in range(8):raise ValueError('Use profile facing left or right with gesture 0..7')
    if row.get('view','profile')!='profile':raise ValueError('Only profile views available')
    variant=gesture+(8 if facing=='right' else 0)
    pose=PLAN['poses'][action]
    prompt='a '+('' if actor=='red panda' and color=='red' else color+' ')+actor+' '+pose
    canvas=None
    if action=='painting':
        canvas=row.get('canvas') or ('landscape' if (gesture+color_id)%2 else 'wizard')
        if canvas not in CANVASES:raise ValueError('Unknown canvas '+str(canvas))
    record=dict(GROUPS[group])
    record.update(id=group*64+4*variant+color_id,seed=_mix(PLAN['seed']+gesture),
                  split=split_for(actor,action,design,variant),variant=variant,facing=facing,
                  gesture=gesture,color=color,pose=pose,view='profile',prompt=prompt,caption=prompt,canvas=canvas)
    return record

def examples(split=None):
    for group in GROUPS:
        for variant in range(16):
            for color in COLORS[group['actor']]:
                row=controls({**group,'color':color,'variant':variant})
                if split is None or row['split']==split:yield row

def _verify(path,expected):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1<<20),b''):h.update(chunk)
    if h.hexdigest()!=expected:raise ValueError('Wrong checksum '+str(path))

def load(path=OUT,verify=False):
    """Read-only, lazy uint8 arrays plus metadata. Run node generate.mjs once first."""
    root=Path(path)
    meta=json.loads((root/'manifest.json').read_bytes())
    if meta['selection']!=FREEZE['selection'] or meta['plan']!=FREEZE['plan'] or meta['issues']:
        raise ValueError('Unexpected corpus identity or failed checks')
    shape=tuple(meta['shape'])
    if shape!=(5376,128,192):raise ValueError('Invalid Wondercast shape')
    if verify:
        for name,digest in meta['hashes'].items():_verify(root/name,digest)
    rows=[json.loads(q) for q in (root/'rows.jsonl').read_bytes().splitlines()]
    if len(rows)!=shape[0] or any(r['id']!=i for i,r in enumerate(rows)):raise ValueError('Wrong example ordering')
    def mmap(name):return np.memmap(root/(name+'.u8'),mode='r',dtype='u1',shape=shape)
    return SimpleNamespace(idx=mmap('idx'),parts=mmap('parts'),masks=mmap('masks'),rows=rows,
        palette=PALETTE,roles=ROLES,manifest=meta)

@lru_cache(maxsize=1)
def _original():return load()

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
    if not data:raise RuntimeError('No response from wondercast/worker.mjs')
    rec=json.loads(data)
    if 'error' in rec:raise ValueError(rec['error'])
    buf=_proc.stdout.read(2*128*192)
    if len(buf)!=2*128*192:raise RuntimeError('Incomplete Wondercast response')
    x,parts=np.frombuffer(buf,dtype='u1').reshape(2,128,192).copy()
    return x,parts,rec['anchors']

def render(row=None,seed=0,design=None,*,direct=False):
    """Return copies of 128 × 192 uint8 colors, visible parts and world-space anchors.

    Uses the exact stored frame where possible. For a custom canvas, direct=True
    or no prior build it requests a fresh CPU drawing from the original Node source.
    """
    q=controls(row,seed,design)
    if not direct and (OUT/'manifest.json').exists():
        data=_original()
        i=q['id']
        original=data.rows[i]
        if original['canvas']==q['canvas']:
            return data.idx[i].copy(),data.parts[i].copy(),{k:list(p) for k,p in original['anchors'].items()}
    with _lock:return _request(q)

def geometry(row=None,seed=0,design=None):
    return render(row,seed,design)[2]

def render_train(row=None,seed=0,design=None):
    q=controls(row,seed,design)
    if q['split']!='train':raise ValueError('Reserved actor-action, design or pose')
    return render(q)

def canvas_pairs(split='train'):
    """Stream paired painting controls and drawings. Both members share the source row ID.

    Each yield is ((wizard_descriptor, wizard_render), (landscape_descriptor, landscape_render)).
    Validate on the same split. Do not random-split the two members of a pair.
    """
    if split not in PLAN['expected']:raise ValueError('Unknown corpus split')
    for row in examples(split):
        if row['action']!='painting':continue
        first=dict(row,canvas='wizard')
        second=dict(row,canvas='landscape')
        yield (first,render(first)),(second,render(second))
