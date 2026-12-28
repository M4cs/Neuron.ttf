"""Class-aware foreground estimate. No image IDs or labels outside train enter selection."""
from identify import *
from scipy.spatial import ConvexHull
from collections import Counter
def markscore(q,mask):
    y=q['y']
    # Aligned high-contrast text-like components in the outer bands.
    avg=nd.uniform_filter(y,7)
    ink=((y-avg>55)&(y>174))|((avg-y>60)&(y<65))
    ink&=(~mask)&((Y<27)|(Y>101)|(X<21)|(X>170))
    a,n=nd.label(ink,cross)
    fig=[]
    for j,k in nd.find_objects(a):
        h=j.stop-j.start;w=k.stop-k.start
        if 2<=h<=14 and 1<=w<=13 and w<2.6*h and w*h>=4:
            fig.append((j.stop,k.start,h,w))
    if len(fig)<5:return 0
    score=0
    for base,x,hh,ww in fig:
        z=[(v,w) for j,v,h,w in fig if abs(j-base)<=1 and x<=v<x+51 and abs(h-hh)<max(3,hh*.62)]
        if len(z)<=score:continue
        z=sorted(z);previous=x;n=0
        for u,w in z:
            if u-previous>7:break
            previous=u+w;n+=1
        score=max(score,n)
    return score

def refine(image,m,q,r,model):
    c=r['category'];k=r['key'];color=bins(image)
    hist=model[c+'_'+k]
    region=nd.gaussian_filter(m.astype('f4'),1.4)
    seed=region>.9;wall=region<.01
    a=np.bincount(color[seed],minlength=4096)/(seed.sum()+1)
    b=np.bincount(color[wall],minlength=4096)/(wall.sum()+1)
    a=nd.gaussian_filter(a.reshape(16,16,16),.68).ravel()+.00005
    b=nd.gaussian_filter(b.reshape(16,16,16),.68).ravel()+.00005
    local=a/(a+b)
    # Spatial region propagated via independent weak color labels.
    prior=q[k]
    hue=hist[color].astype('f4')*.26+local[color].astype('f4')*.38+prior*.36
    margin=nd.maximum_filter(m,9)
    radial=np.hypot(X-r['cx'],Y-r['cy'])/r['radius']
    cand=margin&((hue>.57)|((region>.33)&(hue>.42))|((region>.75)&(hue>.17))|((radial<.48)&m))
    cand=nd.binary_closing(cand,cross)
    z,n=nd.label(cand,cross)
    counts=np.bincount(z[m],minlength=n+1);counts[0]=0
    if not counts.max():return
    blob=z==int(counts.argmax())
    blob=nd.binary_fill_holes(blob)
    geom=geometry(blob)
    w,r0=geom['radius'],r['radius']
    if w/r0<.72 or w/r0>1.3:return
    y,x=np.nonzero(blob)
    hull=ConvexHull(np.column_stack((x,y)))
    solid=min(1.,float(blob.sum()/max(1,hull.volume)))
    dist=np.hypot(X-geom['cx'],Y-geom['cy'])/w
    inner=(dist<.42)&blob
    outer=(dist>.53)&blob
    if inner.sum()<25 or outer.sum()<80:return
    # Exclude daisy close-ups where only the yellow disc was detected.
    core=float(q['gold'][inner].mean())
    fringe=float(q['gold'][outer].mean())
    if c=='daisy' and fringe>.36:return
    if c=='daisy' and k=='rose' and core<.12:return
    if c=='sunflowers' and core>.76:return
    # Exclude disconnected heads and highly elongated or merged components.
    if solid<(.57 if c in ('sunflowers','daisy') else .65):return
    if geom['density']<.44 or geom['radial']>.40:return
    if r['purity']<.19 or r['rival']>.80:return
    if geom['radius']<18 or geom['radius']>72:return
    if abs(geom['cy']-63.5)>48 or abs(geom['cx']-95.5)>74:return
    clipped=max(blob[1].sum(),blob[-2].sum(),blob[:,1].sum(),blob[:,-2].sum())/(w*2)
    if clipped>.55:return
    # Confidence uses actual color separation at the boundary and a local contrast statistic.
    ero=nd.minimum_filter(blob,5);pad=nd.maximum_filter(blob,5)
    inside=blob&~ero;outside=pad&~blob
    if not outside.any():return
    contrast=float(hue[inside].mean()-hue[outside].mean())
    if contrast<.022:return
    text=markscore(q,blob)
    if text>=6:return
    # Retain natural internal texture and translucent, subpixel edges.
    blur=nd.gaussian_filter(blob.astype('f4'),.72 if k!='puff' else 1.0)
    matte=sat(blur+.62*blur*(1-blur)*(2*hue-1))
    if k=='puff':
        matte*=.62+.38*sat((1.08-dist)*4+q['puff']*.63)
    matte=np.maximum(matte,.16*hue*nd.maximum_filter(blob,3))
    alpha=np.rint(255*matte).astype('u1')
    # Color subclasses are descriptors, never selection by record number.
    colors=image[outer].astype('f4')
    rr,gg,bb=np.median(colors,axis=0)
    red=float(sat((rr-gg)/70)*sat((rr-bb)/95))
    center=math.exp(-.5*((geom['cx']-95.5)/42)**2-.5*((geom['cy']-63.5)/32)**2)
    size=math.exp(-.5*((w-44)/23)**2)
    circle=math.exp(-max(0,geom['radial']-.11)*3)
    completeness=(.3+.7*min(1,solid/.86))*(.6+.4*min(1,geom['density']/.79))*math.exp(-2.2*clipped)
    centerQuality=.7+.3*core if c=='daisy' else .64+.36*(1-core) if c=='sunflowers' else 1
    style=.62+.38*red if c=='roses' else (.82+.18*red if c=='tulips' else 1)
    score=(.25+.75*r['purity'])*(.58+.42*center)*(.33+.67*size)*(.48+.52*circle)*completeness
    score*=(.46+.54*min(1,contrast/.35))*(.4+.6*r['focus'])*centerQuality*style
    if score<.065:return
    return dict(r,**geom,solid=solid,clip=float(clipped),boundary=contrast,red=red,disk=core,pollen=fringe,
                confidence=float(score),score=float(score),text=text),alpha
def run():
    train,data=source()
    base=dst/'pilot'
    proposals=read(base/'rows.json')
    masks=np.load(base/'masks.npy',mmap_mode='r')
    with np.load(base/'posterior.npz') as h:model=dict(h)
    items=[];alphas=[];start=time.monotonic()
    for i,r in enumerate(proposals):
        if r['index'] not in train:raise ValueError('Forbidden row')
        image=data[r['index']]
        result=refine(image,masks[r['maskIndex']],maps(image),r,model)
        if result:
            info,alpha=result
            info['maskIndex']=len(items)
            items.append(info);alphas.append(alpha)
        if i%400==399:print(i+1,len(items),round(time.monotonic()-start,1),flush=True)
    p=dst/'first';p.mkdir(exist_ok=True)
    out=sorted(items,key=lambda r:(CATS.index(r['category']),-r['score']))
    np.save(p/'alpha.npy',np.stack(alphas))
    (p/'ranked.jsonl').write_bytes(''.join(json.dumps(r)+'\n' for r in out).encode())
    for c in CATS:
        pool=[v for v in out if v['category']==c]
        print(c,len(pool),dict(Counter(r['key'] for r in pool)),[(i,round(pool[i]['score'],3))for i in [0,30,60,90,120,150] if i<len(pool)])
if __name__=='__main__':run()
