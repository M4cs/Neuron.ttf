"""A second offline check of spatial frequency and color weighting at fixed byte count."""
from wide_fidelity import *


class ColorFitter(FidelityFitter):
    def __init__(self,threads=2,weights=(1,2,.6,3,.25,1.4),neighbor=0.,
                 risk=1.1,sharpen=1.,cache=None,steps=1,smooth=0.,**kwargs):
        self.weights=np.asarray(weights,dtype='f').reshape(3,2)
        self.neighbor=neighbor
        self.iters=steps

        self.smooth=smooth
        base=np.array([[1,1,1,1],[1,1,-1,-1],[1,-1,1,-1],[1,-1,-1,1]],'f')/2
        unit=LUMA/np.linalg.norm(LUMA)
        neutral=np.outer(unit,unit)
        # Orthonormal 2x2 patch transform followed by a rotation in color space.
        p=self.weights[[0,1,1,2]]**.5
        factors=p[:,0,None,None]*np.eye(3)+(p[:,1]-p[:,0])[:,None,None]*neutral
        self.M=np.einsum('ab,acd->bcad',base,factors).reshape(12,12).astype('f')
        super().__init__(threads,locked=True,risk=risk,sharpen=sharpen,cache=cache,**kwargs)
        self.tones=self.means.reshape(-1,4,3).mean(1)
    def embed(self,pixels):return pixels.reshape(-1,12)@self.M
    def project(self,proj):
        if not self.neighbor and not self.smooth:return super().project(proj)
        target=blocks(proj)
        target_avg=target.mean(-2)
        z=target+(self.sharpen-1)*(target-target_avg[...,None,:])
        colors=self.embed(z)
        n=colors.shape[0]
        # Retain plausible responses whose posterior means differ in hue.
        cost,ids=self.tree.query(np.c_[colors,np.zeros(n)],k=5,workers=self.threads)
        baseline=ids[:,0].reshape(len(z),64,96)
        cost=(cost*cost).astype('f')/12
        delta=self.tones[ids]-target_avg.reshape(n,1,3)
        # Penalize the lowpass average of signed reconstruction error.
        # Four checkerboard groups so no simultaneously changing labels interact.
        error=delta[:,0].copy().reshape(*target_avg.shape)
        corners=np.indices(error.shape[:3])
        masks=(corners[1]%2*2+corners[2]%2).ravel()
        d2=(delta**2).mean(-1)
        for j in range(self.iters):
            for k in [0,3,1,2]:
                ii=np.flatnonzero(masks==k)
                p=np.pad(error,((0,0),(1,1),(1,1),(0,0)),mode='edge')
                u,d,l,r=p[:,:-2,1:-1],p[:,2:,1:-1],p[:,1:-1,:-2],p[:,1:-1,2:]
                far=(p[:,:-2,:-2]+p[:,2:,2:]+p[:,:-2,2:]+p[:,2:,:-2])/4
                side=(u+d+l+r)/4
                vector=((2*self.neighbor-2*self.smooth)*side+self.neighbor*far).reshape(n,3)[ii]
                local=cost[ii]+.5*(self.neighbor+self.smooth)*d2[ii]
                local+=(delta[ii]*vector[:,None]).mean(2)
                idx=np.argmin(local,-1)
                error.reshape(n,3)[ii]=delta[ii,idx]
                baseline.reshape(n)[ii]=ids[ii,idx]
        return baseline.astype('<u2')

sweeps={
'Y':dict(weights=(1,2,.6,3,.25,1.4)),
'Y2':dict(weights=(1,3,.6,4,.2,1.5)),
'V':dict(weights=(1,1.7,.4,2.5,.2,.9)),
'N':dict(weights=(1,1.5,.7,2,.4,1.2),risk=.9),
'A':dict(weights=(1,2,.55,2.4,.4,1.7),risk=1.35),
'B':dict(weights=(1,2,.6,3,.25,1.4),risk=1.3,sharpen=1.06),
'C':dict(weights=(1,1.3,.6,1.6,.25,1.2),risk=1.06,sharpen=1.06),
}
for i,(neighbor,smooth) in enumerate([(.15,.0),(.45,.0),(.75,.0),(.25,.2),(.5,.35),(.0,.5)]):
    sweeps['freq'+str(i)]=dict(weights=(1,2,1.35,2.7,1.35,2.7),risk=1.35,
                               sharpen=1.12,neighbor=neighbor,smooth=smooth)

def sweep(names):
    from wide_fidelity_study import LAB,DATA,Iris,DEV,DRAWS,tape,measures,stats,sim,SETTINGS
    from scipy.ndimage import uniform_filter
    import time
    m=Iris(LAB/'first-fit',False)
    x=np.load(DATA/'samples.npy',mmap_mode='r')
    draws=[tape(m,s)for s in DRAWS[:4]]
    cache=responses()
    def metrics(pix,goal):
        r=measures(pix,goal)
        diff=pix-goal
        for win in (3,11):r[f'rgb{win}']=float(np.sqrt((uniform_filter(diff,(win,win,1))**2).mean()))
        return r
    for name in ['tied']+list(names):
        start=time.monotonic()
        if name=='tied': f=FidelityFitter(2,cache=cache,**dict(SETTINGS)['tied'])
        else:f=ColorFitter(2,cache=cache,**sweeps[name])
        values=[]
        for j in DEV:
            target=x[j,0].mean(1,dtype='f')
            r=f.project(target)
            for p,s,a in draws:
                center=int(p[3]//16)
                y=sim(m,r[center],s,a)
                values.append(metrics(y,target[center]))
        v=stats(values)
        print(name,round(time.monotonic()-start,2),' '.join(f'{k}={v[k]:.4f}'for k in ('rgb','luma','rgb3','rgb11','edgeCos','ssim','flat_noise','energy')),flush=True)
if __name__=='__main__':
    from threadpoolctl import threadpool_limits
    import sys
    with threadpool_limits(limits=1):sweep(sys.argv[1:] or list(sweeps))
