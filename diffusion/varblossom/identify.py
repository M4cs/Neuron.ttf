"""Train-only petal proposals, geometric assessment and a class conditional color model."""
from inputs import *
from scipy import ndimage as nd
import math,time
Y,X=np.indices((128,192),dtype='f4')
cross=np.ones((3,3),'u1')
CATS=['sunflowers','daisy','dandelion','roses','tulips']
groups={'sunflowers':['gold'],'daisy':['ivory','rose'],'dandelion':['gold','puff'],'roses':['rose'],'tulips':['rose','gold']}
def sat(x):return x.clip(0,1)
def maps(x):
    r,g,b=x.astype('f4').transpose(2,0,1)
    y=.26*r+.60*g+.14*b
    a=np.maximum(np.maximum(r,g),b);dark=np.minimum(np.minimum(r,g),b);spread=a-dark
    gold=sat((np.minimum(r,g)-b-12)/50)*sat((r-g+20)/26)*sat((r-46)/63)*sat((g-26)/48)
    rose=sat((r-g-10)/44)*sat((r-b+8)/42)*sat((r-44)/46)
    ivory=sat((dark-81)/89)*sat((89-spread)/60)
    puff=sat((dark-57)/76)*sat((70-spread)/48)
    return dict(gold=gold,rose=rose,ivory=ivory,puff=puff,y=y)
def propose(c,q):
    candidates=[]
    for key in groups[c]:
        affinity=q[key]
        a=nd.gaussian_filter(affinity,2.3 if key=='puff' else 1.45)
        v=.30 if key in ('ivory','puff') else .39
        z,n=nd.label(a>v,cross)
        sizes=np.bincount(z.ravel())[1:]
        if not n or sizes.max()<405:continue
        i=sizes.argmax()+1
        m=z==i;ys,xs=np.where(m)
        w=int(xs.max()-xs.min()+1);h=int(ys.max()-ys.min()+1)
        if w<21 or h<19 or w>167:continue
        principal=int(sizes.max())
        rival=int(np.partition(sizes,-2)[-2]) if n>1 else 0
        purity=principal/(sizes.sum()+rival*1.5)
        mx,my=(xs.min()+xs.max())*.5,(ys.min()+ys.max())*.5
        edge=2*(float(np.mean(m[0]))+float(np.mean(m[-1])))+float(np.mean(m[:,0]))+float(np.mean(m[:,-1]))
        closeness=math.exp(-((mx-95.5)/55)**2-((my-63.5)/35)**2)
        size=min(1,(w*h/4900)**.6)
        score=purity**.85*(.38+.62*closeness)*size*math.exp(-edge*1.8)
        mask=nd.binary_fill_holes(nd.binary_closing(m,cross,iterations=2))
        if c in ('sunflowers','daisy','dandelion'):
            # Include the disc surrounded by disjoint petals.
            dx=(X-mx)/max(w,1);dy=(Y-my)/max(h,1)
            fill=dx*dx+dy*dy<.044
            seed=fill|mask
            labels,n=nd.label(seed,cross)
            keep=labels[int(my),int(mx)]
            if keep and np.count_nonzero(labels==keep)>mask.sum():mask=labels==keep
        candidates.append((score,mask,dict(key=key,purity=float(purity),edge=edge,w=w,h=h,preScore=float(score),rival=float(rival/principal))))
    if not candidates:return None
    return max(candidates,key=lambda x:x[0])[1:]
def geometry(m):
    y,x=np.where(m)
    cx=x.mean();cy=y.mean()
    r=np.hypot(x-cx,y-cy)
    radius=float(np.quantile(r,.95))
    bins=np.floor((np.arctan2(y-cy,x-cx)+np.pi)*(48/(2*np.pi))).astype('i4')%48
    rim=np.zeros(48);np.maximum.at(rim,bins,r)
    radial=float(rim.std()/max(1,rim.mean()))
    density=float((r<=radius).sum()/(math.pi*max(1,radius**2)))
    theta=.5*math.atan2(2*np.mean((x-cx)*(y-cy)),np.mean((x-cx)**2-(y-cy)**2))
    bd=np.array([x.min(),y.min(),191-x.max(),127-y.max()])
    return dict(cx=float(cx),cy=float(cy),radius=radius,theta=theta,cropScale=46/max(radius,1),radial=radial,density=density,margin=int(bd.min()))
def score_mask(c,q,m,d):
    w=geometry(m)
    x=w['cx'];y=w['cy'];r=w['radius']
    if r<15 or r>82:return 0.,w
    pct=q[d['key']][m].mean()
    roundness=math.exp(-max(0,w['radial']-(.10 if c!='tulips' else .22))*3)
    filled=min(1,w['density']/.79)
    centering=math.exp(-((x-95.5)/56)**2-((y-63.5)/37)**2)
    size=math.exp(-((r-45)/39)**2)
    contrast=abs(q['y'][m].mean()-q['y'][~m].mean())
    low=nd.gaussian_filter(q['y'],1.2)
    focus=np.minimum(1,np.abs(q['y'][m]-low[m]).mean()/4.0)
    disc=0.
    if c in ('sunflowers','daisy','dandelion'):
        center=(X-x)**2+(Y-y)**2<(.42*r)**2
        if c=='sunflowers':disc=1-q['gold'][center].mean()
        elif c=='daisy':disc=q['gold'][center].mean()
        else:disc=pct
    else:disc=pct
    value=(.24+.76*d['purity'])*(.4+.6*centering)*(.3+.7*roundness)*(.6+.4*size)*(.37+.63*filled)
    value*=math.exp(-1.4*d['edge'])*(.65+.35*focus)*(.6+.4*float(pct))*(.74+.26*float(disc))*(.85+.15*min(1,float(contrast)/55))
    w.update(petal=float(pct),focus=float(focus),disc=float(disc),contrast=float(contrast))
    return float(value),w
def bins(x):
    x=x.astype('u2')>>4
    return x[:,:,0]*256+x[:,:,1]*16+x[:,:,2]
def fit(train,data):
    rows=[];masks=[];t=time.perf_counter()
    for k,(i,rec) in enumerate(train.items()):
        image=data[i]
        assert digest(image)==rec['resized']
        q=maps(image)
        c=rec['category']
        p=propose(c,q)
        if p is None:continue
        m,d=p;score,w=score_mask(c,q,m,d)
        if score<=.02:continue
        rows.append(dict(category=c,index=i,split='train',owner=rec['owner'],score=score,maskIndex=len(rows),**d,**w))
        masks.append(m)
        if len(rows)%200==0:print('Proposals',len(rows),'after',k+1,'train samples',round(time.perf_counter()-t,2),'s',flush=True)
    m=np.stack(masks)
    p=dst/'pilot';p.mkdir(exist_ok=True)
    write(p/'rows.json',rows);np.save(p/'masks.npy',m)
    hist={}
    for c in CATS:
        for key in groups[c]:
            pool=sorted([r for r in rows if r['category']==c and r['key']==key],key=lambda r:-r['score'])
            print(c,key,len(pool),'scores',[(h,round(pool[h]['score'],3)) for h in [0,10,30,60,100,150] if h<len(pool)],flush=True)
            fg=np.zeros(4096);bg=np.zeros(4096)
            for rec in pool[:max(10,min(100,len(pool)//2))]:
                if rec['purity']<.48:continue
                a=bins(data[rec['index']]);mask=m[rec['maskIndex']]
                fg+=np.bincount(a[mask],minlength=4096)/mask.sum()
                bg+=np.bincount(a[~mask],minlength=4096)/(~mask).sum()
            fg=nd.gaussian_filter(fg.reshape(16,16,16),.8).ravel()+.0004
            bg=nd.gaussian_filter(bg.reshape(16,16,16),.8).ravel()+.0004
            hist[c+'_'+key]=fg/(fg+bg)
    np.savez_compressed(p/'posterior.npz',**hist)
if __name__=='__main__':fit(*source())
