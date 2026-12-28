"""Offline face projection from a learned 64x96x17 field. No source-art access."""
from pathlib import Path
import json
import numpy as np
ROOT=Path(__file__).resolve().parent
PLAN=json.loads((ROOT/'landmarks.json').read_bytes())
PALETTE=np.asarray(PLAN['palette'],dtype='u1')
FACE_IDS={r['noun']:r['id'] for r in PLAN['faces']}
FACES=tuple(FACE_IDS)
BY_ID={r['id']:r for r in PLAN['faces']}
def profile(noun):
    if isinstance(noun,str):noun=FACE_IDS[noun.replace('-',' ')]
    return BY_ID[noun]
def _pose(noun,x,y,radius,facing):
    r=profile(noun)
    if facing not in ('left','right') or not all(np.isfinite(float(z)) for z in (x,y,radius)) or radius<=0:
        raise ValueError('Expected finite coordinates, positive radius and left or right')
    # Eye line -> y, chin just below the neck joint. Keep ears at the width scale.
    u,v=r['leftEye']
    sx=(2*radius+1)/r['width']
    sy=(10*radius/11)/(r['chin']+.5-v)
    return sx,sy,v,(47.5-u)*sx
def anchors(noun,x,y,radius=11,facing='left'):
    """Geometric anchors in 96x64 units, as in Wondercast."""
    sx,sy,v,dx=_pose(noun,x,y,radius,facing)
    return dict(face=[x,y],leftEye=[x-dx,y],rightEye=[x+dx,y],
                eye=[x+(-dx if facing=='left' else dx),y],neck=[x,y+9*radius/11])
def _weights(n,scale,origin,center,upper,lower):
    # Invert each target pixel footprint; integrate source cell probabilities.
    cut=np.arange(n*scale+1,dtype='f4')/scale-origin-.5
    cut=center+.5+np.where(cut<0,cut/upper,cut/lower)
    left,right=cut[:-1,None],cut[1:,None]
    lo=np.arange(n,dtype='f4')
    weight=np.maximum(0,np.minimum(right,lo+1)-np.maximum(left,lo))/(right-left)
    active=np.flatnonzero(weight.sum(1)>0)
    return active,weight[active]
def place(prob,noun,x,y,radius=11,facing='left',scale=2):
    """Map H64xW96x17 probabilities onto a transparent 96*scale by 64*scale canvas.
    Returns a float32 HWC array. Coordinates refer to the 96x64 stage. No body pass.
    """
    if scale not in (1,2):raise ValueError('Use scale=1 or scale=2')
    if hasattr(prob,'detach'):prob=prob.detach().cpu().numpy()
    data=np.asarray(prob,dtype='f4')
    if data.shape!=(64,96,17) or not np.isfinite(data).all() or data.min()<0 or np.abs(data.sum(-1)-1).max()>.005:
        raise ValueError('Expected nonnegative, normalized [64,96,17] probabilities')
    sx,sy,v,_=_pose(noun,x,y,radius,facing)
    if facing=='right':data=data[:,::-1]
    xx,wx=_weights(96,scale,x,47.5,sx,sx)
    yy,wy=_weights(64,scale,y,v,sx,sy)
    out=np.zeros((64*scale,96*scale,17),dtype='f4')
    out[...,16]=1
    if not len(xx) or not len(yy):return out
    small=(wy@data.reshape(64,-1)).reshape(len(yy),96,17)
    ink=wx@small
    # Missing probability outside the source support is transparent.
    ink[...,16]+=np.maximum(0,1-ink.sum(-1))
    ink/=ink.sum(-1,keepdims=True)
    out[yy[:,None],xx]=ink
    return out

