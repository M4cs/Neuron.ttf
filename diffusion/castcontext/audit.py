"""Independent NumPy audit of every conditional export. No PyTorch or native shaper."""
from inputs import np,ROOT,OUT,HIGH,K,R,METHODS,load,save,sha,check,load_npz
from audit_export import classify

def transitions(name):
    values=OUT/name/'transition.u16'
    digest=load(ROOT/'exports.json')[name]['transition']
    check(values,digest)
    return np.fromfile(values,dtype='<u2').reshape(R,-1,32)
def network(name,d):
    m=load(ROOT/f'{name}.json')
    check(ROOT/f'{name}.npz',m['weights'])
    w={k:v.astype('float64') for k,v in load_npz(ROOT/f'{name}.npz').items()}
    q=transitions(name)
    k=int(np.sqrt(q.shape[1]))
    ctx=np.eye(k)[np.array([(j%k,j//k) for j in range(k*k)])].reshape(k*k,2*k)
    c=d['counts'].astype('float64')
    with np.errstate(divide='ignore'):
        logp=np.log(c/c.sum(-1,keepdims=True))
    errors=0
    for i in range(0,R,32):
        r=slice(i,i+32)
        z=np.repeat(w['r.weight'][r,None],k*k,axis=1)
        x=np.concatenate((z,np.broadcast_to(ctx,(len(z),*ctx.shape))),axis=2)
        for j in (0,2,4):
            x=x@w[f'net.{j}.weight'].T+w[f'net.{j}.bias']
            if j<4:x=x/(1+np.exp(-x))
        expected=classify(logp[r,None]+x,d['support'][r,None],.45)
        errors+=int(np.count_nonzero(expected!=q[r]))
    assert errors==0,(name,errors)
    return {'sizes':{name:q.size},'mismatches':errors}
def joint(name,d):
    spec=load(ROOT/f'posterior-{name}.json')
    source=ROOT/f'posterior-{name}.npz'
    check(source,spec['histogram'])
    h=load_npz(source)['counts']/32768
    assert np.array_equal(h.sum((1,2)),d['counts'])
    a,b=spec['alpha'],spec['beta']
    bins=transitions('factor-'+name),transitions('posterior-'+name)
    gates={}
    if name=='edge9':
        for threshold in [0,25,50,75]:
            key=f'review{threshold}-edge9'
            source=OUT/key/'review.u16'
            check(source,load(ROOT/'exports.json')[key]['review'])
            gates[threshold]=np.fromfile(source,'<u2').reshape(R,81)
    errors=0
    for i in range(0,R,32):
        r=slice(i,i+32)
        v=h[r]
        # Evaluate the learned factorization from sufficient statistics for each expert.
        count=d['counts'][r].astype('float64')
        count+=.5*(count>0)
        prior=(count/count.sum(-1,keepdims=True))[:,None,None,:]
        row=v.sum(1,keepdims=True)
        col=v.sum(2,keepdims=True)
        left=(row+a*prior)/(row.sum(-1,keepdims=True)+a)
        up=(col+a*prior)/(col.sum(-1,keepdims=True)+a)
        f=left*up/np.where(prior==0,1.,prior)
        f=f/f.sum(-1,keepdims=True)
        joint=(v+b*f)/(v.sum(-1,keepdims=True)+b)
        for pdf,table in zip((f,joint),bins):
            with np.errstate(divide='ignore'):scores=np.log(pdf.reshape(-1,81,32))
            expected=classify(scores,d['support'][r,None],.45)
            errors+=int(np.count_nonzero(expected!=table[r]))
        if gates:
            flat=joint.reshape(-1,81,32)
            best=flat.argmax(-1)
            ids=np.take_along_axis(d['support'][r,None],best[...,None],axis=2)[...,0]
            for threshold,gate in gates.items():
                expected=np.where(flat.max(-1)>=threshold/100,ids,K)
                errors+=int(np.count_nonzero(expected!=gate[r]))
    assert errors==0,(name,errors)
    sizes={'factor-'+name:bins[0].size,'posterior-'+name:bins[1].size}
    sizes.update({f'review{k}-edge9':g.size for k,g in gates.items()})
    return {'sizes':sizes,'mismatches':errors}
def main():
    check(HIGH/'head.npz',load(HIGH/'freeze.json')['histogram'])
    d=load_npz(HIGH/'head.npz')
    summary={}
    for function,names in [(network,METHODS),(joint,('bit9','edge9'))]:
        for name in names:
            out=function(name,d)
            summary.update(out['sizes'])
            print(name,out,flush=True)
    save(ROOT/'audit.json',dict(entries=sum(summary.values()),mismatches=0,models=summary,
                    support=sha(HIGH/'head.npz'),training=load(HIGH/'freeze.json')['fittedFrom']))
if __name__=='__main__':main()
