"""Standalone mask-based contact proxy for Varcast and Varhare (NumPy only).

The inputs are aligned 192 by 128 part *indices* in row-major order and
anchor centers in 96 by 64 units. A single RGB raster cannot supply these IDs.
This proxy checks projected adjacency, not force, depth or pose plausibility.
"""
from math import floor
import numpy as np

PARTS={'eye':2, 'torso':3, 'farHand':7, 'nearHand':8, 'nearLeg':10, 'nearFoot':12,
       'frontTire':15, 'rearTire':16, 'seat':22, 'controls':23, 'footpeg':28, 'farGrip':31, 'nearGrip':32}
CONTACTS={
    'nearContact':('nearGrip',('nearHand',),'nearGrip'),
    'farContact':('farGrip',('farHand',),'farGrip'),
    'footContact':('nearPeg',('nearFoot',),'footpeg'),
    'seatContact':('seat',('torso','nearLeg'),'seat'),
}
MARKS={'eye':('eye','eye',3),'leftTire':('frontContact','frontTire',2),
       'rightTire':('rearContact','rearTire',2),'nearHand':('nearGrip','nearHand',1),
       'farHand':('farGrip','farHand',1),'hub':('handlebar','controls',2)}
def center(point):
    x,y=point
    return floor(2*x+1),floor(2*y+1)
def windows(parts,point,radius=10):
    """Yield center and its four neighbors on identical clipped coordinate grids."""
    x,y=center(point)
    h,w=parts.shape
    i,j=max(x-radius,0),min(x+radius+1,w)
    a,b=max(y-radius,0),min(y+radius+1,h)
    if i>=j or a>=b:raise ValueError('Anchor outside canvas')
    if a<1 or i<1 or j>=w or b>=h:
        arr=np.pad(parts,1);a+=1;b+=1;i+=1;j+=1
    else:arr=parts
    return (arr[a:b,i:j],arr[a-1:b-1,i:j],arr[a+1:b+1,i:j],arr[a:b,i-1:j-1],arr[a:b,i+1:j+1])
def touching(parts,point,source,target,radius=10):
    p,n,s,w,e=windows(parts,point,radius)
    valid=p==PARTS[source[0]]
    for key in source[1:]:valid |= p==PARTS[key]
    k=PARTS[target]
    return bool(np.any(valid&((n==k)|(s==k)|(w==k)|(e==k))))
def contact(parts,anchors,radius=10):
    """Return booleans matching pilot/audit.json. The contact radius is in output pixels."""
    p=np.asarray(parts)
    if p.shape!=(128,192):raise ValueError('Expected visible parts [128,192]')
    if radius<0 or int(radius)!=radius:raise ValueError('Use a nonnegative integer radius')
    result={'noBorder':not bool(p[0].any() or p[-1].any() or p[:,0].any() or p[:,-1].any())}
    for name,(anchor,key,r) in MARKS.items():
        pixels=windows(p,anchors[anchor],r)[0]
        result[name]=bool(np.any(pixels==PARTS[key]))
    for name,(anchor,src,dst) in CONTACTS.items():
        result[name]=touching(p,anchors[anchor],src,dst,int(radius))
    return result
