"""Prompt-only generation scored against all matching held-out references. No target selection."""
from common import np, HERE, CACHE, BANK, load, save, check, sha
from study import Captions, bootstrap
from control import METHODS
from codec import rebuild
from probe import reload, labels, LABELS, human_mask

def edge_f1(x,y):
    tp,total=np.zeros((2,len(x)),dtype=np.float64)
    for axis in [1,2]:
        a=np.diff(x,axis=axis)!=0
        b=np.diff(y,axis=axis)!=0
        tp+=(a&b).sum((1,2))
        total+=a.sum((1,2))+b.sum((1,2))
    return 2*tp/total.clip(min=1)
def iou(x,y):
    return (x&y).sum((1,2))/(x|y).sum((1,2)).clip(min=1)
def texture(x):
    north=x[:,:-2,1:-1]
    strict=(x[:,1:-1,1:-1]!=north)&(x[:,2:,1:-1]==north)&(x[:,1:-1,:-2]==north)&(x[:,1:-1,2:]==north)
    grid,inside=np.zeros((2,len(x)),dtype="float64")
    for axis in [1,2]:
        edges=np.moveaxis(np.diff(x,axis=axis)!=0,axis,-1)
        inside+=edges[:,:,::2].mean((1,2))*.5
        grid+=edges[:,:,1::2].mean((1,2))*.5
    return dict(isolated=strict.sum((1,2)),gridEdges=grid,insideEdges=inside,gridExcess=grid-inside)
def ssim8(a,b,palette):
    luma=palette.astype("float64")@[.299,.587,.114]
    def group(x):
        return luma[x].reshape(len(x),8,8,12,8).transpose(0,1,3,2,4).reshape(len(x),96,64)
    def blocks(x,y):
        u,v=x.mean(2),y.mean(2)
        vx,vy=(x*x).mean(2)-u*u,(y*y).mean(2)-v*v
        cov=(x*y).mean(2)-u*v
        c1,c2=(.01*255)**2,(.03*255)**2
        return (((2*u*v+c1)*(2*cov+c2))/((u*u+v*v+c1)*(vx+vy+c2))).mean(1)
    return np.concatenate([blocks(group(a[i:i+128]),group(b[i:i+128])) for i in range(0,len(a),128)])
def measurements(x,y,cls,mask,truth,parts,palette):
    scores={**texture(x),**{k+"Top1":(cls[:,i]==truth[:,i]) for i,k in enumerate(LABELS)}}
    scores.update(allTop1=(cls==truth).all(1),probePersonIoU=iou(mask>0,parts>0),
        probeGearIoU=iou(mask==2,parts==2),probeContourF1=edge_f1(mask>0,parts>0),
        agreement=(x==y).mean((1,2)),edgeF1=edge_f1(x,y),ssim8=ssim8(x,y,palette))
    delta=palette[:,None,:].astype("float64")-palette[None,:,:]
    scores["mae"]=np.abs(delta).mean(2)[x,y].mean((1,2))
    return scores

def run():
    data=Captions()
    spec=load(HERE/"native.json")
    assert spec["inputs"]==data.manifest
    net=reload()
    palette=np.array(load(BANK/"codec.json")["palette"],dtype="uint8")
    decoder=np.fromfile(BANK/"decoder.u8","uint8").reshape(2048,4)
    y=data.images[data.test]
    parts=human_mask(data.masks[data.test])
    truth=labels(data.rows)
    out=dict(inputs=data.manifest,methods={},paired={},probe=sha(HERE/"probe.npz"))
    byrow={}
    for name in ["original",*METHODS]:
        if name=="original":
            x=y
            cls,mask=net.predict(x)
        else:
            dest=CACHE/(name+".u16")
            check(dest,spec["models"][name]["outputs"])
            codes=np.fromfile(dest,"<u2").reshape(-1,32,48)
            candidate=rebuild(codes,decoder)
            detected,segments=net.predict(candidate)
            x,cls,mask=[v[data.index] for v in (candidate,detected,segments)]
        byrow[name]=scores=measurements(x,y,cls,mask,truth,parts,palette)
        rows=out["methods"][name]={}
        for key,ix in data.subsets():
            rows[key]={k:float(v[ix].mean()) for k,v in scores.items()}
        print(name,"noun,verb,tint,place,light,all / personIoU,edge,isolated,mae,ssim8",
              [round(rows["all"][k],4) for k in [*(v+"Top1" for v in LABELS),"allTop1","probePersonIoU","edgeF1","isolated","mae","ssim8"]],flush=True)
    for a,b in [
          ("full","independent"),("full","mode"),("full","masked"),
          ("weakFull","weakIndependent"),("weakFull","weakMode"),("weakFull","full"),
          ("cpu8","full"),("cpu32","cpu8"),("cpu8at32","cpu8"),("cpu32","cpu32at8"),
          ("cpu32","cpu8at32")]:
        row=out["paired"][a+"-"+b]={}
        for k in ("mae","ssim8","edgeF1","gridExcess","isolated","probePersonIoU","allTop1"):
            delta=byrow[a][k].astype("float64")-byrow[b][k]
            em=bootstrap(delta,data.cluster)
            if k in ("ssim8","edgeF1","probePersonIoU","allTop1"):
                em["groupsBetter"],em["groupsWorse"]=em["groupsWorse"],em["groupsBetter"]
            if k in ("gridExcess","isolated"):
                em["groupsLower"],em["groupsHigher"]=em.pop("groupsBetter"),em.pop("groupsWorse")
            row[k]=em
    np.savez_compressed(CACHE/"quality-rows.npz",**{name+"-"+k:arr for name,d in byrow.items() for k,arr in d.items()})
    save(HERE/"quality.json",out)
if __name__=="__main__":
    run()
