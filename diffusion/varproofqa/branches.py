"""Measure branching of the actual quantized reverse distribution at every visited site."""
from native import *
def entropy(draw):
    # Count repeated outputs in each visited discrete inverse CDF, including any ties.
    assert draw.shape[-1]==8
    multiplicity=(draw[...,None,:]==draw[...,:,None]).sum(-1)
    return dict(deterministic=(multiplicity[:,0]==8),branches=(1./multiplicity).sum(-1),
                modeProbability=multiplicity.max(-1)/8.,bits=3.-np.log2(multiplicity).mean(-1))
def profile(m,nam,j):
    p=PROMPTS[j]
    q=np.load(ROOT/(nam+str(j)+'.npz'))
    lines=[m.text(p,i).split('|')[1][1:-1] for i in range(N)]
    v=np.array([[m.alphabet.index(c) for c in s] for s in lines]).reshape(N,m.h,m.w,2)
    t=v[...,0]*m.steps//32
    roll=v[...,1]
    y={}
    for label0 in ['fixed','natural']:
        h=np.zeros(N,'i4') if label0=='fixed' else np.arange(N)
        z=q['full'][h,np.arange(N)]
        fields=q['r'][h]
        classes=m.groups[z]
        # The neighbor contributes iff it was revealed strictly before the current cell.
        ctx=np.zeros_like(t)
        for factor,(dy,dx) in zip([1,3,9,27],[(0,-1),(0,1),(-1,0),(1,0)]):
            ty=slice(1+dy,1+dy+m.h);tx=slice(1+dx,1+dx+m.w)
            prev=np.pad(t,((0,0),(1,1),(1,1)),constant_values=99)[:,ty,tx]<t
            ctx+=factor*np.where(prev,np.pad(classes,((0,0),(1,1),(1,1)))[:,ty,tx],0)
        assert np.array_equal(m.draw[fields,ctx,roll],z)
        probs=m.draw[fields.ravel(),ctx.ravel(),::4]
        empty=m.draw[fields.ravel(),0,::4]
        assert np.array_equal(m.draw[fields,0,roll],q['masked'][h,np.arange(N)])
        info=entropy(probs)
        info['differentFromMasked']=(probs!=empty).any(-1)
        info['sameRollChanged']=(q['masked'][h,np.arange(N)]!=z).ravel()
        by_name={k:float(v.mean()) for k,v in info.items()}
        by_name['bitsPerFrame']=by_name['bits']*m.n
        y[label0]=by_name
    return y
def run_all():
    results={}
    for name in FONTS:
        path=OUT/name
        m=Sampler(path,path,trace=False)
        rows=[profile(m,name,j) for j in range(len(PROMPTS))]
        avg={k:{a:float(np.mean([v[k][a] for v in rows])) for a in rows[0][k]} for k in rows[0]}
        print(name,avg,flush=True)
        results[name]=dict(average=avg,perPrompt=[dict(prompt=p,**v) for p,v in zip(PROMPTS,rows)])
        del m;gc.collect()
    save('branching.json',results)
if __name__=='__main__':run_all()

