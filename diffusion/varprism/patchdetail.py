"""Sensitivity analysis restricting the query and source windows to the central field."""
from patchscore import *
QY,QX=[x.ravel() for x in np.mgrid[8:25:8,16:49:8]]
PY,PX=[x.ravel() for x in np.mgrid[4:29:4,12:53:4]]
def orientation(a):
    # Fraction of smoothed gradient energy on the weaker principal axis.
    g=blur(a[...,0],.85)
    y,x=np.gradient(g,axis=(1,2))
    products=np.stack([x*x,y*y,x*y],-1)[:,3:-3,3:-3,:,None]
    p=tiles(products,26)[...,0]
    xx,yy,xy=np.moveaxis(p,-1,0)
    return .5-.5*np.sqrt((xx-yy)**2+4*xy**2)/np.maximum(xx+yy,1e-9)
class Detail(Retriever):
    def __init__(self,data,rows):
        self.n=len(data);self.rgb=np.concatenate((data,data[:,:,::-1]))
        self.groups=np.array([r['group']for r in rows]*2)
        self.feat=features(self.rgb)
        self.idx=np.concatenate([descriptor(self.feat[j:j+16],PY,PX)for j in range(0,len(self.rgb),16)])
        self.reserved=np.pad(self.feat,((0,0),(PAD,PAD),(PAD,PAD),(0,0)),mode='reflect')
        self.lookups=0
    def search(self,q,excluded=None):
        f=features(q)
        d=descriptor(f,QY,QX)
        sim=d@self.idx.T
        if excluded:
            sim.reshape(len(QX),-1,len(PX))[:,self.groups==excluded]=-2.
        # Probe a small shortlist for each query window. Resolve the integer
        # mismatch from the stride-4 source grid with a second correlation.
        pick=[];it=np.arange(len(QX))
        for k in range(CAND):
            i=sim.argmax(1)
            pick.append(i)
            sim[it,i]=-3
        del sim
        hit=np.stack(pick,axis=1).ravel()
        src=hit//len(PY);at=hit%len(PY)
        ty=PY[at];tx=PX[at]
        yy=QY.repeat(CAND);xx=QX.repeat(CAND)
        a=f[yy[:,None]+AY,xx[:,None]+AX,:2]
        b=self.feat[src[:,None,None],ty[:,None,None]+OFFY[None,:,None]+AY,
                    tx[:,None,None]+OFFX[None,:,None]+AX,:2]
        a-=a.mean(1,keepdims=True);b-=b.mean(2,keepdims=True)
        ab=np.einsum('bqc,bkqc->bkc',a,b)
        aa=np.einsum('bqc,bqc->bc',a,a)[:,None,:]
        bb=np.einsum('bkqc,bkqc->bkc',b,b)
        s=(ab/np.sqrt(np.maximum(aa*bb,1.e-7)))@np.array([.35,.65],'f4')
        j=s.argmax(1);strength=s[np.arange(len(j)),j]
        sy=ty+OFFY[j];sx=tx+OFFX[j]
        order=np.argsort(-strength,kind='stable')
        kept=[];seen=set()
        for k in order:
            key=(src[k],yy[k],xx[k],sy[k],sx[k])
            if key not in seen:
                seen.add(key);kept.append(k)
            if len(kept)>=FINAL:break
        keep=np.asarray(kept)
        src,yy,xx,sy,sx=[v[keep]for v in (src,yy,xx,sy,sx)]
        eq=np.pad(f,((PAD,PAD),(PAD,PAD),(0,0)),mode='reflect')
        A=eq[yy[:,None,None]+FY+PAD-4,xx[:,None,None]+FX+PAD-4]
        B=self.reserved[src[:,None,None],sy[:,None,None]+FY+PAD-4,sx[:,None,None]+FX+PAD-4]
        # A 40-square joint support supplies every valid 32-square translation
        # with equal displacement on both surfaces. Only real pixels count.
        values=np.stack([A,B,A*A,B*B,A*B],axis=-1)
        c,u,v=relation(tiles(values,32))
        # Full RGB and luminance use the whole 32 square. Filtered channels
        # exclude a three-pixel border to reduce spill from the surroundings.
        inner=values[:,3:-3,3:-3]
        ce,ue,ve=relation(tiles(inner,26))
        c[...,1:]=ce[...,1:];u[...,1:]=ue[...,1:];v[...,1:]=ve[...,1:]
        parts=tiles(inner[:,:,:,:2],13)
        q0=np.stack([parts[:,i:i+9,j:j+9]for i in [0,13]for j in [0,13]],axis=3)
        qc,qu,qv=relation(q0)
        quadrants=(np.minimum(qu[...,0],qv[...,0])>=6)&(np.minimum(qu[...,1],qv[...,1])>=2.2)
        rich=(np.minimum(u[...,0],v[...,0])>=10)&(np.minimum(u[...,1],v[...,1])>=3)&(np.minimum(u[...,2],v[...,2])>=1.2)&(quadrants.sum(-1)>=3)
        score=c@np.array([.35,.30,.2])+qc[...,1].mean(3)*.15
        yoff,xoff=np.mgrid[-4:5,-4:5]
        valid=np.ones_like(rich)
        for anchor,offset,hi in [(yy,yoff,32),(xx,xoff,64),(sy,yoff,32),(sx,xoff,64)]:
            loc=anchor[:,None,None]+offset
            valid&=(loc>=0)&(loc<=hi)
        self.lookups+=int(valid.sum())
        orient=np.minimum(orientation(A),orientation(B))
        for anchor,offset,margin,high in [(yy,yoff,8,24),(xx,xoff,16,48),(sy,yoff,8,24),(sx,xoff,16,48)]:
            loc=anchor[:,None,None]+offset
            valid&=(loc>=margin)&(loc<=high)
        rich&=(orient>=.12)
        def leading(pool):
            if not pool.any():return None
            k,l,r=np.unravel_index(np.where(pool,score,-3).argmax(),pool.shape)
            top=int(yy[k]+l-4);left=int(xx[k]+r-4);t=int(sy[k]+l-4);x=int(sx[k]+r-4)
            result=dict(fit=int(src[k]%self.n),flip=bool(src[k]>=self.n),x=left,y=top,sx=x,sy=t,
                score=float(score[k,l,r]),minor=float(orient[k,l,r]),rich=bool(rich[k,l,r]),correlations=c[k,l,r].tolist(),
                quadrantEdge=qc[k,l,r,:,1].tolist(),queryEnergy=u[k,l,r].tolist(),sourceEnergy=v[k,l,r].tolist(),
                texturedQuadrants=int(quadrants[k,l,r].sum()))
            result.update(color(box(q,top,left),box(self.rgb[src[k]],t,x)))
            return result
        return dict(rich=leading(valid&rich),any=leading(valid),locations=int(valid.sum()),textured=int((valid&rich).sum()))

def controlset(data,rows):
    tune,ev,donors=indices(rows)
    for fold,ids in [('tune',tune),('eval',ev)]:
        for i in ids:yield data[i],dict(fold=fold,kind='excluded',category=rows[i]['category'],base=i,exclude=rows[i]['group'])
    _,_,pal=loadcode();tree=cKDTree(pal)
    rng=np.random.default_rng(545802)
    for cat in CLASSES:
        ids=donors[cat]
        for j in range(16):
            base,donor=ids[j],ids[j+24]
            for kind in ('mirror32','soft32'):
                coords=[rng.uniform(.25,.75)for _ in range(4)]
                spec=dict(position=coords,noise=int(rng.integers(2**28)),flip=True)
                x,p=patchtest(data[base],data[donor],kind,spec,pal,tree)
                yield x,dict(fold='eval',category=cat,donor=donor,base=base,exclude=rows[base]['group'],kind=kind,truth=p,hash=sha(x))
def detail():
    d=PATCH/'detail.json'
    if d.exists():raise FileExistsError(d)
    cfg,data,rows,q,meta=verified()
    obj=Detail(data,rows)
    ctrl=[]
    for x,r in controlset(data,rows):
        r.update(obj.search(x,r['exclude']))
        ctrl.append(r)
    neg=[r['rich']['score'] for r in ctrl if r['fold']=='tune'and r['rich']]
    threshold=max(.82,max(neg)+.025);review=max(.72,float(np.percentile(neg,95)))
    print('threshold',threshold,review,flush=True)
    for x,r in zip(q,meta):r.update(obj.search(x))
    result={}
    for name in ('excluded','mirror32','soft32','native'):
        sub=[r for r in ctrl if r['fold']=='eval'and r['kind']==name]if name!='native'else meta
        result[name]=groupstat(sub,threshold,review)
        print(name,result[name],flush=True)
    save(PATCH/'detail-native.jsonl',meta)
    save(PATCH/'detail-controls.jsonl',ctrl)
    put(d,dict(threshold=threshold,review=review,statistics=result,
        native=digest(PATCH/'detail-native.jsonl'),controls=digest(PATCH/'detail-controls.jsonl')))
if __name__=='__main__':detail()
