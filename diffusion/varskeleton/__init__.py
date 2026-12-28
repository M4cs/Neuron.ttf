"""Empty equipment and anatomical paths on the Varmotion stage. No actor pixels."""
from pathlib import Path
import zlib,json,hashlib
import numpy as np
from types import SimpleNamespace
ROOT=Path(__file__).resolve().parent
if not (ROOT/'layers.json').is_file():raise FileNotFoundError('Run node generate.mjs in varskeleton first.')
M=json.loads((ROOT/'layers.json').read_bytes())
B=(ROOT/'layers.bin').read_bytes()
if hashlib.sha256(B).hexdigest()!=M['sha']:raise RuntimeError('Regenerate varskeleton inputs')
ACTIONS=tuple(M['actions'])
DESIGNS=tuple(M['designs'])
COLORS=tuple(M['colors'])
GESTURES=tuple(range(8))
TRAIN_DESIGNS=DESIGNS[:3]
TRAIN_POSES=GESTURES[:6]
PARTS={name:i for i,name in enumerate(M['parts'])}
ORDER=tuple(M['order'])
IDS=PARTS
def select(row):
    a=row.get('action','cycling');d=row.get('design','ridge');c=row.get('color','blue');g=row.get('gesture',0)
    return M['rows'][((ACTIONS.index(a)*4+DESIGNS.index(d))*8+GESTURES.index(g))*6+COLORS.index(c)]
def controls(row):
    r=select(row);side=row.get('facing','left')
    if side not in ('left','right'):raise ValueError(side)
    a={k:[95-x if side=='right' else x,y] for k,(x,y) in r['anchors'].items()}
    return dict(**{k:q for k,q in r.items() if k not in ('anchors','names','start','size')},anchors=a,face=a['face'],neck=a['neck'],radius=11,facing=side)
def geometry(row):return controls(row)['anchors']
def layers(row,*,mask=True):
    r=select(row);s=r['start'];d=controls(row)
    arrays=np.frombuffer(zlib.decompress(B[s:s+r['size']]),dtype='u1').reshape(-1,2,128,192)
    if d['facing']=='right':arrays=arrays[:,:,:,::-1]
    data=dict(zip(r['names'],arrays))
    def empty():
        arr=np.zeros((2,128,192),dtype='u1');arr[0].fill(16);return arr
    lo=empty();hi=empty();e=empty()
    for i,name in enumerate(ORDER):
        a=data.get(name,e)
        if not mask and name=='controls' and d['action']=='sleeping':a=e
        d[name],d[name+'Parts']=a[0].copy(),a[1].copy()
        dest=lo if i<4 else hi
        sel=a[0]!=16
        dest[:,sel]=a[:,sel]
    return SimpleNamespace(**d,back=lo[0],front=hi[0],backParts=lo[1],frontParts=hi[1],a=d['anchors'])
def composite(*layers):
    out=np.full((128,192),16,dtype='u1')
    for layer in layers:
        on=layer!=16;out[on]=layer[on]
    return out
