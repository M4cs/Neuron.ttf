"""Staged oracle and posterior ablations. CPU, no training."""
from common import *
import functools
def ping(*a):print(*a,flush=True)
@functools.lru_cache(maxsize=1)
def posteriors():
    s=get(BASE/'sampler.json')
    quant=s['levels']
    bins=np.arange(81)[:,None]//(3**np.arange(4))%3
    v=np.arange(s['steps'])[:,None,None]/s['steps']
    probs=np.where(bins==0,1-v,v/2.).prod(-1).mean(0)
    freq=np.repeat(probs/quant,quant)
    assert abs(freq.sum()-1.)<1e-7
    z=np.fromfile(BASE/'transition.u16','<u2').reshape(R,81,32)
    ids=z[:,:,::32//quant]
    def scatter(palette):
        w=palette.shape[1]; p=np.empty((R,w,16),'f4')
        for i in range(0,R,128):
            j=ids[i:i+128];n=len(j)
            idx=palette[j.reshape(n,-1)] + (np.arange(n*w,dtype='i4').reshape(n,1,w)*16)
            p[i:i+n]=np.bincount(idx.ravel(),weights=np.broadcast_to(freq[None,:,None],idx.shape).ravel(),minlength=n*w*16).reshape(n,w,16)
        assert np.max(np.abs(p.sum(-1)-1.))<2e-6
        return p
    p,lo=scatter(book),scatter(small)
    pal=birds.PALETTE.astype('f4')/255.
    matrix=np.eye(16,dtype='f4')+.55*(1.-np.abs(pal[:,None]-pal[None]).mean(-1))
    joint=p@matrix+.17*(lo@matrix).reshape(R,2,2,16).repeat(2,1).repeat(2,2).reshape(R,16,16)
    return p,joint
def best(x,basis,nearest=False):
    basis=basis.reshape(len(basis),-1)
    x=x.reshape(len(x),-1)
    norm=((basis*basis).sum(1)*.5) if nearest else 0.
    y=np.empty(len(x),'i4')
    for i in range(0,len(x),384):
        scores=x[i:i+384]@basis.T
        if nearest:scores-=norm
        y[i:i+384]=scores.argmax(1)
    return y
def uniq(a):
    v,idx=np.unique(a.reshape(-1,a.shape[-1]),axis=0,return_inverse=True)
    return v,idx.reshape(a.shape[:-1])
def decoded(p,r):
    return undo(p.argmax(-1).astype('u1')[r])
def nearest(ref,rep):
    t=tiles(ref)
    v,idx=uniq(t)
    obs=np.eye(16,dtype='f4')[v]
    ping('unique',len(v),'projecting nearest4')
    yield 'oracle4',undo(book[best(obs,np.eye(16,dtype='f4')[book])[idx]])
    p,_=posteriors()
    ping('posterior')
    r=best(obs,p,True)[idx]
    yield 'posteriorMode',decoded(p,r)
    yield 'posteriorSample',rep(r)
    r=best(obs,p)[idx]
    yield 'expectedSample',rep(r)
    yield 'actualMode',decoded(p,fused)
    def subtiles(t):return t.reshape(-1,2,2,2,2).transpose(0,1,3,2,4).reshape(-1,4)
    sub=np.unique(subtiles(book),axis=0)
    xx,ix=uniq(subtiles(t))
    ping('2x2 vocabulary',len(sub))
    y=sub[best(np.eye(16,dtype='f4')[xx],np.eye(16,dtype='f4')[sub])[ix]]
    yield 'oracle2',undo(y.reshape(-1,2,2,2,2).transpose(0,1,3,2,4))
def safe(a):return a/np.maximum(1.e-12,a.sum(-1,keepdims=True))
def mixed_stages(rep):
    mc=np.load(BASE/'factors.npz')['mixedCenters'].astype('f4')
    wc=np.load(OUT/'varjoint50/distribution.npz')['centers'].astype('f4')
    p,joint=posteriors()
    trans=safe(mc.reshape(-1,16,17)**2)
    bg=safe(wc.reshape(-1,16,16)**2)
    v,idx=uniq(np.stack((actors[mixed]-R-1,worlds[mixed]),-1))
    h=trans[v[:,0]]
    probs=h[...,:16]+h[...,16:]*bg[v[:,1]]
    r=fused.copy()
    ping('mixed',len(v),'unpool')
    r[mixed]=best(np.sqrt(probs),wc,True)[idx]
    yield 'unpool',rep(r)
    r[mixed]=best(probs,joint)[idx]
    yield 'unpoolPrism',rep(r)
    # Reconstruct representative world IDs exactly from their route's fixed points.
    route=np.fromfile(BASE/'route.u16','<u2')
    table=np.fromfile(BASE/'fusion.u16','<u2').reshape(-1,len(mc))
    assert np.array_equal(table[route[v[:,1]],v[:,0]][idx],fused[mixed])
def main():
    ref,z=masks()
    rep=tapes()
    results=dict(native=f['native'])
    for method in [nearest(ref,rep),mixed_stages(rep)]:
        for k,x in method:
            results[k]=x
            scores=evaluate(ref,z,x)
            ping(k,*[f'{key}={scores[key]}' for key in ['all','ink','mixed','eye','spoke','gap']])
    np.savez_compressed(ROOT/'stages.npz',**results)
if __name__=='__main__':main()

