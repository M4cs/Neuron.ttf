"""Train a directional histogram with joint prediction backed off to the two learned axis marginals.

All threshold selection sees training rows only. The public Cast entropy schedule, support, macro
selectors and decoder stay frozen. No additional work is executed by the shaper.
"""
from inputs import np,ROOT,OUT,HIGH,K,R,T,load,save,check,sha,params,frozen,neighbor_ids,training_labels
from emit import Context,panel,store_images
from denoise import lower
import torch,hashlib,time,sys

def histogram(d,ids,name='edge9'):
    tags,pairs,radix,k=params(name)
    r,y=training_labels(d)
    mask=np.zeros(len(r),bool)
    mask[ids]=True
    keep=(y>=0)&mask[:,None,None]
    code=(32*r[keep].astype('int32')+y[keep]).astype('int32')
    raw=np.zeros(len(code),dtype='int32')
    for j,side in enumerate(neighbor_ids(d['z'])):
        raw+=radix**j*tags[j,side[keep]].astype('int32')
    # Collapse duplicate rank / raw edge patterns before accounting for all 16 disclosure states.
    h=np.bincount(code*radix**4+raw)
    keys=np.flatnonzero(h)
    n=h[keys]
    del h
    key,edge=np.divmod(keys,radix**4)
    role,key_y=np.divmod(key,32)
    facing=[edge//(radix**j)%radix for j in range(4)]
    result=np.zeros(R*k*k*32,dtype='float64')
    t=np.arange(T,dtype='float64')/T
    for i in range(16):
        visible=[(e if i&(1<<j) else np.zeros_like(e)) for j,e in enumerate(facing)]
        p=round(float((t**i.bit_count()*(1-t)**(4-i.bit_count())).mean()),16)
        a=pairs[0,visible[0]+radix*visible[1]].astype('int32')
        b=pairs[1,visible[2]+radix*visible[3]].astype('int32')
        index=((role*k+b)*k+a)*32+key_y
        result+=np.bincount(index,weights=n*p,minlength=len(result))
    assert result.sum()==keep.sum()
    print('histogram',name,len(ids),len(code),len(keys),flush=True)
    return result.reshape(R,k,k,32)

def prior(h,d):
    a=h.sum((1,2))+.5*(d['counts']>0)
    return (a/a.sum(-1,keepdims=True))[:,None,None,:]

def smooth(n,back,alpha):
    return (n+alpha*back)/(n.sum(-1,keepdims=True)+alpha)

def factored(h,p,alpha):
    # Two directional open-set estimates sharing the same 32-way support.
    a=smooth(h.sum(1,keepdims=True),p,alpha)
    b=smooth(h.sum(2,keepdims=True),p,alpha)
    prob=a*b/np.where(p>0,p,1.)
    return prob/prob.sum(-1,keepdims=True)

def calibrate(h,d,v):
    p=prior(h,d)
    def loss(prob):
        return float(-(v*np.log(np.maximum(prob,1e-50))).sum()/v.sum())
    baseloss=loss(p)
    candidates=[.125,.25,.5,1,2,4,8,16,32,64,128,256,512,1024]
    marginal=[dict(alpha=x,nats=loss(factored(h,p,x))) for x in candidates]
    alpha=min(marginal,key=lambda x:x['nats'])['alpha']
    q=factored(h,p,alpha)
    joint=[dict(beta=x,nats=loss(smooth(h,q,x))) for x in candidates]
    beta=min(joint,key=lambda x:x['nats'])['beta']
    print('train calibration',baseloss,'marginal',min(marginal,key=lambda x:x['nats']),'joint',
          min(joint,key=lambda x:x['nats']),flush=True)
    return dict(alpha=alpha,beta=beta,prior=baseloss,marginal=marginal,joint=joint)

def lower_hist(prob,d):
    k=prob.shape[1]
    table=np.empty((R,k*k,32),dtype='<u2')
    support=torch.from_numpy(d['support'].astype('int64'))
    for ix in torch.arange(R).split(64):
        logits=torch.from_numpy(prob[ix.numpy()].reshape(-1,32)).log()
        quant=lower((logits/.45).softmax(-1),support[ix.repeat_interleave(k*k)])
        table[ix.numpy()]=quant.reshape(-1,k*k,32)
    return table

def fit(name,d):
    tick=time.perf_counter()
    permutation=np.random.default_rng(591734).permutation(len(d['z']))
    cal,sub=permutation[:1584],permutation[1584:]
    assert len(np.intersect1d(cal,sub))==0
    settings={'training':sha(HIGH/'training.npz'),'seed':591734,'rows':len(sub),
              'calibration':len(cal),'order':hashlib.sha256(permutation.astype('<u2').tobytes()).hexdigest(),
              'dictionary':sha(ROOT/'dictionary.npz'),'temperature':.45}
    h=histogram(d,sub,name)
    v=histogram(d,cal,name)
    settings.update(calibrate(h,d,v))
    h+=v
    assert np.array_equal(h.sum((1,2)),d['counts'])
    out=ROOT/('posterior-'+name+'.npz')
    # Expected counts include every exposure pattern. They are integer multiples of 1/32768.
    u=(h*32768).astype('uint64')
    assert np.array_equal(u/32768,h)
    np.savez_compressed(out,counts=u)
    settings.update(histogram=sha(out),positive=int(np.count_nonzero(h)),total=int(h.size))
    save(ROOT/('posterior-'+name+'.json'),settings)
    print(name,'seconds',round(time.perf_counter()-tick,1),flush=True)
    return h,settings

def main(names):
    d=frozen()
    results=load(ROOT/'exports.json')
    for basis in names:
        h,spec=fit(basis,d)
        a=factored(h,prior(h,d),spec['alpha'])
        b=smooth(h,a,spec['beta'])
        # Sampling receives only public strings. All fit and calibration operations have already finished.
        _,_,r,s,q=panel()
        for label,p in [('factor',a),('posterior',b)]:
            name=label+'-'+basis
            context=Context(name,lower_hist(p,d))
            context.materialize(2)
            z=list(context.run(r,s,q))[-1]
            row=store_images(name,z)
            row.update(transition=sha(context.dir/'transition.u16'),bytes=context.table.nbytes)
            results[name]=row
    save(ROOT/'exports.json',results)
if __name__=='__main__':main(sys.argv[1:] or ['edge9'])
