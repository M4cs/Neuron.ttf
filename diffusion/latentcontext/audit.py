"""Independent NumPy enumeration of every exported roll, without PyTorch or JS."""
from base import np,ROOT,OUT,inputs,load,load_npz,save,check,sha
from audit_export import classify
import argparse

def verify(name):
    directory=OUT/name
    config=load(ROOT/(name+".json"))
    spec=load(directory/"pairs.json")
    check(ROOT/(name+".npz"),config["weights"])
    check(directory/"transition.u16",spec["transition"])
    d=inputs(config["field"]=="weak")
    params={k:v.astype("float64") for k,v in load_npz(ROOT/(name+".npz")).items()}
    counts=d["counts"].astype("float64")
    assert np.array_equal(d["remap"],spec["remap"])
    n=len(counts)
    k=spec["D"]
    pairs=np.array([(j%k,j//k) for j in range(k*k)])
    one=np.eye(k)[pairs].reshape(k*k,2*k)
    tables=np.memmap(directory/"transition.u16",dtype="<u2",mode="r",shape=(n,k*k,32))
    with np.errstate(divide="ignore"):
        logp=np.log(counts/counts.sum(1,keepdims=True))
    errors=0
    for i in range(0,n,32):
        ids=slice(i,i+32)
        embedding=np.repeat(params["r.weight"][ids,None,:],k*k,axis=1)
        x=np.concatenate((embedding,np.broadcast_to(one,(len(embedding),*one.shape))),axis=2)
        for j in (0,2,4):
            x=x@params[f"net.{j}.weight"].T+params[f"net.{j}.bias"]
            if j<4:
                x=x/(1+np.exp(-x))
        table=classify(logp[ids,None]+x,d["support"][ids,None],spec["temperature"])
        errors+=int(np.count_nonzero(table!=tables[ids]))
    assert errors==0,(name,errors)
    print(name,"exact",tables.size,flush=True)
    return dict(entries=tables.size,mismatches=errors,sha256=sha(directory/"transition.u16"))
if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("names",nargs="*")
    names=cli.parse_args().names
    allnames=[f+"-"+m for f in ("strong","weak") for m in ("bit9","edge9","edge16")]
    chosen=names or allnames
    results={name:verify(name) for name in chosen}
    save(ROOT/"audit.json" if set(chosen)==set(allnames) else OUT/"audit.json",results)
