"""Offline, noun-agnostic translation for *predicted* 48x48 objects. Pure NumPy."""
from pathlib import Path
import json
import numpy as np
ROOT=Path(__file__).resolve().parent
SHIFTS=np.asarray(sorted([(x,y) for x in (-4,-2,0,2,4) for y in (-4,-2,0,2,4)],key=lambda p:(p[0]**2+p[1]**2,p[1],p[0])),dtype=np.int32)
def masks(fields):
    if hasattr(fields,'detach'):fields=fields.detach().cpu().numpy()
    z=np.asarray(fields)
    if z.ndim==4 and z.shape[1:]==(48,48,17):z=z.argmax(-1)
    if z.ndim!=3 or z.shape[1:]!=(48,48):raise ValueError('Expected [N,48,48] labels or [N,48,48,17] probabilities')
    return z if z.dtype==np.bool_ else z!=16
def feasible(obj):
    col=obj.any(1);row=obj.any(2)
    lo=np.stack([col.argmax(1),row.argmax(1)],1)
    hi=np.stack([col[:,::-1].argmax(1),row[:,::-1].argmax(1)],1)
    return ((SHIFTS>=-lo[:,None])&(SHIFTS<=hi[:,None])).all(-1)
def features(obj):
    blank=np.pad(obj,[(0,0),(4,4),(4,4)])
    score=[]
    for dx,dy in SHIFTS:
        image=blank[:,4-dy:52-dy,4-dx:52-dx]
        x=image.reshape(len(obj),8,6,8,6).mean((2,4)).reshape(len(obj),64)
        score.append(np.concatenate([x,x*x,1.-np.exp(-9*x)],axis=1))
    return np.stack(score,1)
def clearance(obj,wide=False):
    # The training release fingertip is at (+23,+6) relative to the object center.
    # Keep its 3px disk clear. Additional conservative option protects the palm strip.
    y,x=np.indices((48,48));tip=(x-47)**2+(y-30)**2<=9
    hand=(x>=40)&(y>=25)&(y<=41)
    padded=np.pad(obj,[(0,0),(4,4),(4,4)])
    clear=[];base=obj[:,hand].sum(1) if wide else None
    for dx,dy in SHIFTS:
        field=padded[:,4-dy:52-dy,4-dx:52-dx]
        ok=~field[:,tip].any(1)
        if wide:ok&=field[:,hand].sum(1)<=base
        clear.append(ok)
    v=np.stack(clear,1)
    v[:,0]=True
    return v
def offsets(fields,*,release='hand'):
    """Return int32 [N,2] native (dx,dy), no noun, pose or object lookup needed."""
    if release not in ('tip','hand','ignore'):raise ValueError(release)
    obj=masks(fields)
    data=json.loads((ROOT/'correction.json').read_bytes())
    assert np.array_equal(data['grid'],SHIFTS)
    weights=np.asarray(data['weights'])
    penalty=data['penalty']*(SHIFTS**2).sum(1)
    output=np.zeros((len(obj),2),'i4')
    for i in range(0,len(obj),128):
        batch=obj[i:i+128];valid=feasible(batch)
        if release!='ignore':valid&=clearance(batch,release=='hand')
        value=features(batch)@weights+penalty
        choice=np.argmin(np.where(valid,value,np.inf),axis=1)
        output[i:i+len(batch)]=SHIFTS[choice]
    return output
def translate(fields,delta=None,*,release='hand'):
    """Return a new [N,48,48] uint8 object array. Preserve all nontransparent pixels."""
    z=np.asarray(fields)
    if z.ndim!=3 or z.dtype!=np.uint8 or z.shape[1:]!=(48,48):raise ValueError('Expected uint8 [N,48,48]')
    if delta is None:delta=offsets(z,release=release)
    d=np.asarray(delta,dtype=np.int32)
    if d.shape!=(len(z),2) or (abs(d)>4).any() or (d%2).any():raise ValueError('Invalid translation')
    out=np.full_like(z,16)
    for i,(x,y) in enumerate(d):
        out[i,max(y,0):min(48+y,48),max(x,0):min(48+x,48)]=z[i,max(-y,0):min(48-y,48),max(-x,0):min(48-x,48)]
    if np.count_nonzero(out!=16)!=np.count_nonzero(z!=16):raise ValueError('Would clip object')
    return out

