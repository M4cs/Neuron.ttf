"""Visible source annotations for localized paw, pedal and stool contact checks."""
from math import floor
import numpy as np
def center(p):return tuple(floor(2*i+1) for i in p)
def contact(parts,anchors,radius=10):
    v=np.asarray(parts)
    if v.shape!=(128,192):raise ValueError('Expected 128 by 192 visible ID grid')
    a=np.pad(v,1)
    def window(key,r):
        x,y=center(anchors[key])
        return np.s_[max(0,y-r):min(y+r+1,128),max(0,x-r):min(x+r+1,192)]
    def present(key,part,r):return bool(np.any(v[window(key,r)]==part))
    def touches(key,ids,target):
        where=window(key,radius)
        n,s,w,e=[z[where] for z in (a[:-2,1:-1],a[2:,1:-1],a[1:-1,:-2],a[1:-1,2:])]
        valid=np.isin(v[where],ids)
        return bool((valid&((n==target)|(s==target)|(w==target)|(e==target))).any())
    result={'noBorder':not bool(v[0].any() or v[-1].any() or v[:,0].any() or v[:,-1].any()),
        'eye':present('eye',2,3),'nearHand':present('nearGrip',8,1),'farHand':present('farGrip',7,1),
        'nearContact':touches('nearGrip',[8],32),'farContact':touches('farGrip',[7],31),
        'nearKey':present('nearKey',32,2),'farKey':present('farKey',31,2),
        'seatContact':touches('seat',[3,10],22),'pedalContact':touches('nearPeg',[12],28),
        'frontFoot':present('frontContact',15,2),'rearFoot':present('rearContact',16,2)}
    return result
