"""Predeclared CPU-only diagnostics for offline photo samples, with test read guard."""
from pathlib import Path
import hashlib,json,os
for lib in ('OPENBLAS','MKL','OMP'):os.environ[lib+'_NUM_THREADS']='1'
import numpy as np
from proof import BASE, PETALS, C
FLOWERS=BASE.parent/'flowers'
COMMONS=BASE.parent/'pd12'/'ready'
sha=lambda b:hashlib.sha256(np.ascontiguousarray(b) if isinstance(b,np.ndarray) else b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def dump(p,o):
    data=(json.dumps(o,indent=1,sort_keys=True)+'\n').encode()
    pending=p.with_suffix(p.suffix+'.tmp')
    pending.write_bytes(data)
    os.replace(pending,p)
def frozen():
    state=read(BASE/'frozen.json')
    assert sha((BASE/'teacher.pt').read_bytes())==state['teacher']
    return state
def classes():
    names=tuple(read(BASE/'provenance.json')['classes'])
    assert names[:5]==C and len(names)>5
    return names
def ref(split):
    # Metadata is checked on every call, held pixels require a frozen model hash.
    if split=='test':frozen()
    elif split!='train':raise ValueError(split)
    origin=read(BASE/'provenance.json')['training']
    names=classes();data=[];rows=[]
    for group,path in (('flowers',FLOWERS),('commons',COMMONS)):
        rec=origin[group]
        for key in ('rows','index'):assert sha((path/(key+'.json')).read_bytes())==rec[key]
        for key,digest in rec['credits'].items():
            fn=BASE/(('tf-' if group=='flowers' else 'commons-')+key)
            assert sha(fn.read_bytes())==sha((path/key).read_bytes())==digest
        part=[r for r in read(path/'rows.json') if r['split']==split]
        ids=[r['index'] for r in part]
        if split=='train':assert ids==rec['trainIds']
        else:assert not set(ids)&set(rec['trainIds'])
        raw=np.load(path/'pixels.npy',mmap_mode='r',allow_pickle=False)
        for i in range(0,len(ids),128):
            native=raw[ids[i:i+128]]
            assert all(sha(x)==r['resized'] for x,r in zip(native,part[i:i+128]))
            data.append(pool(native,2))
        rows.extend(dict(r,dataset=group,cluster=group+'/'+str(r['owner' if group=='flowers' else 'group'])) for r in part)
    return rows,np.asarray([names.index(r['category']) for r in rows]),np.concatenate(data)
def pool(z,factor):
    n,h,w,c=z.shape
    return z.reshape(n,h//factor,factor,w//factor,factor,c).mean((2,4),dtype=np.float32)
def unit(v):
    return v/np.maximum(np.sqrt((v*v).sum(1,keepdims=True)),1e-6)
def exact_rmse(q,d,batch=32):
    """Exhaustive argmin in float32, reporting exact direct residual for each winner."""
    n=len(q)
    x=q.reshape(n,-1).astype('f',copy=False)
    y=np.ascontiguousarray(d.reshape(len(d),-1),dtype=np.float32)
    b2=np.einsum('ij,ij->i',y,y)
    out=[]
    for k in range(0,n,batch):
        # Query norm is constant for every candidate.
        a=x[k:k+batch]
        out.append((b2[None,:]-2*(a@y.T)).argmin(1))
    i=np.concatenate(out)
    return i,np.sqrt(np.mean((x-y[i])**2,axis=1,dtype=np.float64))
def nearest(q,train,*,flips=True):
    """At both scales, report the best unmodified photo, plus a separate reflection check."""
    pairs={}
    for key,src,tgt in [('thumb',pool(q,4),pool(train,4)),('native',q,train)]:
        i,d=exact_rmse(src,tgt)
        pairs[key]=i,d
        if flips:
            j,e=exact_rmse(src[:,:,::-1,:],tgt)
            pairs[key+'Either']=np.where(d<=e,i,j),np.minimum(d,e)
    return pairs
def summary(v):
    v=np.asarray(v)
    return {name:round(float(n),4) for name,n in zip(('min','p01','p10','p50','p90','max','mean'),[*np.quantile(v,[0,.01,.1,.5,.9,1]),v.mean()])}
def stats(q,y,labs,res):
    out={}
    for key,(i,d) in res.items():
        out[key]=dict(rmse=summary(d),zero=int((d<1e-4).sum()),sameClass=round(float((y==labs[i]).mean()),5),
                    uniqueNearest=int(len(np.unique(i))),uniqueFraction=round(len(np.unique(i))/len(i),5))
    return out
def region_hist(codes,weights,bins,region,count):
    """Each global or regional descriptor uses square-rooted counts and unit length."""
    n,h,w=codes.shape
    z=(codes+bins*(region[None]+count*np.arange(n)[:,None,None])).ravel()
    a=np.bincount(z,weights=weights.ravel(),minlength=n*bins*count).reshape(n,-1)
    return unit(np.sqrt(a).astype('f'))
def describe(x):
    """Flat reference features only. No learned image encoder or external weights.
    Group A hue/achromatic spatial histograms, B luminance-gradient evidence.
    """
    n,h,w,c=x.shape
    rows,cols=np.mgrid[:h,:w]
    left=(cols+.5-w/2)/h;top=(rows+.5-h/2)/h
    rr=np.sqrt(left**2+top**2)
    ring=np.searchsorted([.16,.30,.5],rr)
    tile=(4*rows//h)*6+(6*cols//w)
    whole=np.zeros((h,w),dtype=int)
    theta=np.arctan2(top,left)
    result=[]
    for j in range(0,n,64):
        z=x[j:j+64].astype('f',copy=False)
        r,g,b=np.moveaxis(z,-1,0)
        lum=.299*r+.587*g+.114*b
        a=r-.5*(g+b);v=.8660254*(g-b)
        sat=np.hypot(a,v)
        hue=np.floor(np.arctan2(v,a)*(8/np.pi)+.5).astype(int)%16
        code=np.where(sat>=22,hue+16*(sat>=85),32+(lum//64).astype(int))
        ones=np.ones_like(lum)
        color=unit(np.hstack([region_hist(code,ones,36,whole,1),region_hist(code,ones,36,ring,4)]))
        gy,gx=np.gradient(lum,axis=(1,2))
        direction=np.arctan2(gy,gx)
        grad=np.hypot(gx,gy)
        angles=(np.floor(9*direction/np.pi+.5).astype(int)%9)
        radial=np.minimum(7,(np.abs(np.cos(direction-theta))*8).astype(int))
        strength=np.searchsorted([1.,3.,7.,14.,25.,48.],grad)
        hog=region_hist(angles,grad,9,tile,24)
        radiality=region_hist(radial,grad,8,ring,4)
        contrast=region_hist(strength,ones,7,ring,4)
        shape=unit(np.hstack([hog,radiality,contrast]))
        result.append((color,shape))
    return tuple(np.vstack(k) for k in zip(*result))
def predict(train_desc,labels,queries,k=13):
    """Nearest-neighbor proxy, training images only. No classifier fitting."""
    c=queries[0]@train_desc[0].T
    g=queries[1]@train_desc[1].T
    out={}
    for name,sim in [('color',c),('grayGradient',g),('mixed',(c+g)*.5)]:
        i=np.argpartition(-sim,k,axis=1)[:,:k]
        count=np.bincount(labels)
        counts=np.eye(len(count))[labels[i]].sum(1)
        out[name]=(counts/count[None]).argmax(1)
    return out
def acc(y,pred,n):
    cm=np.bincount(y*n+pred,minlength=n*n).reshape(n,n)
    recall=np.diag(cm)/np.maximum(1,cm.sum(1))
    present=cm.sum(1)>0
    out=dict(confusion=cm.tolist(),balanced=round(float(recall[present].mean()),5),
             agreement=round(float((y==pred).mean()),5),
             recall=[round(float(v),5) if keep else None for v,keep in zip(recall,present)])
    for name,mask in [('old',np.arange(n)<5),('new',np.arange(n)>=5)]:
        if (mask&present).any():out[name]=round(float(recall[mask&present].mean()),5)
    return out
def texture(x):
    z=x.astype(np.float32,copy=False)@np.array([.299,.587,.114],dtype=np.float32)
    def detail(i):
        dx=np.diff(i,axis=2);dy=np.diff(i,axis=1)
        return .5*(np.mean(np.abs(dx),(1,2))+np.mean(np.abs(dy),(1,2)))
    sharp=detail(z);mid=detail(pool(z[:,:,:,None],2)[:,:,:,0])
    # Difference between the two horizontal/vertical pixel parities, relative to total contrast.
    def parity(x):
        a=np.abs(np.diff(x,axis=2))
        return np.abs(a[:,:,::2].mean((1,2))-a[:,:,1::2].mean((1,2)))
    seam=.5*(parity(z)+parity(z.transpose(0,2,1)))/(sharp+1e-5)
    return dict(luminanceDetail=summary(sharp),detailRatio=summary(sharp/(mid+1e-5)),
                parityGap=summary(seam),clippedChannels=round(float(((x<1)|(x>254)).mean()),6))
def differences(x,y,seeds):
    z=x.astype(np.float32)
    seedset=np.unique(seeds)
    assert len(z)==len(seedset)*len(np.unique(y))
    ids=np.array([[(np.flatnonzero((y==c)&(seeds==s))).item() for s in seedset] for c in range(len(np.unique(y)))])
    def score(a):
        v=a[ids]
        byLabel=np.stack([np.sqrt(np.mean((v[i]-v[j])**2,(1,2,3))) for i in range(len(np.unique(y))) for j in range(i)])
        bySeed=np.sqrt(np.mean((v-np.roll(v,1,axis=1))**2,(2,3,4)))
        return dict(sameSeedOtherClass=summary(byLabel),sameClassOtherSeed=summary(bySeed))
    gray=z@np.array([.299,.587,.114],dtype='f')
    gx,gy=np.gradient(gray,axis=(1,2))
    return dict(rgb=score(z),luminanceGradient=score(np.hypot(gx,gy)[:,:,:,None]))
