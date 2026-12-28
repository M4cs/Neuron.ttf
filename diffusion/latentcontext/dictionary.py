"""Learn direction-specific neighbor summaries and pair partitions on training records only."""
from base import (np,ROOT,POSE,BANK,inputs,around,training_labels,sha,save,check)

def kmeans(x,w,n=24):
    rng=np.random.default_rng(117421)
    distance=np.ones(len(x))
    ix=[]
    for _ in range(n):
        mass=w*distance
        k=rng.choice(len(x),p=mass/mass.sum())
        ix.append(k)
        sq=((x-x[k])**2).sum(-1)
        distance=sq if len(ix)==1 else np.minimum(distance,sq)
    c=x[ix].copy()
    previous=None
    for _ in range(50):
        code=(np.sum(c*c,axis=1)-2*x@c.T).argmin(1)
        if np.array_equal(code,previous):
            break
        mass=np.bincount(code,weights=w,minlength=n)
        assert mass.min()>0
        c.fill(0)
        np.add.at(c,code,x*w[:,None])
        c/=mass[:,None]
        previous=code
    return code
def objective(counts):
    # Sum P(y,r,b) log P(y|r,b), with scale equal to the number of training sites.
    n=counts.sum(-1)
    return float((counts*np.log(counts.clip(min=1e-20))).sum()-(n*np.log(n.clip(min=1e-20))).sum())
def tree(hist,levels,keep_zero=False):
    # Agglomerative merge with least loss of fitted conditional information.
    counts={i:v for i,v in enumerate(hist)}
    members={i:[i] for i in counts}
    value={i:objective(v) for i,v in counts.items()}
    costs={}
    out,diagnostics={},{}
    total=hist.sum()
    baseline=objective(hist.sum(0))/total
    for size in range(len(hist),min(levels)-1,-1):
        if size in levels:
            code=np.zeros(len(hist),np.uint8)
            for c,i in enumerate(sorted(members)):
                code[members[i]]=c
            out[size]=code
            diagnostics[str(size)]=sum(value.values())/total-baseline
        if size==min(levels):
            break
        for a in counts:
            if a==0 and keep_zero:
                continue
            for b in counts:
                if a<b and (a,b) not in costs:
                    costs[a,b]=value[a]+value[b]-objective(counts[a]+counts[b])
        a,b=min(costs,key=lambda pair:(costs[pair],pair))
        counts[a]=counts[a]+counts.pop(b)
        del value[b]
        value[a]=objective(counts[a])
        members[a]+=members.pop(b)
        costs={k:v for k,v in costs.items() if a not in k and b not in k}
    return out,diagnostics
def stats(labels,key,k,n):
    idx=labels.astype("int32")*n*32+key
    return np.bincount(idx,minlength=k*n*32).reshape(k,n,32).astype("float64")

def run():
    d=inputs(False)
    r,y=training_labels(d)
    valid=y>=0
    key=r[valid].astype("int32")*32+y[valid]
    num=len(d["counts"])
    check(BANK/"encoder.npz","e9b5f4f16f620a7dcbf173f5b1eca48bf536d1413748bac18f7afa95f503367c")
    source=np.load(BANK/"encoder.npz")["centroids"].astype("float64").reshape(2048,4,4)
    use=np.bincount(d["z"].ravel(),minlength=2048).astype("float64")
    nearest=[(1,3),(0,2),(2,3),(0,1)]
    classes=np.zeros((4,2049),"uint8")
    details=[]
    side=[]
    for j,(neighbor,edge) in enumerate(zip(around(d["z"]),nearest)):
        n=neighbor[valid]
        seen=n<2048
        code=kmeans(source[:,edge,:].reshape(2048,-1),use)
        raw=stats(code[n[seen]],key[seen],24,num)
        indices,info=tree(raw,[4])
        classes[j,:2048]=1+indices[4][code]
        side.append(classes[j,n])
        info["counts"]=np.bincount(side[-1],minlength=5).tolist()
        details.append(info)
        print("Direction",j,info,flush=True)
    levels=[9,16]
    grouped={v:[] for v in levels}
    result=[]
    for axis in [0,1]:
        a,b=side[2*axis:2*axis+2]
        counts=stats(a+5*b,key,25,num)
        # Integrate the exact missing-neighbor law for the 8-bin schedule.
        t=np.arange(8,dtype="float64")/8
        raw=np.zeros_like(counts)
        for entry,values in enumerate(counts):
            raw[0]+=np.mean((1-t)**2)*values
            raw[entry%5]+=np.mean(t*(1-t))*values
            raw[5*(entry//5)]+=np.mean(t*(1-t))*values
            raw[entry]+=np.mean(t*t)*values
        assert abs(raw.sum()-counts.sum())<1e-6
        buckets,info=tree(raw,levels,keep_zero=True)
        for level in levels:
            grouped[level].append(buckets[level])
        result.append(info)
        print("Pair",axis,info,flush=True)
    # Perfectly preserve the original brightness bit for a capacity-matched baseline.
    binary=np.broadcast_to(np.r_[d["classes"],np.uint8(0)],(4,2049)).copy()
    tables={"binary":binary,"edge":classes}
    tables.update({"group"+str(k):np.stack(v) for k,v in grouped.items()})
    np.savez_compressed(ROOT/"codes.npz",**tables)
    save(ROOT/"codes.json",dict(training=sha(POSE/"training.npz"),encoder=sha(BANK/"encoder.npz"),
         dictionary=sha(ROOT/"codes.npz"),trainingGain=details,pairTrainingGain=result,
         groups={k:v.tolist() for k,v in tables.items() if k.startswith("group")}))
if __name__=="__main__":
    run()
