"""Factorized decoder. Each output quadrant reads a center and its two adjacent token directions."""
from ctxedges import *
QUAD=np.arange(48).reshape(2,2,2,2,3).transpose(0,2,1,3,4).reshape(4,12)
PAIR=[(1,3),(2,3),(1,4),(2,4)]
def linear():
    t=time.monotonic()
    z,code,pal,mask,y=train()
    p=pal[code].astype('f4').reshape(K,12)
    xx=np.zeros((61,61),'f8')
    xy=np.zeros((61,48),'f8')
    for j,(a,b)in enumerate(batch(z,mask,y)):
        a=a[j%8::8,:5];b=b[j%8::8]
        x=np.empty((len(a),61),'f4')
        x[:,0]=128;x[:,1:]=p[a].reshape(-1,60)
        x-=100
        xx0,xy0=moments(x,b.astype('f4')-100)
        xx+=xx0;xy+=xy0
    tables={}
    for i,(h,v)in enumerate(PAIR):
        ids=np.r_[0:13,(1+12*h):(13+12*h),(1+12*v):(13+12*v)]
        coef=np.linalg.solve(xx[ids][:,ids]+1e3*np.eye(len(ids)),xy[ids][:,QUAD[i]]).astype('f4')
        tables['center%d'%i]=(p-100)@coef[1:13]+(28*coef[0]+100)
        for k,d in enumerate([h,v]):
            tables['edge%d_%d'%(i,d)]=(p-100)@coef[13+12*k:25+12*k]
    np.savez(CTX/'quadrants.npz',**tables)
    print('linear done',time.monotonic()-t,flush=True)
def factors():
    start=time.monotonic()
    z,code,pal,mask,y=train()
    counts=np.bincount(z[mask].ravel(),minlength=K)
    sample=np.concatenate([a[(j*3)%8::8,:5]for j,(a,_)in enumerate(batch(z,mask,y))])
    center=sample[:,0]
    levels=[4,8,16,64]
    group=512
    a=dict(np.load(CTX/'quadrants.npz'))
    res={}
    p=pal[code].reshape(K,12).astype('f8')
    xx=np.column_stack([p,np.ones(K)])
    weight=np.bincount(center,minlength=K)
    for i,directions in enumerate(PAIR):
        ctr=a['center%d'%i].copy()
        for d in directions:
            v=a['edge%d_%d'%(i,d)].astype('f8')
            mu=np.average(v,axis=0,weights=counts)
            w=v-mu
            eig,vec=np.linalg.eigh(w.T@(w*counts[:,None]))
            basis=vec[:,-6:]
            x=w@basis
            near=sample[:,d]
            total=np.stack([np.bincount(center,weights=col[near],minlength=K) for col in x.T],1)
            lin=np.linalg.solve(xx.T@(xx*weight[:,None])+np.eye(13),xx.T@total)
            mean=(total+32*(xx@lin))/(weight[:,None]+32)
            ctr+=mu+mean@basis.T
            # A 512-way palette for each side identifies the residual across the shared edge.
            mc,ic=cluster(mean,counts,group,7077+d+i,7)
            mn,jn=cluster(x,counts,group,9098+d+i,7)
            addr=ic[center]*group+jn[near]
            mass=np.bincount(addr,minlength=group**2)
            allowed=np.flatnonzero(mass)
            delta=(mn[None,:,:]-mc[:,None,:]).reshape(-1,6)
            residual=np.stack([np.bincount(addr,weights=f[near]-g[center],minlength=group**2)for f,g in zip(x.T,mean.T)],1)
            target=((residual+delta*4)/(mass[:,None]+4)).astype('f4')
            key='%d_%d'%(i,d)
            res['c'+key]=(ic*group).astype('i4')
            res['n'+key]=jn.astype('i4')
            for cls in levels:
                u,_=cluster(target[allowed],mass[allowed],cls,81084+d+i+cls,8)
                nearest=cKDTree(u).query(target)[1].astype('u1')
                res['vec'+key+'_'+str(cls)]=(u@basis.T).astype('f4')
                res['lut'+key+'_'+str(cls)]=nearest
        res['center%d'%i]=ctr
        print('learned quadrant',i,round(time.monotonic()-start,1),flush=True)
    np.savez(CTX/'qf.npz',**res)
def predict(a,m,cls,retaddr=False):
    p=np.empty((len(a),4,12),'f4')
    address=[]
    for i,directions in enumerate(PAIR):
        p[:,i]=m['center%d'%i][a[:,0]]
        v=a[:,0].astype('i4')
        for d in directions:
            key='%d_%d'%(i,d)
            if cls==0:
                p[:,i]+=m['edge'+key][a[:,d]]
            else:
                idx=m['c'+key][a[:,0]]+m['n'+key][a[:,d]]
                key+='_'+str(cls)
                label=m['lut'+key][idx]
                p[:,i]+=m['vec'+key][label]
                v=v*cls+label
        address.append(v)
    p=np.clip(p,0,255)
    if retaddr:return p,np.stack(address,1)
    return p
def score():
    z,code,pal,mask,y=train()
    tree=cKDTree(pal)
    results={}
    for cls in [0,4,8,16,64]:
        m=dict(np.load(CTX/('qf.npz' if cls else 'quadrants.npz')))
        raw=ns=rawmini=palette=nmini=0
        start=time.monotonic()
        for j,(a,b) in enumerate(batch(z,mask,y,False)):
            p=predict(a,m,cls)
            target=b[:,QUAD]
            raw+=float(np.square(p-target).sum(dtype='f8'));ns+=p.size
            q=p[j%8::8];t=target[j%8::8]
            rawmini+=float(np.square(q-t).sum(dtype='f8'));nmini+=q.size
            pix=pal[tree.query(q.reshape(-1,3))[1]].reshape(q.shape)
            palette+=int(np.square(pix.astype('i4')-t).sum(dtype='i8'))
        results[cls]=dict(raw=raw/ns,rawProbe=rawmini/nmini,paletteProbe=palette/nmini,n=ns//48,probe=nmini//48,elapsed=time.monotonic()-start)
        put(CTX/'quad-scores.json',results)
        print(cls,results[cls],flush=True)
if __name__=='__main__':
    linear()
    factors()
    score()
