"""Extract downward stem controls and color observations from training photographs."""
from blend import *
from scipy import ndimage as nd
from freeze import artifacts
import sys

def trace(image,a,row):
    x,y,r=(row[k]for k in ('cx','cy','radius'))
    first=max(1,round(y+.45*r))
    if first>106:return
    yy=np.arange(first,128)
    rgb=image[first:].astype('f4')
    occ=a[first:]>42
    R,G,B=rgb.transpose(2,0,1)
    # Green, ochre, yellow-green and shadowed stalks. Avoid neutral high lights.
    color=sat((G-B+7)/26)*sat((G-R+37)/27)*sat((G-13)/31)
    if color.mean()<.012:return
    widths=np.array([2,3,4,5,6,8,10,12],dtype='f4')
    responses=[]
    for w in widths.astype(int):
        t=nd.uniform_filter1d(rgb,max(1,w-1),axis=1)
        k=int(np.ceil(w*.77))
        l=np.roll(t,k,axis=1);u=np.roll(t,-k,axis=1)
        lo=t-l;hi=t-u
        dl=np.sqrt((lo**2).mean(2));dr=np.sqrt((hi**2).mean(2))
        coherent=((lo*hi).mean(2)/(dl*dr+1)).clip(-1,1)
        strength=np.minimum(dl,dr)
        # Paired flanks, both distinct from the interior, reward a narrow ridge.
        jitter=np.abs(t-rgb).mean(2)
        density=nd.uniform_filter1d(color,max(1,w-1),axis=1)
        response=(.43+.57*density)*(.66+.34*coherent)*sat((strength-5)/37)*np.exp(-jitter/30)
        response*=np.minimum(1,7./w)**.22
        response[:,:k+1]=response[:,-k-1:]=0
        response[occ]=0
        responses.append(response)
    score=np.stack(responses)
    # Joint line/width search. Constrain the extension toward the flower centroid.
    slopes=np.linspace(-.6,.6,31)
    offsets=np.arange(-min(17,round(r*.57)),min(17,round(r*.57))+1,2)
    m,t=np.meshgrid(slopes,offsets)
    xx=np.rint(x+t.ravel()[:,None]+(yy-y-.60*r)*m.ravel()[:,None]).astype('i4')
    xx=np.clip(xx,1,190)
    iy=np.arange(len(yy))[None,:]
    visible=~occ[iy,xx]
    count=visible.sum(1)
    if count.max()<18:return
    weight=1/np.maximum(18,count)
    base=score[:,iy,xx]
    ridge=base.sum(2)*weight
    consistency=(base>.19).sum(2)*weight
    green=(visible*color[iy,xx]).sum(1)*weight
    root=(occ[:max(4,int(r*.38))].sum(0))
    attached=(root[xx[:,0]]>1)
    prior=np.minimum(1,count/40)**.32*np.exp(-.38*(t.ravel()/r)**2)
    support=(ridge*.61+consistency*.39)*(.54+.46*green)*prior*attached*(count>=18)
    k,i=np.unravel_index(support.argmax(),support.shape)
    if support[k,i]<.16:return
    expected=xx[i]
    line=np.arange(-2,3)[:,None]+expected[None,:]
    line=np.clip(line,0,191)
    # Refine against true horizontal flanks within two pixels of the centerline.
    local=score[:,iy,line]
    local=nd.uniform_filter1d(local,5,axis=2,mode='nearest')
    local-=.025*np.abs(np.arange(-2,3)[None,:,None])
    local-=.027*np.abs(widths[:,None,None]-widths[k])
    out=local.reshape(-1,len(yy)).argmax(0)
    pathx=nd.gaussian_filter1d((expected+out%5-2).astype('f4'),1.65)
    diameter=nd.gaussian_filter1d(widths[out//5],2.3)
    ix=np.rint(pathx).astype('i4').clip(0,191)
    hits=occ[np.arange(len(yy)),ix]
    visible=np.flatnonzero(~hits)
    if len(visible)<18:return
    j=int(visible[0])
    if j<1 or hits[j:].mean()>.12:return
    if len(yy)-j<18 or yy[j]-y<.50*r:return
    sample=rgb[np.arange(len(yy)),ix]
    hue=color[np.arange(len(yy)),ix]
    conf=score[out//5,np.arange(len(yy)),ix]
    if hue[j:].mean()<.39:return
    if np.mean(conf[j:]>.21)<.33:return
    if conf[j:j+8].mean()<.10 or conf[-9:].mean()<.10:return
    jump=np.mean(abs(np.diff(sample[j:],axis=0)),axis=1)
    if np.percentile(jump,90)>32:return
    # Reject trackers whose foreground abruptly switches colors in the middle.
    span=np.mean(np.std(sample[j:],axis=0))
    if span>44:return
    margin=.48
    mask=sat((diameter[:,None]*.5-np.abs(np.arange(192)[None,:]-pathx[:,None]))/.78+margin)
    mask*=1-a[first:]/255
    alpha=np.zeros_like(a)
    alpha[first:]=np.rint(255*mask).astype('u1')
    path=[[round(float(pathx[k]),3),int(yy[k]),round(float(diameter[k]),3)]for k in range(j,len(yy))]
    c=np.median(sample[j:],axis=0)
    outscore=float(support[k,i])*math.exp(-max(0.,float(span)-17)*.021)
    field=np.mean(image[0:round(y+r*.4)].astype('f4'),axis=(0,1))
    return dict(score=outscore,path=path,attachY=int(yy[j]),attachX=float(pathx[j]),diameter=float(np.median(diameter[j:])),
        length=len(path),slope=float(m.ravel()[i]),green=float(hue[j:].mean()),flank=float(conf[j:].mean()),rgb=[int(v)for v in c],
        colorStd=float(span),backdrop='sky' if field[2]-field[1]>10 else 'garden' if field[1]-field[2]>8 else 'mixed'),alpha

def find():
    train,x=source()
    seen=set();candidates=[];p=dst/'stemstudy';p.mkdir(exist_ok=True)
    for loc in [dst/'v2',dst/'full',dst/'ring',dst/'clean']:
        rows,alpha=load(loc)
        for r in rows:
            ix=r['index']
            if ix in seen or r.get('problem') or r['reject'] or r['score']<.17:continue
            if r['cy']+r['radius']>115 or r['cy']<15 or r['radius']<19:continue
            assert ix in train
            a=alpha[r['maskIndex']]
            image=x[ix]
            if edgeprint(image,a)>.185:continue
            pick=trace(image,a,r)
            if pick:
                seen.add(ix)
                info,b=pick
                detail={k:r[k]for k in ('category','cx','cy','radius','cropScale','theta','owner','index','keySource','credit','pixelsSHA','license','originalSHA','split','key')}
                info.update(detail,flowerScore=r['score'],flowerSource=loc.name,flowerMaskIndex=r['maskIndex'],flowerAlphaSHA=digest(a),
                            alphaSHA=digest(b),maskIndex=len(candidates))
                candidates.append((info,b,a))
        print(loc.name,len(candidates),flush=True)
    if not candidates:return
    rows=[r for r,a,b in candidates]
    np.save(p/'alpha.npy',np.stack([a for r,a,b in candidates]))
    np.save(p/'bloom.npy',np.stack([b for r,a,b in candidates]))
    (p/'ranked.jsonl').write_bytes(''.join(json.dumps(r)+'\n'for r in rows).encode())
    print(collections.Counter(r['category'] for r in rows),np.quantile([r['score']for r in rows],[0,.25,.5,.75,1]))
if __name__=='__main__':find()
