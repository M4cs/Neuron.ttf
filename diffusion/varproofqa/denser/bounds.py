"""Conservative support bounds over every final local tape for a fixed spatial field."""
from sensitivity import *
# The negative of a direction has the same range. Four suffice for the RGB L1 norm.
SIGNS=np.array([[1,1,1],[1,1,-1],[1,-1,1],[1,-1,-1]],dtype=np.int32)
LUMA=PAL[BOOK].astype(np.int32).sum(axis=1)@SIGNS.T
def lattice(table,combine):
    # For each neighbor state independently, allow {0}, {0,1}, {0,2} or {0,1,2}.
    a=table.reshape(2304,3,3,3,3)
    for i in range(1,5):
        h,b,d=np.moveaxis(a,i,0)
        a=np.stack([h,combine(h,b),combine(h,d),combine(combine(h,b),d)],axis=i)
    return a.reshape(2304,256)
def prepare(net,t):
    assert t.shape==(2304,81,32)
    assert np.array_equal(t,t[...,::4].repeat(4,axis=2))
    values=t[...,::4]
    # Bits 0..1 indicate possible visible neighbor classes, bit 2 a nonreference code,
    # bits 3..6 a changed output index in each position of the 2x2 tile.
    assert np.array_equal(np.unique(net.groups[:-1]),[1,2])
    ref=values[:,0,0,None,None]
    flags=np.left_shift(np.uint8(1),net.groups[values]-1)
    flags|=(values!=ref).astype('u1')<<2
    for i in range(4):flags|=(BOOK[values,i]!=BOOK[ref,i]).astype('u1')<<(i+3)
    possibilities=lattice(np.bitwise_or.reduce(flags,axis=2),np.bitwise_or)
    extents=[]
    for k in range(4):
        score=LUMA[:,k][values]
        lo=lattice(score.min(axis=-1),np.minimum)
        hi=lattice(score.max(axis=-1),np.maximum)
        extents.append(hi-lo)
    return possibilities,np.stack(extents,-1)
def envelope(cond,tables):
    flags,extents=tables
    # messages[d] describes what this site could show to a later neighbor in direction d.
    # That recipient must have been hidden when the earlier site drew its own value.
    messages=np.zeros((4,*cond.shape),dtype='u1')
    for step in range(8):
        v=np.pad(messages,((0,0),(0,0),(1,1),(1,1)))
        j=v[1,:,1:-1,:-2]+4*v[0,:,1:-1,2:]+16*v[3,:,:-2,1:-1]+64*v[2,:,2:,1:-1]
        f=flags[cond,j]
        if step==7:break
        new=np.stack([flags[cond,j&(255^(3<<shift))]&3 for shift in [0,2,4,6]])
        assert np.array_equal(messages|new,new)
        if np.array_equal(messages,new):break
        messages=new
    colors=np.stack([((f>>(3+i))&1).astype(bool) for i in range(4)],axis=-1)
    may=colors.reshape(len(cond),64,96,2,2).transpose(0,1,3,2,4).reshape(-1,128,192)
    # Use one common signed projection per block. Extrema are independent over sites.
    upper=extents[cond,j].reshape(len(cond),16,4,24,4,4).sum((2,4)).max(-1)
    return (f&4)!=0,may,upper,step+1
def witness(z,bound):
    sites,pixels,coarseBound,_=bound
    p=decode(z,BOOK)
    mixed=(p!=p[:1]).any(axis=0)
    assert not (mixed&~pixels).any()
    assert not (((z!=z[:1]).any(axis=0))&~sites).any()
    colors=PAL[p].reshape(len(p),16,8,24,8,3).sum((2,4),dtype='i4')
    scores=colors@SIGNS.T
    witnessed=(scores.max(0)-scores.min(0)).max(-1)
    assert (witnessed<=coarseBound).all()
    return mixed,witnessed
def run():
    n=model()
    variants=tables()
    output={}
    for name in ['base','guided','T100']:
        t=variants[name];start=time.perf_counter();maps=prepare(n,t)
        data=[]
        for k,prompt in enumerate(ALL):
            q=raw_cache(k);slots=N if name=='base' else 1
            sites,pixels,ceiling,rounds=envelope(q['r'][:slots],maps)
            frames=q['full'] if name=='base' else packed(CACHE/f'variants-{k}.npz')[name][None]
            evidence=[]
            for j in range(slots):
                possible=pixels[j]
                hit,observed=witness(frames[j],(sites[j],possible,ceiling[j],rounds))
                threshold=CONFIG['strongBlock']['threshold']*64*3
                report=dict(guaranteedLockedColorsPct=100*float((~possible).mean()),
                    guaranteedLockedCodesPct=100*float((~sites[j]).mean()),
                    pairPixelDifferenceUpperPct=100*float(possible.mean()),witnessedVariablePct=100*float(hit.mean()),
                    strongBlockUpperPct=100*float((ceiling[j]>=threshold).mean()),
                    witnessedStrongBlockPct=100*float((observed>=threshold).mean()),
                    strongBlockUpperCount=int((ceiling[j]>=threshold).sum()),maxMeanRgbBound=float(ceiling[j].max()/192),
                    closureRounds=rounds)
                objectMask=q['objectMask'][j].repeat(2,0).repeat(2,1)
                if objectMask.any():report['guaranteedLockedObjectPct']=float((~possible[objectMask]).mean()*100)
                if name=='base' and j==0:
                    np.savez_compressed(CACHE/f'bounds-{k}.npz',variable=possible,witness=hit,ceiling=ceiling[j],observed=observed)
                evidence.append(report)
            data.append(dict(prompt=prompt,selectors=evidence))
        groups={}
        for tag,rs in [('all',data),('handling',data[:3]),('legacy',data[3:])]:
            groups[tag]={}
            for scope,v in [('zero',[r['selectors'][0] for r in rs]),('allSelectors',[e for r in rs for e in r['selectors']])]:
                groups[tag][scope]={**average(v),'minimumLockedPct':min(e['guaranteedLockedColorsPct'] for e in v)}
        output[name]=dict(cases=data,groups=groups,tableSHA=sha(t.tobytes()),headers=slots)
        print(name,round(time.perf_counter()-start,3),groups['all']['zero'],flush=True)
    publish('bounds.json',output)
if __name__=='__main__': run()
