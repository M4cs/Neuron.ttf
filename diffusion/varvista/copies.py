"""Copy-sensitive numerical controls beyond nearest RGB. No data writes outside vista."""
from metrics import *
from gallery import credits,show
from proof import board,render,display
CROPS=(None,(6,4),(0,0),(12,0),(0,8),(12,8))
def half_seven(a,k):
    # Split each seven consecutive source samples at exactly 3.5 to form two area means.
    dims=list(a.shape)
    assert dims[k]%7==0
    s=dims[k]//7
    u=a.reshape(*dims[:k],s,7,*dims[k+1:])
    u=np.moveaxis(u,k+1,0)
    mid=.5*u[3]
    p=u[0]+u[1]+u[2]+mid
    q=u[4]+u[5]+u[6]+mid
    return np.stack([p,q],k+1).reshape(*dims[:k],2*s,*dims[k+1:])*(1/3.5)
def crop(a,pos):
    if pos is None:return pool(a,4)
    x,y=pos
    return half_seven(half_seven(a[:,y:y+56,x:x+84,:],1),2)
def standardized(x):
    # Each channel gets its own offset. Common contrast normalization retains chroma ratios.
    z=x-x.mean((1,2),keepdims=True)
    return unit(z.reshape(len(z),-1))
def transformed(q,bank,*,verbose=False):
    """Maximum centered cosine among twelve transformed views per candidate.
    Return the highest and second highest similarity to distinct source photos.
    q must already be 24x16 float32, bank must be 96x64 float32.
    """
    assert q.shape[1:]==(16,24,3) and bank.shape[1:]==(64,96,3)
    query=standardized(q)
    peak=np.full((len(q),len(bank)),-2.,dtype='f')
    code=np.zeros(peak.shape,dtype='u1')
    for k,pos in enumerate(CROPS):
        if verbose:print('search',k+1,'/',len(CROPS),flush=True)
        original=crop(bank,pos)
        for orientation,z in enumerate((original,original[:,:,::-1,:])):
            sim=query@standardized(z).T
            win=sim>peak
            code[win]=2*k+orientation
            np.maximum(peak,sim,out=peak)
    idx=np.arange(len(q))
    first=peak.argmax(1)
    val=peak[idx,first].copy()
    trans=code[idx,first].copy()
    peak[idx,first]=-2.
    second=peak.max(1)
    return first,val,trans,second
def positive(bank):
    """Known copy controls. 180 distinct train photos across the twelve exact search variants."""
    rng=np.random.default_rng(12971)
    ids=rng.choice(len(bank),180,replace=False)
    qs=[];spec=[]
    for j,i in enumerate(ids):
        key=j%12
        z=crop(bank[i:i+1],CROPS[key//2])
        if key%2:z=z[:,:,::-1]
        z=z*.81+np.array([7.,14.,21.],dtype='f')
        qs.append(z[0]);spec.append(key)
    return np.stack(qs),ids,np.asarray(spec)
def spec(k):
    return dict(crop=CROPS[int(k)//2],mirrored=bool(k%2))
def copy_sheet(name,generated,labels,seeds,guide,train,source,best):
    ids,score,trans,second=best
    assert len(ids)==len(generated)
    names=classes()
    for start in range(0,len(names),7):
        key=name+'-'+str(1+start//7)
        images=[];captions=[];refs=[];cells=[]
        for i in range(start,min(len(names),start+7)):
            js=np.flatnonzero((labels==i)&(guide==1.7))
            for j in (js[0],js[np.argmax(score[js])]):
                h=ids[j];r=source[h]
                images.extend([generated[j],train[h]])
                refs.append(('train',r))
                captions.extend(['SEED '+str(seeds[j]),'ID '+str(r['index'])+' / CORR '+str(round(float(score[j]),3))])
                cells.extend([dict(kind='generated',seed=int(seeds[j]),category=names[i],cfg=1.7),
                              dict(kind='train',index=r['index'],score=float(score[j]),searchTransform=spec(trans[j]))])
        credits(key,refs,cells)
        render(board(key,'Vista / crop and reflection search',
               'PRIVATE / REAL PHOTOS / CREDITS IN ADJACENT JSON AND LICENSE.TXT / ORIGINAL PHOTOS SHOWN / 24 X 16 CORRELATION',
               ['FIRST SEED','TRAIN','CLOSEST SEED','TRAIN'],list(map(display,names[start:start+7])),show(np.array(images)),labels=captions))
def known_run():
    rows,y,x=ref('train')
    z,ids,variants=positive(x)
    i,v,tr,runner=transformed(z,x)
    # At least 175/180 IDs should be recovered if this diagnostic is sound.
    assert int((i==ids).sum())>=175
    print('Known copies',int((i==ids).sum()),'transforms',int((tr==variants).sum()),
          'min score',float(v.min()),'max runner',float(runner.max()))

def jittered(bank):
    """Numerical 24x16 probes, approximate training transforms outside the exact copy search.
    Random tilt +/- 7.5 degrees, 81-100% field of view, small pan, intensity and noise.
    """
    rng=np.random.default_rng(38300)
    ids=rng.choice(len(bank),180,replace=False)
    y,x=np.mgrid[-31.5:32,-47.5:48].astype('f')
    values=[]
    for i in ids:
        a=rng.uniform(-np.pi/24,np.pi/24)
        scale=rng.uniform(.81,1.)
        sx=scale*rng.choice([-1,1])
        rx=47.5+sx*np.cos(a)*x-scale*np.sin(a)*y+rng.uniform(-40,40)*(1-scale)
        ry=31.5+scale*np.cos(a)*y+sx*np.sin(a)*x+rng.uniform(-26,26)*(1-scale)
        rx=95.-np.abs(95.-np.abs(rx));ry=63.-np.abs(63.-np.abs(ry))
        xx=np.clip(rx.astype(int),0,94);yy=np.clip(ry.astype(int),0,62)
        dx=rx-xx;dy=ry-yy
        z=bank[i]
        q=(((1-dx)*(1-dy))[:,:,None]*z[yy,xx]+
           (dx*(1-dy))[:,:,None]*z[yy,xx+1]+
           ((1-dx)*dy)[:,:,None]*z[yy+1,xx]+
           (dx*dy)[:,:,None]*z[yy+1,xx+1])
        q=pool(q[None],4)[0]*rng.uniform(.87,1.07)+rng.normal(0,4.,(16,24,3))
        values.append(q)
    return np.array(values,dtype='f'),ids

def compare_all(q,y,seeds,g,train,source,control):
    z,ids,variants=positive(train)
    jit,ji=jittered(train)
    q0=pool(q,4);hold=pool(control,4)
    key1=len(q);key2=key1+len(hold);key3=key2+len(z)
    got=transformed(np.concatenate([q0,hold,z,jit]),train,verbose=True)
    gen=tuple(k[:key1] for k in got)
    real=tuple(k[key1:key2] for k in got)
    pi,pval,ptr,ps=tuple(k[key2:key3] for k in got)
    ii,ival,itr,ins=tuple(k[key3:] for k in got)
    threshold=np.quantile(real[1],.99)
    names=classes()
    def report(vals):
        a,b,c,d=vals
        return dict(count=len(a),similarity=summary(b),margin=summary(b-d),
                    aboveRealP99=int((b>threshold).sum()),above095=int((b>.95).sum()),above099=int((b>.99).sum()),
                    distinctClosest=len(np.unique(a)))
    report_out=dict(metric='Best RGB normalized similarity over 12 crop/reflect views per source, per-channel means removed',
                    naturalP99=float(threshold),testToTrain=report(real),sampleToTrain=report(gen),
                    byGuidance={str(v):report(tuple(d[g==v] for d in gen)) for v in np.unique(g)},
                    perClass={k:report(tuple(d[y==i] for d in gen)) for i,k in enumerate(names)},
                    knownExact=dict(count=len(ids),idCorrect=int((pi==ids).sum()),transformCorrect=int((ptr==variants).sum()),
                                    score=summary(pval),aboveRealP99=int((pval>threshold).sum())),
                    knownOffGrid=dict(count=len(ji),idCorrect=int((ii==ji).sum()),score=summary(ival),
                                  aboveRealP99=int((ival>threshold).sum()),above095=int((ival>.95).sum())))
    def records(values):
        a,b,c,d=values
        return [dict(i=j,dataset=source[aa]['dataset'],index=source[aa]['index'],similarity=float(bb),transform=spec(cc),runnerUp=float(dd))
                for j,(aa,bb,cc,dd) in enumerate(zip(a,b,c,d))]
    dump(BASE/'search.json',dict(summary=report_out,generated=records(gen),held=records(real)))
    copy_sheet('nearest-aligned',q,y,seeds,g,train,source,gen)
    return report_out

if __name__=='__main__':known_run()
