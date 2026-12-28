"""Reject synthetic matte borders before projection; record the full training crop."""
import numpy as np
from PIL import Image
def rectangle(p):
    # Repeated full-span step edges on all four sides at near-symmetric
    # insets indicate an artificial picture mat, including a double rim.
    def strips(y):
        h,w=y.shape[:2]
        t=y[:max(19,int(.235*h))+1,w//5:-w//5]
        gap=np.abs(np.diff(t,axis=0)).max(-1)
        edge=np.quantile(gap,.22,axis=1)
        across=np.median(np.abs(np.diff(t[:-1],axis=1)).max(-1),axis=1)
        return np.flatnonzero((edge>16)&(edge>4*across)&(across<5)).tolist()
    def ends(a):
        l,r=strips(a),strips(a[::-1])
        close=[(i+1,j+1)for i in l for j in r if abs(i-j)<=5]
        return max(close,key=lambda p:sum(p),default=None)
    h=ends(p);w=ends(p.transpose(1,0,2))
    if not h or not w or min(*h,*w)<2:return None
    t,b=h;l,r=w
    unit=min((192-l-r-4)//3,(128-t-b-4)//2)
    if unit<37:return None
    left=(192+l-r-3*unit)//2
    top=(128+t-b-2*unit)//2
    return left,top,left+3*unit,top+2*unit
def crop(x,detect=False):
    # Require a flat white strip of several pixels on every edge and
    # a strong tonal change inside. Never touch existing fitted models.
    p=x.mean(0,dtype='f')
    if detect:
        box=rectangle(p)
        if box:return box
    ok=(p.min(-1)>245)&(p.std(-1)<4)
    def edge(a):return int(np.argmax(a<.98)) if np.any(a<.98) else 0
    rx=ok.mean(0);ry=ok.mean(1)
    l,r,t,b=[edge(line) for line in (rx,rx[::-1],ry,ry[::-1])]
    if min(l,r,t,b)<2 or max(l,r,t,b)>34:return None
    if abs(l-r)>6 or abs(t-b)>6:return None
    if ok.mean()>.60:return None
    # Retain aspect ratio inside the inferred rectangle.
    unit=min((192-l-r-2)//3,(128-t-b-2)//2)
    left=(192+l-r-3*unit)//2
    top=(128+t-b-2*unit)//2
    return (left,top,left+3*unit,top+2*unit)
def prepare(x,detect=False):
    meta=[crop(group,detect)for group in x]
    if all(box is None for box in meta):return x,meta
    a=x.copy()
    for i,box in enumerate(meta):
        if box:
            for k,img in enumerate(x[i]):
                a[i,k]=np.asarray(Image.fromarray(img).resize((192,128),resample=Image.Resampling.LANCZOS,box=box))
    return a,meta
if __name__=='__main__':
    import os
    from pathlib import Path
    root=Path(os.environ['NEURON_STORE'])/'broad/reference/r1'
    frames=[]
    for p in root.glob('*.npy'):
        for i,x in enumerate(np.load(p)):
            box=crop(x)
            if box:frames.append((p.stem,i,box))
    print(len(frames),frames[:20])
