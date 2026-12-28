"""Supervised grouping of touching edges on both native readouts, fitted to train rows only."""
from inputs import np,ROOT,HIGH,LOW,K,R,T,load,save,sha,frozen,neighbor_ids,training_labels,readout
from dictionary import kmeans,stats,tree

def make():
    d=frozen()
    r,y=training_labels(d)
    valid=y>=0
    keys=r[valid].astype("int32")*32+y[valid]
    palette=np.array(load(HIGH/"codec.json")["palette"],dtype="float64")/255.
    rgb=np.column_stack([palette,palette@[.24,.62,.14]])
    books=[rgb[readout(p)] for p in (LOW,HIGH)]
    weight=np.bincount(d["z"].ravel(),minlength=K).astype("float64")
    tags=np.zeros((4,K+1),"uint8")
    pair=[]
    info=[]
    for j,source in enumerate(neighbor_ids(d["z"])):
        sides=[]
        for book in books:
            edge=[book[:,:,-1],book[:,:,0],book[:,-1,:],book[:,0,:]][j]
            sides.append(edge.reshape(K,-1)/np.sqrt(book.shape[1]))
        groups=kmeans(np.column_stack(sides),weight,n=24)
        symbols=source[valid]
        seen=symbols<K
        hist=stats(groups[symbols[seen]],keys[seen],24,R)
        index,diag=tree(hist,[4])
        tags[j,:K]=1+index[4][groups]
        pair.append(tags[j,symbols])
        info.append(diag)
        print("direction",j,diag,flush=True)
    groups={9:[],16:[]}
    pairInfo=[]
    for axis in [0,1]:
        h=stats(pair[2*axis]+5*pair[2*axis+1],keys,25,R)
        t=np.arange(T,dtype="float64")/T
        raw=np.zeros_like(h)
        for j,arr in enumerate(h):
            raw[0]+=np.mean((1-t)**2)*arr
            raw[j%5]+=np.mean(t*(1-t))*arr
            raw[j//5*5]+=np.mean(t*(1-t))*arr
            raw[j]+=np.mean(t*t)*arr
        assert abs(raw.sum()-h.sum())<1e-4
        index,diag=tree(raw,[9,16],keep_zero=True)
        for n in groups:
            groups[n].append(index[n])
        pairInfo.append(diag)
        print("axis",axis,diag,flush=True)
    result=ROOT/"dictionary.npz"
    default=np.broadcast_to(np.r_[d["classes"],np.uint8(0)],(4,K+1)).copy()
    np.savez_compressed(result,classes=tags,binary=default,**{"groups"+str(k):np.stack(v) for k,v in groups.items()})
    save(ROOT/"dictionary.json",dict(training=sha(HIGH/"training.npz"),sha256=sha(result),
       low=sha(LOW/"decoder.u8"),high=sha(HIGH/"decoder.u8"),rows=len(r),
       retained=float(valid.mean()),edgeGain=info,axisGain=pairInfo))
if __name__=="__main__":
    make()
