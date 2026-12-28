"""Offline head alternatives from the frozen landmark network, registered at the same neck."""
from core import np,ROOT,FIT,POSE,load_npz,Bank,rows_for_fit,check,sha,save
from collections import defaultdict
import torch, time, argparse
from joints import restore,plan
from project import assign
from factor import split
torch.set_num_threads(1)
torch.backends.cuda.matmul.allow_tf32=False
SIDE=24

def scheme(bank):
    obs=defaultdict(set)
    for r in rows_for_fit():
        obs[r["design"],r["action"]].add(r["eyeDelta"])
    assert {len(v) for v in obs.values()}=={9}
    delta=np.asarray([sorted(obs[r["design"],r["action"]]) for r in bank.actor],dtype="int16")
    joints=load_npz(FIT/"joints.npz")
    tags=bank.factors["characterTags"]
    base=plan(tags,bank.meta,joints["w"],joints["z"])
    assert np.all(base[:,0,:]==np.array([bank.meta["centers"][v["action"]] for v in bank.actor]))
    points=np.tile(base[:,None],(1,10,1,1))
    points[:,1:,1]=base[:,None,8]+delta
    assert np.array_equal(points[:,:,:1],np.broadcast_to(base[:,None,:1],points[:,:,:1].shape))
    assert np.array_equal(points[:,:,2:],np.broadcast_to(base[:,None,2:],points[:,:,2:].shape))
    eye=points[:,:,1].copy()
    eye[bank.right,:,0]=95-eye[bank.right,:,0]
    # The eye embedding is identically absent outside a square of radius 20.
    start=np.clip((eye.min(1)-20)//2,[0,0],[48-SIDE,32-SIDE]).astype("int16")
    assert np.all(np.minimum((eye.max(1)+20)//2,[47,31])<start+SIDE)
    return tags,points,delta,start

@torch.no_grad()
def run(device):
    if device=="cuda":
        torch.cuda.set_per_process_memory_fraction(.13)
    bank=Bank()
    for key in ("figure","joints"):
        check(FIT/(key+".npz"),bank.dict[key])
    check(POSE/"project.npz",bank.dict["project"])
    tags,points,delta,start=scheme(bank)
    net=restore(FIT,bank.meta,device)
    assert net.local[1].s==41
    data=torch.as_tensor(tags[:,net.cols],device=device,dtype=torch.long)
    centers=torch.as_tensor(load_npz(POSE/"project.npz")["centers"],device=device)
    detail=torch.as_tensor(bank.factors["mixedCenters"],device=device)
    # Reuse the original forecaster, VQ membership rule and per-cell mixture dictionaries.
    P=2*SIDE
    ids=np.flatnonzero([v["color"] is not None for v in bank.subjects])
    active=(16*ids[:,None]+np.arange(16)).ravel()
    n=len(centers)
    book=np.full((len(tags),9,SIDE,SIDE),n,dtype="<u2")
    yc,xc=np.indices((P,P))
    t0=time.perf_counter()
    checks=missed=0
    variation=[]
    for pos in range(0,len(active),8):
        take=active[pos:pos+8]
        count=len(take)
        x=xc[None]+2*start[take,0,None,None]
        y=yc[None]+2*start[take,1,None,None]
        x=np.where(bank.right[take,None,None],95-x,x)
        xy=torch.as_tensor(np.stack([x,y],-1).reshape(count,-1,2),device=device,dtype=torch.long)
        pts=torch.as_tensor(points[take],device=device,dtype=torch.long)
        outputs=[]
        idx=torch.as_tensor(take,device=device)
        for s in torch.arange(count*10*P*P,device=device).split(32768):
            actor=s//(10*P*P)
            alt=(s//(P*P))%10
            outputs.append(net(xy[actor,s%(P*P)],pts[actor,alt],data[idx[actor]]))
        logits=torch.cat(outputs).view(count*10,P,P,19)
        ink=logits[:,:,:,:16].softmax(-1)
        fg=1-logits[:,:,:,16:].softmax(-1)[:,:,:,:1]
        prob=torch.cat([ink*fg,1-fg],-1)
        v=prob.reshape(-1,SIDE,2,SIDE,2,17).transpose(2,3).reshape(-1,4,17)
        empty=v[:,:,16].amin(1)>.94
        full=v[:,:,16].amax(1)<.06
        mixed=~(empty|full)
        result=torch.full((len(v),),n,dtype=torch.long,device=device)
        h=v[full,:,:16]
        result[full]=assign((h/h.sum(-1,keepdims=True).clamp_min(.00001)).sqrt().reshape(-1,64),centers)[0]
        result[mixed]=n+1+assign(v[mixed].sqrt().reshape(-1,68),detail)[0]
        got=result.cpu().numpy().reshape(count,10,SIDE,SIDE)
        original=np.stack([bank.actors[i,b:b+SIDE,a:a+SIDE] for i,(a,b) in zip(take,start[take])])
        bad=got[:,0]!=original
        checks+=original.size
        missed+=int(bad.sum())
        # Numerical near-ties in the baseline are never promoted into a head change.
        book[take]=np.where(bad[:,None],original[:,None],got[:,1:])
        variation.extend((book[take]!=original[:,None]).sum((2,3)).ravel().tolist())
        if not pos%256:
            print(pos,"baseline",missed,checks,"seconds",round(time.perf_counter()-t0,1),flush=True)
    assert missed/checks<.0001
    positions,index=np.unique(start,axis=0,return_inverse=True)
    out=ROOT/"heads.npz"
    np.savez_compressed(out,head=book,origin=start,delta=delta,old=points[:,0,1]-points[:,0,8])
    summary=dict(weights=bank.dict["figure"],joints=bank.dict["joints"],project=bank.dict["project"],
         sha256=sha(out),training=bank.meta["selection"],torch=str(torch.__version__),side=SIDE,
         active=len(active),alternatives=len(variation),originalChecks=checks,originalDifferences=missed,
         averageChanged=float(np.mean(variation)),nonidentical=int(np.count_nonzero(variation)),
         positions=len(positions),maxReserved=int(torch.cuda.max_memory_reserved()) if device=="cuda" else 0)
    save(ROOT/"heads.json",summary)
    print(summary,flush=True)
if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--device",default="cuda" if torch.cuda.is_available() else "cpu")
    run(parser.parse_args().device)
