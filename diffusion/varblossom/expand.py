"""Independent proposals for close-ups from crowded frames using peak competition.
All diagnostic, proposal, matte and calibration files stay on the research drive.
"""
from identify import *
from scipy.spatial import ConvexHull
from screen import marks, reject
from segment import markscore

def prior(image,q,c,key,hist):
    r,g,b=image.astype('f4').transpose(2,0,1)
    affinity=q[key]
    if key=='rose':
        # Pink, mauve, red and orange petals. Limit hue leakage onto soil.
        rose=sat((r-g-11)/33)*sat((r-b+45)/67)*sat((r-40)/69)
        affinity=np.maximum(rose*.9,affinity)
    s=.80*affinity+.20*hist[bins(image)]
    if c=='daisy':
        s=np.maximum(s,q['gold']*.75)
    return s.astype('f4')

def regions(s,c,key):
    smooth=nd.gaussian_filter(s,1.07 if key!='puff' else 1.9)
    threshold=.49 if key=='gold' else .42
    tissue=smooth>threshold
    if tissue.sum()<790:return
    h=3 if c=='sunflowers' else 1
    joined=nd.binary_closing(tissue,cross,iterations=h)
    filled=nd.binary_fill_holes(joined)
    # Large flower discs may contain dark seeds. Local maxima compete for material.
    d=nd.distance_transform_edt(filled)
    if d.max()<9:return
    sg=nd.gaussian_filter(d,1.28)
    peaks=(sg==nd.maximum_filter(sg,17))&(sg>7.5)
    yy,xx=np.where(peaks)
    order=np.argsort(-sg[yy,xx])
    anchors=[]
    for j in order:
        x,y,p=int(xx[j]),int(yy[j]),float(sg[yy[j],xx[j]])
        if any(np.hypot(xx-x,yy-y)<1.02*max(p,pp) for xx,yy,pp in anchors):continue
        anchors.append((x,y,p))
        if len(anchors)>=12:break
    if not anchors:return
    if len(anchors)>1:
        best=np.full(X.shape,1e8,dtype='f4');choice=np.zeros(X.shape,'u1')
        for j,(x,y,p) in enumerate(anchors):
            dist=((X-x)**2+(Y-y)**2)/(p**.8)
            active=dist<best
            choice[active]=j
            best[active]=dist[active]
    for j,(x,y,p) in enumerate(anchors[:3]):
        if p<9 or abs(x-95.5)>67 or abs(y-63.5)>52:continue
        inside=filled&(choice==j) if len(anchors)>1 else filled
        labels,n=nd.label(inside,cross)
        take=labels==labels[y,x]
        if not labels[y,x] or take.sum()<800 or take.sum()>14500:continue
        # Recondition on local principal colors and re-grow the petal boundary.
        radial=np.hypot(X-x,Y-y)/p
        area=nd.maximum_filter(take,7)
        left=area&~take
        if left.sum()==0:continue
        clipped=(filled&left).sum()/left.sum()
        if clipped>.195:continue
        # Reject regions whose estimated size depends on a hard crop.
        out=(radial>2.65)&take
        if out.sum()>.034*take.sum():continue
        tissuePad=nd.maximum_filter(take,5)
        if len(anchors)>1:tissuePad&=(choice==j)
        core=nd.minimum_filter(take,5)
        blob=tissuePad&((s>.46)|((smooth>.28)&take)|core)
        blob=nd.binary_closing(blob,cross)
        v,n=nd.label(blob,cross)
        if not v[y,x]:continue
        blob=nd.binary_fill_holes(v==v[y,x])
        yield blob,p,clipped

def inspect(image,q,c,key,s,blob,p,clipped):
    geom=geometry(blob)
    radius=geom['radius'];rho=geom['radial']
    if not 19<radius<69 or rho>.285 or geom['density']<.42:return
    x=geom['cx'];y=geom['cy']
    if abs(x-95.5)>65 or abs(y-63.5)>47:return
    d=np.hypot(X-x,Y-y)/radius
    core=d<.45
    mid=d<.7
    if blob[core].mean()<.965 or blob[mid].mean()<.78:return
    far=float(blob[d>1.29].sum()/blob.sum())
    if far>.013:return
    clip=max(blob[1].sum(),blob[-2].sum(),blob[:,1].sum(),blob[:,-2].sum())/(2*radius)
    if clip>.32:return
    yy,xx=np.nonzero(blob)
    hull=ConvexHull(np.column_stack((xx,yy)))
    solid=min(1.,float(blob.sum()/max(1,hull.volume)))
    if solid<(.61 if c in ('daisy','sunflowers') else .78 if c in ('roses','tulips') else .66):return
    ring=blob&(d>.54)
    dc=float(q['gold'][core].mean());gc=float(q['gold'][ring].mean())
    style=float(s[ring].mean());rich=float(s[blob].mean())
    if c=='sunflowers':
        if gc<.57 or dc>.66 or gc-dc<.19:return
    elif c=='daisy':
        if dc<.28 or gc>.25 or q['ivory'][ring].mean()<.40:return
    elif c=='roses':
        if q['rose'][blob].mean()<.67 or dc>.47:return
    elif c=='tulips':
        if rich<.655 or style<.53 or rho>.258:return
    elif c=='dandelion':
        if rich<.55 or style<.45 or rho>.195:return
    if (c=='tulips' or c=='roses') and p/radius<.47:return
    ins=blob&~nd.minimum_filter(blob,5)
    ous=nd.maximum_filter(blob,5)&~blob
    contrast=float(s[ins].mean()-s[ous].mean())
    if contrast<.235:return
    rim=s[(d>1.06)&(d<1.31)]
    if not len(rim):return
    near=float(rim.mean())
    if near>.54:return
    rgb=image[blob].astype('f4')
    green=float((rgb[:,1]>np.maximum(rgb[:,0],rgb[:,2])+14).mean())
    if green>.06:return
    texture=abs(q['y']-nd.gaussian_filter(q['y'],1.25))
    inner=float(texture[blob&mid].mean());outside=float(texture[~blob].mean())
    if inner<.74 or inner>(26 if key=='puff' else 16):return
    if c in ('tulips','roses') and inner>11.5:return
    boundary=float(texture[ins].mean())
    if boundary<3.2:return
    # Source format stays native RGB. Only alpha is estimated.
    blur=nd.gaussian_filter(blob.astype('f4'),1.0 if key=='puff' else .70)
    alpha=np.rint(255*sat(blur+.80*blur*(1-blur)*(2*s-1))).astype('u1')
    if key=='puff':
        alpha=np.rint(alpha*(.63+.37*sat((1.16-d)*3+s*.75))).astype('u1')
    # Centroid distance, multi-peak contact, irregularity and visual isolation.
    center=math.exp(-((x-95.5)/58)**2-((y-63.5)/42)**2)
    geometryQ=math.exp(-max(0,rho-(.155 if c=='tulips' else .095))*3.25-1.7*clip)
    isolation=math.exp(-4*clipped-3*green-3*far-1.65*max(near-.1,0))
    focus=min(1,inner/3.2)**.3*min(1,boundary/15.)**.38*min(1,inner/(outside+.5))**.13
    size=min(1,(radius/38)**1.1)
    score=(.62+.38*center)*(.38+.62*geometryQ)*isolation*focus*size*(.45+.55*min(1.,contrast/.51))
    if c=='sunflowers': score*=.64+.36*min(1.,(gc-dc)/.49)
    if c=='daisy': score*=.58+.42*min(1.,dc/.75)
    if c=='roses': score*=.54+.46*float(q['rose'][blob].mean())
    return dict(score=float(score),**geom,key=key,peak=p/radius,clip=float(clip),boundary=contrast,texture=inner,green=green,disk=dc,pollen=gc,petal=style,
                contact=float(clipped),tail=far,solid=solid,nearby=near,rich=rich),alpha

def expand():
    train,data=source()
    base=dst/'pilot';path=dst/'full';path.mkdir(exist_ok=True)
    with np.load(base/'posterior.npz') as h:model=dict(h)
    accepted=[];alpha=[];start=time.monotonic()
    for i,(ix,r) in enumerate(train.items()):
        image=data[ix]
        assert digest(image)==r['resized']
        c=r['category']
        q=maps(image)
        pool=[]
        for key in groups[c] if c!='daisy' else ['ivory']:
            s=prior(image,q,c,key,model[c+'_'+key])
            for blob,p,clipped in regions(s,c,key):
                out=inspect(image,q,c,key,s,blob,p,clipped)
                if out:pool.append(out)
        if pool:
            best,a=max(pool,key=lambda x:x[0]['score'])
            if best['score']<.095:continue
            raw=marks(image,a)
            metric=markscore(q,a>127)
            tag=reject({**raw,'category':c})
            best.update(**raw,problem=tag,reject='text' if metric>=6 else None,text=metric)
            best.update(category=c,index=ix,split='train',owner=r['owner'],maskIndex=len(accepted),alphaSHA=digest(a),
                        keySource=r['key'],credit=r['credit'],originalSHA=r['sha256'],pixelsSHA=r['resized'],license=r['license'])
            accepted.append(best);alpha.append(a)
        if i%500==499:print('frames',i+1,'candidates',len(accepted),round(time.monotonic()-start,2),'s',flush=True)
    np.save(path/'alpha.npy',np.stack(alpha))
    (path/'ranked.jsonl').write_bytes(''.join(json.dumps(r)+'\n'for r in accepted).encode())
    for c in CATS:
        pool=sorted([r for r in accepted if r['category']==c and not r['problem'] and not r['reject']],key=lambda r:-r['score'])
        print(c,len(pool),'free of marks',[(j,round(pool[j]['score'],3))for j in [0,10,20,30,40,50,70,100] if j<len(pool)],flush=True)
if __name__=='__main__':expand()
