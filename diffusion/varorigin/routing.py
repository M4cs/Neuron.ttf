"""Exact counts for reachable control states under uniform prefix characters."""
from origin import *
from itertools import product

def frequency(c):
    return {x:n/len(c)for x,n in collections.Counter(c).items()}
def stats(values):
    u=np.asarray(list(values),dtype='f8')
    assert abs(u.sum()-1)<1e-7 and min(u)>0
    return dict(count=len(u),effective=float(1/(u@u)),entropyBits=float(-np.sum(u*np.log2(u))),peak=float(u.max()))
def one(m,b,style):
    # Three even states are independent. An odd state's CDF depends on its two neighbors.
    k=b['V'];s=b['S']
    if s%2 or k**(s//2)>1024:return
    even=[frequency(c)for c in b['even'][style]]
    labels=sorted(set(m.directions.ravel()))
    codes={}
    for i in range(style*k,(style+1)*k):
        for j in range(k):
            q=m.r[i*k+j]
            for pos in labels:
                codes[(int(pos),i,j)]=sha(q[m.directions==pos])
    count=0;entropy=0.;squared=0.;maximum=0.
    exact=k**s<=32768
    addresses=collections.defaultdict(float)
    for e in product(*(x.items()for x in even)):
        ns=[v for v,t in e]
        prob=float(np.prod([t for v,t in e]))
        odds=[frequency(b['bridge'][left][right%k]) for left,right in zip(ns,ns[1:]+ns[:1])]
        assert all(all(t//k==style for t in odd)for odd in odds)
        weight=[np.array(list(o.values()))for o in odds]
        count+=int(np.prod([len(o)for o in odds]))
        squared+=prob**2*np.prod([p@p for p in weight])
        entropy-=prob*(np.log2(prob)+sum(np.sum(p*np.log2(p))for p in weight))
        maximum=max(maximum,prob*np.prod([max(p)for p in weight]))
        if exact:
            for l in product(*(o.items()for o in odds)):
                p=prob
                states=[]
                for v,(w,u) in zip(ns,l):
                    states.extend([v,w]);p*=u
                sig=tuple(codes[(int(z),states[int(z)],states[(int(z)+1)%s]%k)]for z in labels)
                addresses[sig]+=p
    return dict(style=style,regional=dict(count=count,effective=float(1/squared),entropyBits=float(entropy),peak=float(maximum)),addresses=stats(addresses.values())if exact else None)
def main(opts):
    p=Probe(opts);m=p.model
    controls=[]
    for j,by in enumerate(m.b['byScene']):
        for i,dist in enumerate(by):
            controls.append(dict(category=p.classes[j],modifier='bare' if i==0 else m.b['atmospheres'][i-1],**stats(frequency(dist).values())))
    allm=[one(m,m.b,i)for i in range(len(m.b['even']))]
    report=dict(controls=controls,modes=allm,background=[stats(frequency(d).values()) for d in m.b['background']],k=m.b['V'],S=m.b['S'],
      note='Uniform independent prefix characters. Effective count is inverse collision probability. Addresses count pre-denoising fields, distinct finished compositions are not established by this statistic.')
    if all(allm):
        for side in ['regional','addresses']:
            if all(r[side] for r in allm):
                v=np.array([[r[side][z] for z in ['count','effective','entropyBits']]for r in allm])
                report[side+'Summary']=dict(min=v.min(0).tolist(),median=np.median(v,axis=0).tolist(),max=v.max(0).tolist())
    save(p.target/'routing.json',report)
    print(controls[:3],report.get('regionalSummary'),report.get('addressesSummary'))
if __name__=='__main__':main(options(__doc__).parse_args())
