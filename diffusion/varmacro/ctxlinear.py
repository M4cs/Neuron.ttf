"""TRAIN only. Linear detail reconstruction from exact or compressed neighboring tokens."""
from ctxbase import *
# Center, left, right, top, bottom, four diagonals. Facing edges in RGB.
EDGE=np.array([[0,2],[1,3],[0,1],[2,3]])
NEIGH=EDGE[[1,0,3,2]]
L=np.array([.299,.587,.114],'f4')
def batch(z,fit,y,training=True,chunk=12):
    extent=np.flatnonzero(fit if training else ~fit)
    for start in range(0,len(extent),chunk):
        r=extent[start:start+chunk]
        v=np.pad(z[r],((0,0),(1,1),(1,1)),mode='edge')
        u=[v[:,di:di+H,dj:dj+W]for di,dj in [(1,1),(1,0),(1,2),(0,1),(2,1),(0,0),(0,2),(2,0),(2,2)]]
        yield np.stack(u,-1).reshape(-1,9),y[r].reshape(-1,48)
def moments(features,truth):
    x=features.astype('f4',copy=False)
    return (x.T@x).astype('f8'),(x.T@truth).astype('f8')
def calc(b,stats):
    xx,xy,sq,n=stats
    err=(np.sum((xx@b)*b)-2*(b*xy).sum()+sq)/n
    return dict(mse=float(err),psnr=float(10*np.log10(255**2/err)))
def fit():
    t=time.monotonic()
    z,code,pal,fit,y=train()
    p=pal[code].astype('f4').reshape(K,12)
    print('Begin',flush=True)
    N=109
    def accumulate(isfit):
        xx=np.zeros((N,N),'f8')
        xy=np.zeros((N,48),'f8')
        square=0.;count=0
        for j,(a,b) in enumerate(batch(z,fit,y,isfit)):
            if isfit:
                # Deterministic translation through each row. All fit photographs contribute.
                a=a[j%8::8];b=b[j%8::8]
            x=np.empty((len(a),N),'f4')
            x[:,0]=128;x[:,1:]=p[a].reshape(-1,108)
            xf=x-100
            yf=b.astype('f4')-100
            xx0,xy0=moments(xf,yf)
            xx+=xx0;xy+=xy0
            count+=b.size
            square+=float((yf*yf).sum(dtype='f8'))
        return xx,xy,square,count
    s=accumulate(True);test=accumulate(False)
    print('Moments in',time.monotonic()-t,flush=True)
    def select(n,short=False,mono=False):
        mat=np.eye(N)[:1+n*12].T
        if short:
            dirs=[]
            for i in range(4):
                z=np.zeros((4,3,3))
                z[NEIGH[i]]=.5*np.eye(3)
                g=np.zeros((N,3))
                g[13+i*12:25+i*12]=z.reshape(12,3)
                dirs.append(g@L[:,None]if mono else g)
            mat=np.concatenate([mat[:,:13],*dirs],axis=1)
        return mat
    report={};models={}
    for key,x in [('center',select(1)),('luma4',select(5,True,True)),('rgb4',select(5,True)),('cross',select(5)),('full',select(9))]:
        b=x@np.linalg.solve(x.T@s[0]@x+1e3*np.eye(x.shape[1]),x.T@s[1])
        info=dict(fit=calc(b,s),calibrate=calc(b,test))
        print(key,info,flush=True)
        report[key]=info
        models[key]=b
    np.savez(CTX/'linear.npz',**models)
    put(CTX/'linear.json',dict(fitPositions=s[3]//48,calibrationPositions=test[3]//48,
           elapsed=time.monotonic()-t,metrics=report,arrays=filehash(CTX/'linear.npz')))
def project():
    z,code,pal,fit,y=train()
    p=pal[code].astype('f4').reshape(K,12)
    models=np.load(CTX/'linear.npz')
    def nearest(field):
        return pal[tree.query(field.reshape(-1,3),workers=1)[1]].reshape(-1,48)
    tree=cKDTree(pal)
    results={}
    for key in ['full','cross','luma4']:
        b=models[key].astype('f4')
        start=time.monotonic();sse=0;sse255=0;n=0
        for a,g in batch(z,fit,y,False):
            x=p[a].reshape(-1,108)-100
            raw=np.clip(x@b[1:]+(28*b[0]+100),0,255)
            q=nearest(raw)
            sse+=float(np.square(raw-g).sum(dtype='f8'))
            sse255+=int(np.square(q.astype('i4')-g).sum(dtype='i8'))
            n+=raw.size
        results[key]=dict(raw=sse/n,palette=sse255/n,elapsed=time.monotonic()-start)
        print(key,results[key],flush=True)
        put(CTX/'linear255.json',results)
if __name__=='__main__':
    fit()
    if '--palette'in sys.argv:project()
