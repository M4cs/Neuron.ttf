"""Bounded local structural retrieval on aligned portrait patches."""
from patchbase import *
QY,QX=[x.ravel() for x in np.mgrid[0:33:8,0:65:8]]
PY,PX=[x.ravel()for x in np.mgrid[-4:37:4,-4:69:4]]
OFFY,OFFX=[x.ravel()for x in np.mgrid[-2:3,-2:3]]
DY,DX=np.mgrid[4:28:3,4:28:3]
AY,AX=[x.ravel()for x in np.mgrid[6:26:2,6:26:2]]
FY,FX=np.mgrid[0:40,0:40]
PAD=12
CAND=4
FINAL=24

def features(rgb):
    y=rgb@LUMA
    a=blur(y,.72)
    b=blur(y,2.8)
    c=blur(y,1.05)
    # Match shapes rather than fur colors. Regional details must agree too.
    return np.stack([y,a-b,y-c],axis=-1).astype('f4')
def descriptor(f,y,x):
    # Smooth across the inner image only. Discard four-pixel perimeter at
    # retrieval time so off-grid pasted boundaries cannot dominate the match.
    g=blur(f[...,0],1.2)
    c=f[...,1]
    idx=(Ellipsis,y[:,None]+DY.ravel(),x[:,None]+DX.ravel())
    return np.concatenate((norm(g[idx])*.72,norm(c[idx])*np.sqrt(.4816)),axis=-1).reshape(-1,128).astype('f4')
def tiles(x,n):
    y=np.pad(x.cumsum(2,dtype='f8').cumsum(1),((0,0),(1,0),(1,0),(0,0),(0,0)))
    z=y[:,n:,n:]+y[:,:-n,:-n]-y[:,n:,:-n]-y[:,:-n,n:]
    return z/(n*n)
def relation(m):
    a,b,x,y,ab=[m[...,i]for i in range(5)]
    ra=np.sqrt(np.maximum(x-a*a,0))
    rb=np.sqrt(np.maximum(y-b*b,0))
    corr=np.clip((ab-a*b)/np.maximum(ra*rb,1.e-5),-1,1)
    return corr,ra,rb
def color(x,y):
    a=x.reshape(-1,3).astype('f8');b=y.reshape(-1,3).astype('f8')
    ac=a-a.mean(0);bc=b-b.mean(0)
    gain=np.clip((ac*bc).sum(0)/np.maximum((bc*bc).sum(0),1.e-8),.45,1.9)
    shift=np.clip(a.mean(0)-b.mean(0)*gain,-80,80)
    e=float(np.mean((a-b)**2)**.5)
    d=float(np.mean((a-(b*gain+shift).clip(0,255))**2)**.5)
    return dict(rmse=e,corrected=d,gain=gain.tolist(),shift=shift.tolist())

class Retriever:
    def __init__(self,bank,rows):
        self.n=len(bank)
        self.rgb=np.ascontiguousarray(np.concatenate([bank,bank[:,:,::-1]],0))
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
        def leading(pool):
            if not pool.any():return None
            k,l,r=np.unravel_index(np.where(pool,score,-3).argmax(),pool.shape)
            top=int(yy[k]+l-4);left=int(xx[k]+r-4);t=int(sy[k]+l-4);x=int(sx[k]+r-4)
            result=dict(fit=int(src[k]%self.n),flip=bool(src[k]>=self.n),x=left,y=top,sx=x,sy=t,
                score=float(score[k,l,r]),rich=bool(rich[k,l,r]),correlations=c[k,l,r].tolist(),
                quadrantEdge=qc[k,l,r,:,1].tolist(),queryEnergy=u[k,l,r].tolist(),sourceEnergy=v[k,l,r].tolist(),
                texturedQuadrants=int(quadrants[k,l,r].sum()))
            result.update(color(box(q,top,left),box(self.rgb[src[k]],t,x)))
            return result
        return dict(rich=leading(valid&rich),any=leading(valid),locations=int(valid.sum()),textured=int((valid&rich).sum()))
def summarize(rows):
    return dict(n=len(rows),scored=sum(bool(r['rich'])for r in rows),
        rich=stats([r['rich']['score']for r in rows if r['rich']]),any=stats([r['any']['score']for r in rows if r['any']]),
        highRaw=sum(bool(r['any']and not r['any']['rich'])for r in rows),
        windows=sum(r['locations']for r in rows),informative=sum(r['textured']for r in rows))
