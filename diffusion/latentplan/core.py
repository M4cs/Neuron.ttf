"""Frozen bank metadata and train-only plan targets."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
OUT=ROOT/"out"
sys.path.insert(0,str(ROOT.parent/"latentablations"))
from common import np,HERE,CACHE,FIT,BANK,POSE,SPLIT,load,save,check,sha,load_npz
from records import records
from grammar import Parse,ACTIONS
MODES={"A":(False,False),"F":(True,False),"H":(True,True),"M":(False,True)}
Q=32
class Bank:
    def __init__(self):
        for name,digest in load(SPLIT/"lock.json").items():
            check(SPLIT/name,digest)
        self.dict=cfg=load(SPLIT/"prior.json")
        self.parse=Parse(cfg["composition"])
        self.meta=m=load(FIT/"inputs.json")
        self.subjects=cfg["composition"]["subjects"]
        self.settings=cfg["composition"]["settings"]
        self.factors=load_npz(SPLIT/"factors.npz")
        def decode(t):
            return {key:m["vocab"][key][i] for key,i in zip(m["columns"],t)}
        self.actor=[decode(t) for t in self.factors["characterTags"]]
        self.world=[decode(t) for t in self.factors["worldTags"]]
        self.right=self.factors["characterRight"]
        self.flipped=self.factors["worldRight"]
        self.actors=np.fromfile(SPLIT/"actors.u16",dtype="<u2").reshape(-1,32,48)
        self.worlds=np.fromfile(SPLIT/"worlds.u16",dtype="<u2").reshape(-1,32,48)
        self.fusion=np.fromfile(SPLIT/"fusion.u16",dtype="<u2").reshape(cfg["R"],-1)
        assert np.array_equal(self.right,np.arange(len(self.actor))%16>=10)
        assert np.array_equal(self.flipped,np.arange(len(self.world))%2==1)
        assert all(m["centers"][r["action"]]==[r["hipX"],r["hipY"]] for r in self.actor)

def rows_for_fit():
    rows,train,_,_=records()
    used=[rows[i].copy() for i in np.flatnonzero(train)]
    meta=load(FIT/"inputs.json")
    for r in used:
        hx,hy=r["anchors"]["hip"]
        nx,ny=r["anchors"]["neck"]
        ex,ey=r["anchors"]["eye"]
        right=r["facing"]=="right"
        d=-1 if right else 1
        r["eyeDelta"]=(d*(ex-nx),ey-ny)
        delta=(95-hx if right else hx)-meta["centers"][r["action"]][0]
        r["shift"]=int(np.clip(d*np.rint(delta/2.),-3,3))+3
        r["right"]=right
        r["wings"]=r["props"][0] if r["action"]=="flying" else "none"
    assert len(used)==8201
    return used
