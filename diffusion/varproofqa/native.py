"""Shape all native cases and save matched counterfactual codes in temporary files."""
from fixtures import *
from itertools import product
import uharfbuzz as hb
import gc
N=16
def mode(q):
    # First maximizer in the inverse CDF (stored support order). Equal repetitions.
    q=q[...,::4]
    high=np.zeros(q.shape[:-1],dtype=np.uint8)
    result=q[...,0].copy()
    for j in range(q.shape[-1]):
        t=q[...,j]
        n=np.count_nonzero(t[...,None]==q,axis=-1)
        result[n>high]=t[n>high];np.maximum(high,n,out=high,casting='unsafe')
    return result
def replay(m,r,timing,roll,override=None,keep_steps=False):
    """Pure NumPy transition loop. Does not call Sampler.sample or a shaper."""
    z=np.full(timing.shape,m.mask,dtype=np.uint16)
    r=np.broadcast_to(r,z.shape)
    yield z.copy() if keep_steps else None
    for tick in range(m.steps):
        pad=np.pad(m.groups[z].astype(np.uint8),[(0,0)]*(z.ndim-2)+[(1,1)]*2)
        c=pad[...,1:-1,:-2]+3*pad[...,1:-1,2:]+9*pad[...,:-2,1:-1]+27*pad[...,2:,1:-1]
        mask=timing==tick
        if override is None:
            z[mask]=m.draw[r[mask],c[mask],roll[mask]]
        else:
            z[mask]=override[r[mask],c[mask]]
        if keep_steps or tick+1==m.steps:yield z.copy()
def decode(z,book):
    return book[z].reshape(*z.shape[:-2],32,48,4,4).swapaxes(-3,-2).reshape(*z.shape[:-2],128,192)
def sample_pack(m,prior,prior_mode,learned_mode,p,plan):
    raw=[m.text(p,i) for i in range(N)]
    tape=[line[len(p)+1:-1] for line in raw]
    held=[p+'|'+m.alphabet[0]+q[1:]+'.' for q in tape]
    assert all(len(q)==2*m.n+1 and q[0]==m.alphabet[i] for i,q in enumerate(tape))
    arr=np.array([[m.alphabet.index(c) for c in q[1:]] for q in tape],dtype='u1')
    timing=(arr[:,0::2]*m.steps//32).reshape(-1,m.h,m.w)
    roll=arr[:,1::2].reshape(-1,m.h,m.w)
    r=np.stack([m.select(p,j) for j in range(N)])
    g=m.prior['composition']
    route=[select(g,*m.parse(p),j) for j in range(N)]
    a=np.stack([m.parse.flex.recolor(p,m.actors[i],i) for i,j in route])
    b=m.worlds[[j for i,j in route]]
    check=a.copy();ix=a>=m.prior['R']
    check[ix]=m.fusion[b[ix],a[ix]-m.prior['R']]
    assert np.array_equal(r,check)
    # Full factorial crossing. A row fixes the control header. A column fixes timing and rolls.
    broad=np.broadcast_to(timing,(N,*timing.shape))
    q=np.broadcast_to(roll,broad.shape)
    full=list(replay(m,r[:,None],broad,q))[-1]
    # No-neighbor uses the identical learned network with all four neighbors masked throughout.
    empty=m.draw[r[:,None],0,q]
    hist=prior[r[:,None],q]
    controls=dict(mode=prior_mode[r],maskedMode=learned_mode[r,0],masked=empty,hist=hist,
        timingOnly=list(replay(m,r[0],timing,np.broadcast_to(roll[:1],roll.shape)))[-1],
        rollOnly=list(replay(m,r[0],np.broadcast_to(timing[:1],timing.shape),roll))[-1],
        greedy=list(replay(m,r[0],timing,roll,override=learned_mode))[-1])
    trace=list(replay(m,r,np.array(timing),roll,keep_steps=True))
    second=list(replay(m,r[0],timing,roll,keep_steps=True))
    assert np.array_equal(trace[-1],full[np.arange(N),np.arange(N)])
    assert np.array_equal(second[-1],full[0])
    people=plan['people'];w=plan['worlds']
    names=[dict(actor=int(i),world=int(j),action=people[i]['action'],kind=people[i]['kind'],setting=w[j]['setting'],light=w[j].get('light')) for i,j in route]
    samples=[];endtimes=[]
    frames=0
    for label,lines,chain in [('natural',raw,trace),('fixed',held,second)]:
        for t,line in enumerate(lines):
            shaFrames=hashlib.sha256()
            for k,tokens in enumerate(chain):
                expected=decode(tokens[t],m.decoder)
                pixel=m.font.shape(line,k)
                assert np.array_equal(pixel,expected),(p,label,t,k)
                frames+=1;shaFrames.update(pixel.tobytes())
            samples.append(dict(tape=t,selector=t if label=='natural' else 0,input=sha(line.encode()),frames=shaFrames.hexdigest(),final=sha(pixel.tobytes())))
            endtimes.append(m.font.times[-1])
    return dict(controls=names,samples=samples,frames=frames),endtimes,dict(full=full,r=r,actors=a,worlds=b,**controls)
def run(name):
    path=OUT/name
    files=['Latent.ttf','Latent.json','actors.u16','worlds.u16','decoder.u8','transition.u16','independent.u16','prior.json','training.npz','route.u16','fusion.u16']
    checksums={f:digest(path/f) for f in files}
    assert checksums['Latent.ttf']==get(path/'freeze.json')['binary']
    m=Sampler(path,path,trace=False)
    assert m.n==1536 and m.steps==8 and m.mask==12288
    assert get(path/'sampler.json')['levels']==8 and np.all(m.draw==m.draw[:,:,::4].repeat(4,2))
    plan=get(OUT/(name+'-source/plan.json'))
    with np.load(path/'training.npz') as data:
        support=data['support'];counts=data['counts']
    assert counts.shape==support.shape
    prior_mode=support[np.arange(len(counts)),counts.argmax(1)].astype('<u2')
    prior=np.fromfile(path/'independent.u16','<u2').reshape(len(counts),-1)
    learned_mode=mode(m.draw)
    timing=[];evidence=[]
    for j,p in enumerate(PROMPTS):
        t=time.monotonic()
        item,times,pack=sample_pack(m,prior,prior_mode,learned_mode,p,plan)
        np.savez_compressed(ROOT/(name+str(j)+'.npz'),**pack)
        evidence.append(dict(prompt=p,**item));timing+=times
        print(name,p,item['frames'],'matched',round(time.monotonic()-t,1),'s',flush=True)
    extra=dict(files=checksums,plan=digest(OUT/(name+'-source/plan.json')),harfbuzz=hb.version_string(),fontBytes=(path/'Latent.ttf').stat().st_size,
               frames=sum(r['frames'] for r in evidence),finalMedianHBms=round(float(np.median(timing)),3),
               finalP95HBms=round(float(np.quantile(timing,.95)),3),mismatchedPixels=0)
    save(name+'.json',dict(evidence=evidence,**extra))
if __name__=='__main__':
    for name in FONTS:run(name);gc.collect()

