"""Supervision for the full-color Neuron model.
We fit seven inks plus a dark key line per object, then a shared ink bank.
The training arrays and graphical source are never read by the TTF builder.
"""
from pathlib import Path
import base64,sys,json,time
import numpy as np
HERE=Path(__file__).resolve().parent
root=HERE/'out'
root.mkdir(exist_ok=True)
A=HERE.parent/'atlas'
W,H=96,64
N=W*H
num=144
train_n=120
x=np.arange(W,dtype=np.float32)[None,None,:]+.5
y=np.arange(H,dtype=np.float32)[None,:,None]+.5
def palette_codes(colors,counts):
    # Merge to seven ink classes. Slots are ordered from dark to light so
    # small drifts in a learned response are less likely to invert contrast.
    colors=np.array(colors,dtype=np.float32)
    counts=counts.astype(float)
    slots=np.arange(len(colors))
    where=np.arange(len(colors))
    while len(slots)>7:
        aa,bb=np.triu_indices(len(slots),1)
        u,v=slots[aa],slots[bb]
        cost=((colors[u]-colors[v])**2@[1.,1.35,.8])*((counts[u]*counts[v])/(counts[u]+counts[v]+1.e-6))**.54
        best=cost.argmin()
        i,j=u[best],v[best]
        colors[i]=(colors[i]*counts[i]+colors[j]*counts[j])/(counts[i]+counts[j])
        counts[i]+=counts[j]
        slots=slots[slots!=j];where[where==j]=i
    lum=colors@[.26,.56,.18]
    order=slots[np.argsort(lum[slots])]
    labels=np.rint(np.linspace(2,8,len(order))).astype(int)
    key=np.zeros(len(colors),np.uint8)
    key[order]=labels
    bank=np.interp
    palette=np.stack([bank(np.arange(2,9),labels,colors[order,j]) for j in range(3)],axis=1)
    # A small print contrast curve applied uniformly to the training set.
    tint=np.r_[np.array([[22.,14.,39.]]),palette]
    l=tint@np.array([.26,.56,.18])
    tint=l[:,None]+1.06*(tint-l[:,None])
    tint=tint*.92+np.array([20.,10.,52.])[None]*.08
    return np.r_[np.uint8(0),key[where]],np.clip(tint,4,254).astype('uint8')
def shared(inks,n=548):
    # Weighted vector quantization is only used to share literal RGB colors.
    arr=np.array(inks,'uint8')
    c,k,counts=np.unique(arr.reshape(-1,3),axis=0,return_inverse=True,return_counts=True)
    c=c.astype(float)
    near=c[:1].copy()
    # Seed by farthest weighted color, then use squared-error Lloyd sweeps.
    close=np.full(len(c),np.inf)
    weight=np.array([1.,1.35,.8])
    for j in range(1,n):
        close=np.minimum(close,(np.square(c-near[-1])*weight).sum(1))
        near=np.r_[near,c[[np.argmax(close*counts**.38)]]]
    def squared(a,b):
        return np.square(a)@weight[:,None]-2*(a*weight)@b.T+(np.square(b)@weight)[None]
    for _ in range(9):
        ids=squared(c,near).argmin(1)
        w=np.bincount(ids,weights=counts,minlength=len(near)).clip(min=1.)
        for ch in range(3):
            near[:,ch]=np.bincount(ids,weights=counts*c[:,ch],minlength=len(near))/w
    palette=near.round().astype(np.uint8)
    codes=ids[k].reshape(arr.shape[:2])
    print('Shared color bank RMSE',np.mean(np.square(arr.astype(float)-palette[codes]))**.5,flush=True)
    return {'bank':['%02x%02x%02x'%tuple(row) for row in palette],'objects':codes.tolist()}
def objects():
    V=json.loads((A/'out/vocab.json').read_bytes())
    shapes=json.loads((HERE/'corpus/shapes.json').read_bytes())
    names=['none'];inks=[np.array([[18,14,32]]*8,np.uint8)]
    items=np.zeros((len(V['objects'])+1,num,H,W),np.uint8)
    for j,(name,category,_,_) in enumerate(V['objects']):
        s,palette,raw=shapes[name]
        pix=np.frombuffer(base64.b64decode(raw),np.uint8).reshape(s,s)
        codes,pal=palette_codes(palette,np.bincount(pix.flatten(),minlength=len(palette)+1)[1:])
        rng=np.random.default_rng(27407+j)
        def g(sigma):return rng.normal(0,sigma,(num,1,1)).clip(-2.1*sigma,2.1*sigma).astype(np.float32)
        size=55.85+g(.32)
        cx=(W/2)+g(.115)
        cy=(H/2)+g(.115)
        angle=g(.006)
        xx=x-cx; yy=y-cy
        u=np.floor(s/2+(xx-angle*yy)*s/size).astype(np.int32)
        v=np.floor(s/2+(yy+angle*xx)*s/size).astype(np.int32)
        interior=np.where((u>=0)&(u<s)&(v>=0)&(v<s),codes[pix[np.clip(v,0,s-1),np.clip(u,0,s-1)]],0)
        occupied=np.pad(interior>0,((0,0),(1,1),(1,1)))
        border=occupied[:,:-2,1:-1]|occupied[:,2:,1:-1]|occupied[:,1:-1,:-2]|occupied[:,1:-1,2:]
        items[j+1]=np.where(interior,interior,border)
        inks.append(pal);names.append(name)
        if j%200==0:print('Training observations',j,flush=True)
    np.save(root/'object-data.npy',items)
    (root/'subjects.json').write_text(json.dumps(names))
    (root/'inks.json').write_text(json.dumps(shared(inks),separators=(',',':')))
    print(len(names),'subjects')
def scenes():
    sys.path.insert(0,str(A))
    from field import subjects,landscape
    names=['paper']+subjects
    field=np.empty((len(names),num,H,W),np.uint8)
    sy=np.floor((np.arange(3*H).reshape(H,3)+.5)*108/(H*3)).astype(int)
    sx=np.floor((np.arange(3*W).reshape(W,3)+.5)*192/(W*3)).astype(int)
    X=np.arange(192)[None,:];Y=np.arange(108)[:,None]
    for j,scene in enumerate(names):
        rng=np.random.default_rng(26171+j)
        for i in range(num):
            if scene=='paper':
                field[j,i]=np.where(y[0]<54,6,3)
                continue
            lab=landscape(scene,272123+j*257+i)
            color=np.array([6,3,2,2,1,0,7,3,7],np.uint8)[lab]
            sky=np.where(Y<rng.normal(14,1.3),4,np.where(Y<rng.normal(30,1.4),5,6))
            if scene not in ('space','moon','underwater','sky','stage','cave','room','library','kitchen','cafe','lab'):
                r=(X-124-rng.normal(0,1.5))**2+(Y-27-rng.normal(0,1))**2
                sky=np.where(r<rng.uniform(13,16)**2,7,sky)
            if scene in ('space','moon'):sky=np.where(rng.random((108,192))>.994,7,4)
            color=np.where(lab==0,sky,color)
            cells=color[sy[:,:,None,None],sx[None,None,:,:]]
            m=np.stack([(cells==q).sum((1,3)) for q in range(8)])
            field[j,i]=np.where(m[7]>=3,7,m.argmax(0))
        if j%8==0:print(scene,flush=True)
    np.save(root/'scene-data.npy',field)
    (root/'scenes.json').write_text(json.dumps(names))
if __name__=='__main__':
    start=time.time()
    if 'scene' not in sys.argv:objects()
    if 'object' not in sys.argv:scenes()
    print('Seconds',round(time.time()-start,2))
