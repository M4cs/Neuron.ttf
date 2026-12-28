"""Four-connected visible contact on the source artwork, independent of the model."""
import numpy as np
def contact(parts,anchors,radius=10):
    p=np.asarray(parts);assert p.shape==(128,192)
    a=np.pad(p,1)
    def at(key,r):
        x,y=[round(2*v) for v in anchors[key]]
        return np.s_[max(0,y-r):y+r+1,max(0,x-r):x+r+1]
    def present(k,q,r=3):return bool((p[at(k,r)]==q).any())
    def touch(k,q,t):
        v=at(k,radius)
        near=(p[v]==q)
        return any(bool((near&(s[v]==t)).any()) for s in (a[:-2,1:-1],a[2:,1:-1],a[1:-1,:-2],a[1:-1,2:]))
    return dict(nearContact=touch('nearGrip',8,32),farContact=touch('farGrip',7,31),
                nearHand=present('nearGrip',8),farHand=present('farGrip',7),eye=present('eye',2),
                lineAtTip=touch('rodTip',33,19),lineAtFloat=touch('float',19,20),
                floatAtWater=touch('float',20,21),
                noBorder=not bool(p[0].any() or p[-1].any() or p[:,0].any() or p[:,-1].any()))

