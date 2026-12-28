"""Train-only rejection of captions and likely artboards, using localized RGB ridges."""
from identify import *

def marks(image,a):
    y,x=np.nonzero(a>127)
    m=a>30
    rgb=image.astype('f4')
    black=float((rgb.max(2)<4).mean());white=float((rgb.min(2)>251).mean())
    patches=[]
    base=nd.uniform_filter(rgb,(5,5,1))
    detail=np.max(abs(rgb-base),axis=2)
    delta=abs(np.diff(rgb,axis=1)).max(2);dx=np.pad(delta,((0,0),(0,1)))
    crisp=(dx>16)&(detail>12)&~m
    # Horizontal runs of repeating tiny strokes in periphery. Opposite band ratio gives locality.
    edge=(Y<13)|(Y>114)|(X<29)|(X>162)
    h=nd.uniform_filter(crisp.astype('f4'),(5,30),mode='constant')
    exterior=nd.uniform_filter(crisp.astype('f4'),(15,30),mode='constant')
    cover=nd.uniform_filter(m.astype('f4'),(5,30),mode='constant')
    peak=h/(.1+exterior-.333*h)
    valid=(cover<.1)&edge&(X>=15)&(X<=176)&(Y>=2)&(Y<=125)
    streak=float(np.max(peak*valid))
    # Sharp fully saturated foreground-colored annotations against non-petal borders.
    hue=(rgb[:,:,0]-np.maximum(rgb[:,:,1],rgb[:,:,2]))
    red=float(nd.uniform_filter(((hue>50)&~m).astype('f4'),(6,56),mode='constant')[((Y<9)|(Y>=119))&(X>27)&(X<164)].max())
    # Very small signatures are often just 2px tall at 192px.
    fg=np.maximum(0,np.min(rgb-base,axis=2))
    fine=((fg>16)&(~m)).astype('f4')
    sub=nd.uniform_filter(fine,(3,24),mode='constant')
    sides=nd.uniform_filter(fine,(13,24),mode='constant')-sub*(3/13)
    small=float(np.max(sub/(.045+sides)*valid))
    return dict(black=black,white=white,streak=streak,redBorder=red,fineLine=small)

def reject(r):
    if r['black']>.26 or r['white']>.15 or r['streak']>3.4 or r['fineLine']>5.6:return 'overlay'
    if r['redBorder']>.9 and r['category']=='roses':return 'ribbon'

def run():
    train,X=source()
    p=dst/'clean'
    rows=list(map(json.loads,(p/'ranked.jsonl').read_bytes().splitlines()))
    alphas=np.load(p/'alpha.npy',mmap_mode='r')
    tags=[]
    for r in rows:
        assert r['index'] in train
        metrics=marks(X[r['index']],alphas[r['maskIndex']])
        tags.append(dict(index=r['index'],**metrics,problem=reject({**r,**metrics})))
    print(len(tags),collections.Counter(r['problem'] for r in tags))
    write(p/'screen.json',tags)
if __name__=='__main__':run()
