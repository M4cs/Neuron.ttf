"""Teacher-forced 1-step scoring. Held-out codes affect measurements here and nothing else."""
from common import np, HERE, CACHE, save
from study import Captions, bootstrap
from records import truth_codes
from control import controls, METHODS
import argparse
EPS=.01

def observed(z,classes,reveal,steps):
    # Neighbors with strictly earlier bins. Same-bin targets are never visible.
    b=np.pad(classes[z],[(0,0),(1,1),(1,1)])
    t=np.pad(reveal*steps//32,[(0,0),(1,1),(1,1)],constant_values=steps)
    q=t[:,1:-1,1:-1]
    b0=(slice(None),slice(1,-1),slice(None,-2))
    b1=(slice(None),slice(1,-1),slice(2,None))
    b2=(slice(None),slice(None,-2),slice(1,-1))
    b3=(slice(None),slice(2,None),slice(1,-1))
    return sum(3**i*b[u]*(t[u]<q) for i,u in enumerate([b0,b1,b2,b3]))
def per_row(x):
    return x.reshape(len(x),-1).mean(1)
def evaluate(c,data,targets):
    chunks=[]
    for start in range(0,len(targets),64):
        sl=slice(start,start+64)
        j=data.index[sl]
        r=c.fit.remap[data.field[j]]
        z=targets[sl]
        k=c.fit.rank[r,z]
        use=k>=0
        ctx=0 if c.independent else observed(z,c.classes,data.reveal[j],c.steps)
        p=c.p[r,ctx,k]*use
        q=(c.table[r,ctx]==z[...,None]).mean(-1)
        # Missing support is a hard zero in the font. Floors are diagnostic only.
        safe=-np.log(np.where(p>0,p,1))
        chunks.append(np.column_stack([per_row(arr) for arr in (
            use,p>0,-np.log((1-EPS)*p+EPS/2048),safe,q>0,-np.log((1-EPS)*q+EPS/2048),
            c.table[r,ctx,15]==z)]))
    raw=np.concatenate(chunks)
    results={}
    for key,ix in data.subsets():
        supported,floats,loss,safe,draws,quantized,mid=raw[ix].mean(0)
        row=results[key]=dict(n=int(ix.sum()),cells=int(ix.sum())*1536,retained=float(supported),
            floatCoverage=float(floats),floatNllWithFloor=float(loss),
            drawCoverage=float(draws),drawNllWithFloor=float(quantized),medianDrawHit=float(mid))
        if c.name not in ("mode","weakMode"):
            assert abs(floats-supported)<1e-10
            row["floatNllRetained"]=float(safe/supported)
    return results,raw
def run(names):
    data=Captions()
    targets=truth_codes(data.original,data.images,data.test)
    out=dict(inputs=data.manifest,methods={},paired={},floor=EPS)
    byrow={}
    for c in controls(names):
        row,byrow[c.name]=evaluate(c,data,targets)
        out["methods"][c.name]=row
        a=row["all"]
        print(c.name, "retained NLL, float + floor, quantized + floor, coverage",
              [round(a.get(k,-1),5) for k in ("floatNllRetained","floatNllWithFloor","drawNllWithFloor","drawCoverage")],flush=True)
    for current,baseline in [("full","independent"),("full","masked"),("masked","independent"),
        ("weakFull","weakIndependent"),("weakFull","weakMasked"),("weakFull","full"),
        ("cpu8","full"),("cpu32","cpu8"),("cpu8at32","cpu8"),("cpu32","cpu32at8"),
        ("cpu32","cpu8at32")]:
        if current not in byrow or baseline not in byrow:
            continue
        d=byrow[current]-byrow[baseline]
        row=out["paired"][current+"-"+baseline]={}
        for label,col in [("floatNllWithFloor",2),("drawNllWithFloor",5)]:
            row[label]=bootstrap(d[:,col],data.cluster)
    CACHE.mkdir(exist_ok=True)
    np.savez_compressed(CACHE/"conditional-rows.npz",**byrow)
    save(HERE/"conditional.json" if len(names)==len(METHODS) else CACHE/"initial.json",out)
if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("names",nargs="*")
    a=parser.parse_args()
    run(a.names or list(METHODS))
