"""Separate foreground control from backdrop control on a balanced 5 x 2 x 16 design."""
from attribution import *
from itertools import combinations
def decompose(x):
    # Axes are foreground slot, world slot and tape. Zero-mean subset effects are orthogonal.
    keys=('foreground','backdrop','tape')
    parts={a:0. for k in (1,2,3) for a in combinations(range(3),k)}
    z=(x==i for i in range(16)) if x.dtype=='u1' else [x.astype('f8')]
    for image in z:
        grand=image.mean((0,1,2),dtype='f8')
        sums={}
        for dims in parts:
            over=tuple(j for j in range(3) if j not in dims)
            if over:aggregate=np.square(image.mean(over,dtype='f8')-grand).mean()
            else:aggregate=(np.mean(image) if image.dtype=='bool' else np.mean(np.square(image)))-np.square(grand).mean()
            sums[dims]=float(aggregate-sum(value for lower,value in sums.items() if set(lower).issubset(dims)))
            parts[dims]+=sums[dims]
    total=sum(parts.values())
    values={'+'.join(keys[i] for i in axes):max(0,v*100/total) for axes,v in parts.items()}
    assert abs(sum(values.values())-100)<1e-5
    return values

def main():
    base=OUT/'varpantry';n=Sampler(base,base,trace=False)
    cases=[];proof=[]
    for k,prompt in enumerate(ALL):
        src=raw_cache(k)
        h=np.stack([np.arange(5),np.arange(10,15)],axis=1)
        assert np.array_equal(src['actor'][h[:,0]],src['actor'][h[:,1]])
        assert np.all(src['world'][h]==src['world'][h[:1]])
        pix=decode(src['full'][h],BOOK)
        for ix in [1,10]:
            A=n.text(prompt,0);B=mixed(A,ix,n.alphabet)
            assert sum(i!=j for i,j in zip(A,B))==1
            rec,_,_=native_record(n,B,n.steps,src['full'][ix,0])
            proof.append(dict(prompt=prompt,selector=ix,tape=0,**rec))
        a,b=np.triu_indices(5,1)
        c,d=PAIRS
        q=dict(palette=decompose(pix),coarse=decompose(coarse(pix,PAL)),
            changingActor=float((pix[a]!=pix[b]).mean()*100),
            changingBackdrop=float((pix[:,0]!=pix[:,1]).mean()*100),
            changingTape=float((pix[:,:,c]!=pix[:,:,d]).mean()*100),
            headerAB=float((pix[0,0,0]!=pix[1,0,0]).mean()*100),
            headerAF=float((pix[0,0,0]!=decode(src['full'][5,0],BOOK)).mean()*100),
            headerAK=float((pix[0,0,0]!=pix[0,1,0]).mean()*100))
        cases.append(q)
        print(k,'pose / world / tape coarse',*[round(q['coarse'][j],3) for j in ['foreground','backdrop','tape']],flush=True)
    groups={k:average(arr) for k,arr in [('all',cases),('handling',cases[:3]),('legacy',cases[3:])]}
    publish('layout.json',dict(groups=groups,cases=[dict(prompt=p,**v) for p,v in zip(ALL,cases)],native=proof))
    print(groups['handling'],flush=True)
if __name__=='__main__':main()
