"""Compare paired controls, and distinguish teacher context from the model's own earlier draws."""
from base import np,ROOT,OUT,HERE,load,save,sha,check,load_npz
from model import Direction
from run import condition
from pairfit import NAMES
from records import truth_codes
from study import Captions,bootstrap
import argparse

def main(names):
    data=Captions()
    target=truth_codes(data.original,data.images,data.test)
    captions=np.unique(data.index,return_index=True)[1]
    out={"inputs":data.manifest,"models":{},"paired":{},"probe":sha(HERE/"probe.npz")}
    byrow={}
    for name in names:
        detail=load(ROOT/(name+"-metrics.json"))
        c=Direction(name)
        assert detail["inputs"]==data.manifest and c.measure==detail["checkpoint"]
        check(c.dir/"free.u16",detail["native"]["outputs"])
        free=np.fromfile(c.dir/"free.u16","<u2").reshape(-1,32,48)
        own,sampled=condition(c,data,target,free)
        scores=load_npz(c.dir/"rows.npz")
        teacher=scores.pop("conditional")
        independent=load(HERE/"conditional.json")["methods"]["weakIndependent" if c.weak else "independent"]["all"]
        assert np.array_equal(sampled[:,0],teacher[:,0])
        assert abs(sampled[:,0].mean()-independent["retained"])<1e-12
        row=out["models"][name]=dict(ownContext=own,teacher=detail["conditional"]["all"],
             independent=independent,free=detail["free"]["all"],captions=int(len(captions)),
             uniquePromptTop1=float(scores["allTop1"][captions].mean()),
             teacherToOwnLoss=float((sampled[:,5]-teacher[:,5]).mean()),
             ownVsIndependent=float(sampled[:,5].mean()-independent["drawNllWithFloor"]))
        scores.update(ownNll=sampled[:,5],teacherNll=teacher[:,5])
        byrow[name]=scores
        print(name,"teacher/self/independent",*[round(v,5) for v in (teacher[:,5].mean(),
            sampled[:,5].mean(),independent["drawNllWithFloor"])],"unique joint",round(row["uniquePromptTop1"],5),flush=True)
    for field in ("strong-","weak-"):
        for a,b in (("edge9","bit9"),("edge16","bit9"),("edge16","edge9")):
            left,right=field+a,field+b
            if left not in byrow or right not in byrow:
                continue
            row=out["paired"][left+"-minus-"+right]={}
            for key in ["teacherNll","ownNll","allTop1","ssim8","probePersonIoU","mae","isolated","edgeF1","gridExcess"]:
                delta=byrow[left][key].astype("float64")-byrow[right][key]
                q=bootstrap(delta,data.cluster)
                q["groupsLower"],q["groupsHigher"]=q.pop("groupsBetter"),q.pop("groupsWorse")
                row[key]=q
    save(ROOT/"report.json" if set(names)==set(NAMES) else OUT/"report.json",out)
if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("names",nargs="*")
    main(cli.parse_args().names or NAMES)
