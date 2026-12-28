"""TRAIN-only neighbor compression. Learn tiny directional vocabularies for linear RGB corrections."""
from ctxlinear import *
from scipy.spatial import cKDTree
def cluster(x,weight,k,seed,steps=12):
    rng=np.random.default_rng(seed)
    p=weight.astype('f8');p/=p.sum()
    q=x[rng.choice(len(x),k,p=p,replace=False)].copy()
    for _ in range(steps):
        group=cKDTree(q).query(x,workers=1)[1]
        mass=np.bincount(group,weights=weight,minlength=k)
        q1=np.stack([np.bincount(group,weights=weight*t,minlength=k)for t in x.T],1)/mass[:,None].clip(min=1e-9)
        q[mass>0]=q1[mass>0]
    return q,cKDTree(q).query(x,workers=1)[1]
def decompose(code,pal):
    p=pal[code].astype('f4').reshape(K,12)-100
    b=np.load(CTX/'linear.npz')['cross'].astype('f4')
    center=p@b[1:13]+28*b[0]+100
    dirs=[p@b[i:i+12]for i in (13,25,37,49)]
    return center,dirs
def fit():
    start=time.monotonic()
    z,code,pal,mask,y=train()
    center,dirs=decompose(code,pal)
    counts=np.bincount(z[mask].ravel(),minlength=K)
    sizes=[3,4,8,16,64]
    # One site in eight across the training photos is sufficient for fitting the small dictionaries.
    subset=np.concatenate([a[(j*3)%8::8,:5]for j,(a,_) in enumerate(batch(z,mask,y))])
    raw=pal[code].astype('f4')
    groups={};decs={};assign={};meta=[]
    for d,v in enumerate(dirs):
        # Feature axes preserve RGB squared error in the 4x4 high-resolution patch.
        mu=np.average(v,axis=0,weights=counts)
        u=v-mu
        eig,vec=np.linalg.eigh(u.T@(u*counts[:,None]))
        basis=vec[:,-6:]
        x=(u@basis).astype('f4')
        left=subset[:,0];right=subset[:,d+1]
        # Predict conditional mean shift with moderate shrinkage for rare centers.
        weight=np.bincount(left,minlength=K)
        xx=np.column_stack((raw.reshape(K,12),np.ones(K)))
        total=np.stack([np.bincount(left,weights=f[right],minlength=K) for f in x.T],1)
        lin=np.linalg.solve(xx.T@(xx*weight[:,None])+np.eye(13),xx.T@total)
        mean=((total+32*(xx@lin))/(weight[:,None]+32)).astype('f4')
        center+=mu.astype('f4')+mean@basis.T.astype('f4')
        # Compress center and neighbor information to paired tables.
        P=256
        def groups256(a,g,k):
            v,j=cluster(a,counts,k,777+g,10)
            return v,j.astype('i4')
        c,cp=groups256(mean,2*d,P)
        n,npid=groups256(x,2*d+1,P)
        ca=cp[left];nb=npid[right]
        delta=(n[None,:,:]-c[:,None,:]).reshape(-1,6)
        ids=ca*P+nb
        mass=np.bincount(ids,minlength=P*P)
        keep=np.flatnonzero(mass)
        # Training mean residual for each paired address.
        residual=np.stack([np.bincount(ids,weights=f[right]-g[left],minlength=P*P) for f,g in zip(x.T,mean.T)],1)
        target=((residual+delta*4)/(mass[:,None]+4)).astype('f4')
        groups[d]=(cp*P,npid)
        for levels in sizes:
            vq,_=cluster(target[keep],mass[keep],levels,4512+d+levels,12)
            route=cKDTree(vq).query(target)[1].astype('u1')
            decs[d,levels]=(vq@basis.T).astype('f4')
            assign[d,levels]=route
        meta.append(dict(pairs=len(keep),explained=float(eig[-6:].sum()/eig.sum())))
        print('direction',d,meta[-1],round(time.monotonic()-start,1),flush=True)
    arrays={'center':center}
    for d in range(4):
        arrays['c%d'%d],arrays['n%d'%d]=groups[d]
        for levels in sizes:
            arrays['vec%d_%d'%(d,levels)]=decs[d,levels]
            arrays['lut%d_%d'%(d,levels)]=assign[d,levels]
    np.savez(CTX/'edge.npz',**arrays)
    put(CTX/'edge-fit.json',dict(trainingSites=len(subset),features=meta,levels=sizes,model=filehash(CTX/'edge.npz'),elapsed=time.monotonic()-start))
def decode(a,model,levels):
    pred=model['center'][a[:,0]].copy()
    for d in range(4):
        k='%d_%d'%(d,levels)
        addr=model['c%d'%d][a[:,0]]+model['n%d'%d][a[:,d+1]]
        label=model['lut'+k][addr]
        pred+=model['vec'+k][label]
    return pred.clip(0,255)
def score():
    z,code,pal,fit,y=train()
    model=dict(np.load(CTX/'edge.npz'))
    levels=read(CTX/'edge-fit.json')['levels']
    tree=cKDTree(pal)
    scores={}
    for size in levels:
        start=time.monotonic();raw=0;sse=0;n=0;nmini=0;rawmini=0
        for j,(a,b)in enumerate(batch(z,fit,y,False)):
            pred=decode(a,model,size)
            raw+=float(np.square(pred-b).sum(dtype='f8'))
            n+=b.size
            # Fixed palette probe across all calibration photos, one pixel tile in eight.
            p=pred[j%8::8];q=b[j%8::8]
            nmini+=q.size
            rawmini+=float(np.square(p-q).sum(dtype='f8'))
            pred255=pal[tree.query(p.reshape(-1,3),workers=1)[1]].reshape(-1,48)
            sse+=int(np.square(pred255.astype('i4')-q).sum(dtype='i8'))
        scores[size]=dict(raw=raw/n,rawProbe=rawmini/nmini,paletteProbe=sse/nmini,positions=n//48,probePositions=nmini//48,elapsed=time.monotonic()-start)
        print(size,scores[size],flush=True)
        put(CTX/'edge-scores.json',scores)
if __name__=='__main__':
    fit()
    score()
