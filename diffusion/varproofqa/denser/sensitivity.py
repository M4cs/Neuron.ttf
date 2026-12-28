"""Counterfactual CPU exports from frozen learned logits and alternative in-font tape layouts."""
from attribution import *

def inverse(logits,support,temperature,levels):
    x=logits/temperature
    x=np.exp(x-x.max(-1,keepdims=True))
    cdf=np.rint((x/x.sum(-1,keepdims=True)).cumsum(-1)*2**40)/2**40
    cdf[:,-1]=1.
    assert 32%levels==0
    out=np.empty((len(cdf),levels),dtype='<u2')
    for k in range(levels):
        n=np.count_nonzero(cdf<(k+.5)/levels,axis=-1)
        out[:,k]=support[np.arange(len(n)),n]
    return out.repeat(32//levels,axis=1)

def tables():
    d=OUT/'varpantry'
    pars={key:arr.astype(np.float64) for key,arr in packed(d/'weights.npz').items()}
    counts=HIST['counts'].astype(np.float64)
    with np.errstate(divide='ignore'):
        prior=np.log(counts/counts.sum(-1,keepdims=True))
    assert np.array_equal(inverse(prior,HIST['support'],.48,8),PRIOR)
    c=np.arange(81)[:,None]//(3**np.arange(4))%3
    neighborhood=np.eye(3)[c].reshape(81,12)
    settings={'base':(.48,8,1.),'Q32':(.48,32,1.),'T70':(.70,8,1.),'T100':(1.,8,1.),'guided':(.48,8,2.)}
    store={key:np.empty_like(DRAW) for key in settings}
    for a in range(0,len(prior),32):
        rows=np.arange(a,a+32).repeat(81)
        x=np.column_stack((pars['r.weight'][rows],np.tile(neighborhood,(32,1))))
        for j in [0,2,4]:
            x=x@pars[f'net.{j}.weight'].T+pars[f'net.{j}.bias']
            if j!=4:x=x/(1.+np.exp(-x))
        missing=x[::81].repeat(81,axis=0)
        for name,(temperature,q,strength) in settings.items():
            logits=prior[rows]+x+(strength-1)*(x-missing)
            store[name][a:a+32]=inverse(logits,HIST['support'][rows],temperature,q).reshape(32,81,32)
    assert np.array_equal(store['base'],DRAW),np.count_nonzero(store['base']!=DRAW)
    return store

def repeat_blocks(x,n):
    if n==1:return x
    return x[...,::n,::n].repeat(n,-1).repeat(n,-2)
def schedule(q,name):
    t=q['timing'];u=q['roll']
    if name.startswith('cluster'):return t,repeat_blocks(u,int(name[-1]))
    if name=='order4':return repeat_blocks(t,4),u
    if name=='mixed4':return repeat_blocks(t,4),repeat_blocks(u,4)
    return t,u
def altered(raw,t,u,alphabet):
    # Only change the effective draw or reveal bits. Keep the two lower timing bits.
    phrase,noise=held(raw).split('|')
    v=np.array([alphabet.index(c) for c in noise[1:-1]],dtype='u1').reshape(64,96,2)
    v[...,0]=4*t+v[...,0]%4
    v[...,1]=u
    return phrase+'|'+alphabet[0]+''.join(alphabet[j] for j in v.ravel())+'.'

def row(m,q,name,lookup):
    t,u=schedule(q,name)
    net=SimpleNamespace(groups=m.groups,mask=m.mask,steps=m.steps,draw=lookup)
    z=list(replay(net,q['r'][0],t,u))[-1]
    if name=='base':assert np.array_equal(z,q['full'][0])
    means=HISTMODE[q['r'][0]]
    ref=decode(means,BOOK)
    pix=decode(z,BOOK)
    d=spread(z,fields(q),True)
    p=pair(z,means,fields(q))
    d.update(vsMode=p['pixels'],extraIsolatedColors=p['newIsolatedColorsPerImage'],rgb8VsMode=p['rgb8MAE'],
             strongVsMode=p['strongCells'],strongNativePair=float(pair(z,q['full'][0])['strongCells']))
    # Edges use four-neighbor changes of palette IDs. Against the empirical mode for this layout only.
    common=0.;countEdge=0.
    for axis in [-1,-2]:
        a=np.diff(pix,axis=axis)!=0;b=np.diff(ref,axis=axis)!=0
        common+=2*np.count_nonzero(a&b)
        countEdge+=np.count_nonzero(a)+N*np.count_nonzero(b)
    d['modeEdgeF1']=100*common/countEdge
    return z,d

def experiment():
    t0=time.monotonic();stock=tables()
    print('Exact dense forward export in',round(time.monotonic()-t0,3),'s',flush=True)
    m=model()
    names=CONFIG['sensitivity']
    data={name:[] for name in names}
    for k,p in enumerate(ALL):
        q=raw_cache(k);arrays={}
        for name in names:
            z,d=row(m,q,name,stock.get(name,DRAW))
            data[name].append(d)
            arrays[name]=z
        np.savez_compressed(CACHE/f'variants-{k}.npz',**arrays)
        print('Evaluated',p,flush=True)
    out={}
    for name,rows in data.items():
        groups={key:average(t) for key,t in [('handling',rows[:3]),('legacy',rows[3:]),('all',rows)]}
        out[name]=dict(groups=groups,cases=[dict(prompt=p,**r) for p,r in zip(ALL,rows)])
        a=groups['all']
        print(name,*[round(a[k],5) for k in ['pixels','strongCells','isolatedChangesPerPair','meanLargestCluster','extraIsolatedColors','modeEdgeF1']],flush=True)
    publish('sensitivity.json',dict(results=out,tableHashes={name:sha(d.tobytes()) for name,d in stock.items()},stockMismatches=0))
def native():
    path=OUT/'varpantry';m=Sampler(path,path,trace=False)
    results=[]
    for k in [0,1,2,5]:
        q=raw_cache(k);case=packed(CACHE/f'variants-{k}.npz')
        for name in ['cluster2','cluster4','cluster8','order4','mixed4']:
            t,u=schedule(q,name)
            for j in [0,15]:
                raw=m.text(ALL[k],j)
                s=altered(raw,t[j],u[j],m.alphabet)
                assert len(s)==len(raw) and s[len(ALL[k])+1]=='A'
                rec,_,_=native_record(m,s,m.steps,case[name][j])
                results.append(dict(prompt=ALL[k],tape=j,variant=name,**rec))
    publish('native-tapes.json',dict(frames=len(results),cases=results,binary=digest(path/'Latent.ttf')))
    print('Checked',len(results),'structured tapes in unchanged native binary.')
if __name__=='__main__':experiment();native()
