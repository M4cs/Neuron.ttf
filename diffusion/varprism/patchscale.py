"""Supplementary adaptive zoom probe, evaluated separately from patchmatch.py."""
from patchscore import *
def sample(f,i,y,x,grad=False):
    x=np.clip(x,0,95);y=np.clip(y,0,63)
    l=np.minimum(94,x.astype('i4'));t=np.minimum(62,y.astype('i4'))
    a=(x-l).astype('f4');b=(y-t).astype('f4')
    p=f[i,t,l];dx=f[i,t,l+1]-p;dy=f[i,t+1,l]-p
    c=f[i,t+1,l+1]-p-dx-dy
    if p.ndim>a.ndim:a=a[...,None];b=b[...,None]
    s=p+dx*a+dy*b+c*(a*b)
    if grad:return s,dx+c*b,dy+c*a
    return s

class Zoom(Retriever):
    def __init__(self,data,rows):
        super().__init__(data,rows)
        self.levels=[blur(self.feat[...,0],sig)for sig in (1.8,.65)]
    def search(self,q,excluded=None):
        f=features(q);s=descriptor(f,QY,QX)@self.idx.T
        if excluded:s.reshape(len(QY),-1,len(PY))[:,self.groups==excluded]=-2.
        best=[]
        for _ in range(5):
            ix=s.argmax(1);best.append(ix)
            s[np.arange(len(ix)),ix]=-3
        hit=np.stack(best,axis=1).ravel();del s
        src=hit//len(PX);anchor=hit%len(PX)
        y0=PY[anchor]+15.5;x0=PX[anchor]+15.5
        yy=QY.repeat(5);xx=QX.repeat(5)
        cy=y0.astype('f4');cx=x0.astype('f4');a=np.ones(len(hit),'f4')
        U=(AX-15.5).astype('f4');V=(AY-15.5).astype('f4')
        qi=yy[:,None]+AY; qj=xx[:,None]+AX
        for sig,image in zip((1.8,.65),self.levels):
            ref=blur(f[...,0],sig)[qi,qj]
            ref=ref-ref.mean(1,keepdims=True)
            for _ in range(4):
                z,gx,gy=sample(image,src[:,None],cy[:,None]+a[:,None]*V,cx[:,None]+a[:,None]*U,True)
                z=z-z.mean(1,keepdims=True)
                slope=np.clip((z*ref).sum(1)/((z*z).sum(1)+1e-6),.5,1.8)
                J=np.stack([gx,gy,(gx*U+gy*V)/9],axis=1)*slope[:,None,None]
                J-=J.mean(2,keepdims=True)
                err=ref-z*slope[:,None]
                H=J@J.transpose(0,2,1)+np.eye(3,dtype='f4')[None]*8
                d=np.linalg.solve(H,J@err[:,:,None])[:,:,0]
                cx=np.clip(cx+np.clip(d[:,0],-.95,.95),x0-3.5,x0+3.5).astype('f4')
                cy=np.clip(cy+np.clip(d[:,1],-.95,.95),y0-3.5,y0+3.5).astype('f4')
                a=np.clip(a+np.clip(d[:,2]/9,-.055,.055),.78,1.22)
        z=sample(self.feat,src[:,None],cy[:,None]+a[:,None]*V,cx[:,None]+a[:,None]*U)
        target=f[qi,qj]
        def center(t):
            v=t-t.mean(1,keepdims=True)
            return v/np.sqrt((v*v).sum(1,keepdims=True)+1e-6)
        corr=(center(z)*center(target)).sum(1)
        goodness=corr@np.array([.36,.50,.14])
        chosen=[]
        for k in np.argsort(-goodness):
            if any(abs(int(yy[k]-yy[j]))<5 and abs(int(xx[k]-xx[j]))<5 and src[k]==src[j]for j in chosen):continue
            chosen.append(k)
            if len(chosen)==24:break
        src,yy,xx,cx,cy,a=[v[chosen]for v in (src,yy,xx,cx,cy,a)]
        padded=np.pad(f,((4,4),(4,4),(0,0)),mode='reflect')
        A=padded[yy[:,None,None]+FY,xx[:,None,None]+FX]
        srcX=cx[:,None,None]+a[:,None,None]*(FX-19.5);srcY=cy[:,None,None]+a[:,None,None]*(FY-19.5)
        pix=sample(self.feat[...,0],src[:,None,None],srcY,srcX)
        B=np.stack([pix,blur(pix,.72)-blur(pix,2.8),pix-blur(pix,1.05)],axis=-1)
        values=np.stack([A,B,A*A,B*B,A*B],axis=-1)
        c,u,v=relation(tiles(values,32))
        inner=values[:,3:-3,3:-3]
        ce,ue,ve=relation(tiles(inner,26))
        c[...,1:]=ce[...,1:];u[...,1:]=ue[...,1:];v[...,1:]=ve[...,1:]
        parts=tiles(inner[:,:,:,:2],13)
        qc,qu,qv=relation(np.stack([parts[:,i:i+9,j:j+9]for i in [0,13]for j in [0,13]],axis=3))
        quadrants=(np.minimum(qu[...,0],qv[...,0])>=6)&(np.minimum(qu[...,1],qv[...,1])>=2.2)
        rich=(np.minimum(u[...,0],v[...,0])>=10)&(np.minimum(u[...,1],v[...,1])>=3)&(np.minimum(u[...,2],v[...,2])>=1.2)&(quadrants.sum(-1)>=3)
        score=c@np.array([.35,.3,.2])+qc[...,1].mean(3)*.15
        yoff,xoff=np.mgrid[-4:5,-4:5]
        valid=np.ones_like(rich)
        for anchor,offset,z,hi in [(yy,yoff,cy,64),(xx,xoff,cx,96)]:
            loc=anchor[:,None,None]+offset
            valid&=(loc>=0)&(loc<=hi-32)
            middle=z[:,None,None]+a[:,None,None]*offset
            span=15.5*a[:,None,None]
            valid&=(middle-span>=-.5)&(middle+span<=hi-.5)
        self.lookups+=int(valid.sum())
        def bestmatch(pool):
            if not pool.any():return None
            k,l,r=np.unravel_index(np.where(pool,score,-3).argmax(),pool.shape)
            top=int(yy[k]+l-4);left=int(xx[k]+r-4)
            sx=srcX[k,l:l+32,r:r+32];sy=srcY[k,l:l+32,r:r+32]
            rec=dict(fit=int(src[k]%self.n),flip=bool(src[k]>=self.n),x=left,y=top,sx=float(sx[0,0]),sy=float(sy[0,0]),
                scale=float(a[k]),score=float(score[k,l,r]),rich=bool(rich[k,l,r]),correlations=c[k,l,r].tolist(),
                quadrantEdge=qc[k,l,r,:,1].tolist(),queryEnergy=u[k,l,r].tolist(),sourceEnergy=v[k,l,r].tolist(),
                texturedQuadrants=int(quadrants[k,l,r].sum()))
            image=sample(self.rgb[src[k]:src[k]+1].astype('f4'),0,sy,sx)
            rec.update(color(box(q,top,left),image))
            return rec
        return dict(rich=bestmatch(valid&rich),any=bestmatch(valid),locations=int(valid.sum()),textured=int((valid&rich).sum()))

def newcontrols(data,rows):
    tune,ev,donors=indices(rows)
    rng=np.random.default_rng(581103)
    for cat in CLASSES:
        bank=donors[cat]
        for j,donor in enumerate(bank[24:44]):
            base=bank[j]
            for softened in [False,True]:
                n=(27,30,34,37)[(j+int(softened))%4]
                t,l=int(rng.integers(65-n)),int(rng.integers(97-n))
                top,left=int(rng.integers(33)),int(rng.integers(65))
                flip=bool(j%2)
                patch=box(data[donor,:,::-1]if flip else data[donor],t,l,n)
                v=zoom(patch.astype('f4'),(32/n,32/n,1),order=1,prefilter=False)
                if softened:
                    v=gaussian_filter(v,(.60,.60,0))*[.89,1.11,.84]+[7,-6,18]
                q=data[base].copy()
                box(q,top,left)[:]=np.rint(v).clip(0,255).astype('u1')
                yield q,dict(kind='freshSoft'if softened else'fresh',category=cat,donor=donor,base=base,exclude=rows[base]['group'],
                   truth=dict(flip=flip,x=left,y=top,sx=l,sy=t,size=32,sample=n))
def hit(r,thr):
    m=r['rich'];p=r['truth']
    if not m or m['score']<thr or m['fit']!=r['donor']or m['flip']!=p['flip']:return False
    ox=(32-abs(m['x']-p['x']));oy=(32-abs(m['y']-p['y']))
    return bool(ox>0 and oy>0 and ox*oy>=768 and
      max(abs(m['sx']+m['scale']*15.5-p['sx']-(p['sample']-1)/2),abs(m['sy']+m['scale']*15.5-p['sy']-(p['sample']-1)/2))<5)
def runzoom():
    path=PATCH/'zoom.json'
    if path.exists():raise FileExistsError(path)
    cfg,data,rows,q,meta=verified()
    m=Zoom(data,rows)
    base=items(PATCH/'controls.jsonl')
    begin=time.monotonic();out=[]
    for x,r in controls(data,rows):
        if r['kind']!='excluded':break
        assert base[len(out)]['hash']==sha(x)
        r.update(m.search(x,r['exclude']))
        out.append(r)
    neg=[r['rich']['score']for r in out if r['fold']=='tune'and r['rich']]
    threshold=max(.82,max(neg)+.025);review=max(.72,float(np.percentile(neg,95)))
    print('Zoom cutoff',threshold,review,flush=True)
    tests=[r for r in out if r['fold']=='eval']
    report={'negative':groupstat(tests,threshold,review)}
    print('excluded',report['negative'],flush=True)
    for x,r in newcontrols(data,rows):
        r.update(m.search(x,r['exclude']),hash=sha(x))
        out.append(r)
    for kind in ['fresh','freshSoft']:
        rs=[r for r in out if r['kind']==kind]
        v=report[kind]=summarize(rs)
        v['recovered']=sum(hit(r,threshold)for r in rs)
        v['reviewRecovered']=sum(hit(r,review)for r in rs)
        print(kind,v,flush=True)
    save(PATCH/'zoom-controls.jsonl',out)
    for image,r in zip(q,meta):r.update(m.search(image))
    save(PATCH/'zoom-native.jsonl',meta)
    report['native']=groupstat(meta,threshold,review)
    print('Solis',report['native'],flush=True)
    put(path,dict(threshold=threshold,review=review,sets=report,controls=digest(PATCH/'zoom-controls.jsonl'),queries=digest(PATCH/'zoom-native.jsonl'),seconds=time.monotonic()-begin))
if __name__=='__main__':runzoom()
