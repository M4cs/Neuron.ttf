"""Train-only multiscale disc detector and polar boundary optimization.

The inner and outer contrast maps deliberately remain independent of the
connected-component and distance-peak detectors. No pixels are generated.
"""
from expand import *
from blend import edgeprint

def local(img,r):
    return nd.uniform_filter(img,size=2*r+1,mode='constant')

def proposals(c,s,q):
    # Approximate annuli with integral square bands, then check the contours on rays.
    f=s
    if c=='daisy':f=q['ivory']
    nx=X[::2,::2];ny=Y[::2,::2]
    candidates=[]
    for rad in [24,29,35,43,52,61]:
        a,b,d=[int(rad*x/2+.5)for x in (.35,.79,1.16)]
        v=f[::2,::2]
        sub=local(v,a);outer=local(v,b);ring=local(v,d)
        middle=(outer*float((2*b+1)**2)-sub*float((2*a+1)**2))/((2*b+1)**2-(2*a+1)**2)
        edge=(ring*float((2*d+1)**2)-outer*float((2*b+1)**2))/((2*d+1)**2-(2*b+1)**2)
        if c=='sunflowers':
            core=local((.58*(1-q['gold'])+.42*sat((172-q['y'])/116))[::2,::2],a)
        elif c=='daisy':core=local(q['gold'][::2,::2],a)
        else:core=sub
        close=np.exp(-.4*((nx-95.5)/58)**2-.4*((ny-63.5)/37)**2)
        frame=np.minimum(np.minimum(nx,191-nx),np.minimum(ny,127-ny))
        adjusted=(middle-.56*edge)*(.56+.44*core)*(.63+.37*close)*(.73+.27*min(1,rad/42))
        adjusted[(frame<rad*.78)|(core<.31)]=0
        iy,ix=np.unravel_index(adjusted.argmax(),adjusted.shape)
        strength=float(adjusted[iy,ix])
        if strength<(.248 if c in ('roses','tulips') else .188):continue
        candidates.append((strength,rad,int(nx[iy,ix]),int(ny[iy,ix])))
    return sorted(candidates,reverse=True)[:2]

def polar(c,s,q,x,y,r):
    angles=np.arange(120)*math.pi/60
    z=np.linspace(0,1.42,83)
    fx=x+r*np.cos(angles)[:,None]*z
    fy=y+r*np.sin(angles)[:,None]*z
    inside=(fx>=0)&(fy>=0)&(fx<192)&(fy<128)
    if np.mean(~inside[:,58])>.16:return
    ix=np.clip(np.rint(fx).astype('i4'),0,191)
    iy=np.clip(np.rint(fy).astype('i4'),0,127)
    spoke=s[iy,ix]*inside
    if c in ('daisy','sunflowers'):
        petal=(q['ivory'] if c=='daisy' else q['gold'])[iy,ix]*inside
        if ((petal[:,25:57]>.42).sum(1)>7).mean()<.70:return
        far=petal[:,62:80].mean(1)
        if (far>.47).mean()>.24:return
    affinity=nd.gaussian_filter1d(spoke,.70,axis=1)
    # Marginal likelihood of including each ray position, with a soft size prior.
    fit=np.cumsum(affinity-.49,axis=1)
    fit-=((z-.974)/.205)**2
    fit[:,:33]=-1000
    fit[:,75:]=-1000
    start=np.argmax(fit,axis=1)
    # A few ICM updates regularize neighboring ray endpoints, preserving petals.
    pick=start.copy()
    for _ in range(4):
        j=np.arange(len(z))[None,:]
        delta=np.minimum(10,np.abs(j-np.roll(pick,1)[:,None]))+np.minimum(10,np.abs(j-np.roll(pick,-1)[:,None]))
        pick=np.argmax(fit-delta*.087,axis=1)
    dist=np.hypot(X-x,Y-y)/r
    theta=(np.arctan2(Y-y,X-x)*60/math.pi)%120
    contours=np.interp(theta,np.arange(len(pick)+1),z[np.r_[pick,pick[0]]])
    ring=(dist<contours+.032)&(s>.335)
    seed=dist<(.43 if c in ('sunflowers','daisy') else .32)
    blob=nd.binary_fill_holes(nd.binary_closing(ring|seed,cross,iterations=1))
    lab,n=nd.label(blob,cross)
    blob=lab==lab[y,x]
    core=float(s[(dist>.36)&(dist<.69)].mean())
    trim=blob&(dist>.7)
    if core<.39 or trim.sum()<130:return
    # Require observed color change on the selected boundary, not a synthetic cut.
    rayid=np.arange(len(pick))
    inner=affinity[rayid,pick-2]
    outer=affinity[rayid,pick+3]
    concord=float((inner-outer>.19).mean())
    if concord<.59:return
    clip=float((outer>.5).mean())
    if clip>.24:return
    if c in ('tulips','roses') and s[seed].mean()<.48:return
    if c=='sunflowers' and q['gold'][seed].mean()>.60:return
    if c=='daisy' and q['gold'][seed].mean()<.27:return
    return blob,concord,clip

def radial():
    train,data=source()
    base=dst/'pilot';path=dst/'ring';path.mkdir(exist_ok=True)
    with np.load(base/'posterior.npz') as h:model=dict(h)
    accepted=[];alpha=[];start=time.monotonic()
    for i,(ix,r) in enumerate(train.items()):
        c=r['category']
        if c=='dandelion':continue
        image=data[ix]
        assert digest(image)==r['resized']
        q=maps(image)
        pool=[]
        for key in groups[c] if c!='daisy' else ['ivory']:
            s=prior(image,q,c,key,model[c+'_'+key])
            for strength,rad,x,y in proposals(c,s,q):
                part=polar(c,s,q,x,y,rad)
                if not part:continue
                blob,concord,clip=part
                peak=float(nd.distance_transform_edt(blob).max())
                out=inspect(image,q,c,key,s,blob,peak,clip*.50)
                if not out:continue
                info,a=out
                info.update(discQuality=concord)
                info['score']*=min(1,concord/.8)
                pool.append((info,a))
        if pool:
            best,a=max(pool,key=lambda x:x[0]['score'])
            if best['score']<.155:continue
            raw=marks(image,a)
            metric=markscore(q,a>127)
            tag=reject({**raw,'category':c})
            best.update(**raw,problem=tag,reject='text' if metric>=6 else None,text=metric,edgePrint=edgeprint(image,a))
            best.update(category=c,index=ix,split='train',owner=r['owner'],maskIndex=len(accepted),alphaSHA=digest(a),
                        keySource=r['key'],credit=r['credit'],originalSHA=r['sha256'],pixelsSHA=r['resized'],license=r['license'])
            accepted.append(best);alpha.append(a)
        if i%500==499:print(i+1,len(accepted),round(time.monotonic()-start,2),'s',flush=True)
    np.save(path/'alpha.npy',np.stack(alpha))
    (path/'ranked.jsonl').write_bytes(''.join(json.dumps(r)+'\n'for r in accepted).encode())
    known={json.loads(s)['index'] for s in(dst/'v2'/'ranked.jsonl').read_bytes().splitlines()} if (dst/'v2'/'ranked.jsonl').exists() else set()
    for c in CATS:
        pool=sorted([r for r in accepted if r['category']==c and not r['problem'] and not r['reject'] and r['edgePrint']<.185],key=lambda r:-r['score'])
        print(c,len(pool),'fresh',sum(1 for r in pool if r['index']not in known),[(j,round(pool[j]['score'],3))for j in [0,10,20,30,40,50,70,100] if j<len(pool)],flush=True)
if __name__=='__main__':radial()
