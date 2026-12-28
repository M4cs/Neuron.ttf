"""Tighten the nearest RGB matches using blockwise lower bounds, without a full-frame sweep."""
from retrieval import *
def tighten(args):
    begin=time.monotonic()
    catalog,images=sources(args)
    n=len(catalog)
    frames=np.load(args.out/'frames.npy',mmap_mode='r')
    features_rows=records(args.out/'neighbors.jsonl')[:len(frames)]
    assert all(r['slot']==j and r['kind']in ('grid','natural')for j,r in enumerate(features_rows))
    # One low-resolution descriptor per TRAIN image and its mirror, no held photographs.
    bank=[]
    for j in range(0,n,64):
        sub=np.stack([source(r,images)for r in catalog[j:j+64]])
        bank.append(moments(sub,16))
    a=np.concatenate(bank)
    fv=np.concatenate([a,a[:,:,::-1]],axis=0).reshape(n*2,-1)
    norms=np.einsum('ij,ij->i',fv,fv)
    # Refine the most relevant cases first, ordered by the possible distance to a source.
    unique={item['hash']:item for item in features_rows}
    lookup=sorted([k for k,m in unique.items()if not m['certified']],key=lambda k:unique[k]['lower'])
    @functools.lru_cache(maxsize=4096)
    def finer(i):
        return moments(sourceframe(catalog[i],images,False),4)
    def finerView(i):
        w=finer(int(i%n))
        return w[:,::-1]if i>=n else w
    guard=.25
    remaining=18000
    capped=0;calls=0
    for j in range(0,len(lookup),48):
        if remaining<=0:break
        part=lookup[j:j+48]
        f=frames[[unique[k]['slot']for k in part]]
        z=moments(f,16).reshape(len(f),-1)
        d=(np.einsum('ij,ij->i',z,z)[:,None]+norms[None,:]-2*z@fv.T)/(12*8*3)
        for k,h in enumerate(part):
            if remaining<=0:break
            m=unique[h];x=f[k]
            best=m['color']['rmse']
            may=np.flatnonzero(d[k]<=(best+guard)**2)
            if len(may)>512:
                capped+=1
                continue
            assert len(may)
            m4=moments(x,4)
            small=np.stack([finerView(i)for i in may])
            dist=np.sqrt(np.square(small-m4).mean((1,2,3),dtype='f8')*2)
            candidate=may[dist<=best+guard]
            if len(candidate)>min(128,remaining):
                capped+=1
                continue
            assert len(candidate)
            errs=[]
            for start in range(0,len(candidate),8):
                pixels=np.stack([sourceframe(catalog[i%n],images,i>=n)for i in candidate[start:start+8]])
                errs.extend(np.sqrt(np.square(x.astype('i4')-pixels).mean((1,2,3),dtype='f8')).tolist())
            bestId=int(np.argmin(errs));i=int(candidate[bestId])
            exact=errs[bestId]
            assert exact<=best+1e-6
            m['color']=dict(slot=i%n,flip=i>=n,category=catalog[i%n]['category'],rmse=exact)
            m['certified']=True;m['lower']=exact
            m['extraChecks']=len(candidate)
            calls+=len(candidate);remaining-=len(candidate)
    after=[dict(unique[x['hash']],kind=x['kind'],slot=x['slot'],category=x['category'],classId=x['classId'])for x in features_rows]
    lines(args.out/'closest.jsonl',after)
    summary=dict(queries=len(after),unique=len(unique),certified=sum(x['certified']for x in after),
         bounds=stats([x['lower']for x in after]),distances=stats([x['color']['rmse']for x in after]),
         exact=sum(x['exact']for x in after),ncc=stats([x['layout']['ncc']for x in after]),
         differentWinners=len(set(x['color']['slot']for x in after)),matchingCategory=sum(x['category']==x['color']['category']for x in after),
         fullChecks=calls,overBudget=capped,activeFeatures=finer.cache_info().misses,elapsed=time.monotonic()-begin,
         records=digest(args.out/'closest.jsonl'),
         method='At most 512 coarse and 128 fine candidates per unresolved image, 18000 full-size comparisons total. Distances on uncaptured queries are best candidates with explicit lower bounds.')
    print('Refined',summary,flush=True)
    put(args.out/'closest.json',summary)
if __name__=='__main__':tighten(cli())
