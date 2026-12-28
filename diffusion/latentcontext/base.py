"""Reuse the frozen, independently verified parent protocol."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
OUT=ROOT/"out"
sys.path.insert(0,str(ROOT.parent/"latentablations"))
from common import (np,HERE,POSE,SPLIT,BANK,CACHE,training,sha,check,load,save,load_npz,rankmap)
def inputs(weak):
    d=training()
    if weak:
        spec=load(HERE/"weak.json")
        check(HERE/"weak.npz",spec["checkpoint"])
        check(POSE/"training.npz",spec["training"])
        alt=load_npz(HERE/"weak.npz")
        for k in ("remap","support","counts"):
            d[k]=alt[k]
    else:
        d["remap"]=np.arange(len(d["counts"]),dtype="uint16")
    return d

def around(z):
    # The missing symbol for all four directions is the final decoder row.
    b=np.pad(z,[(0,0),(1,1),(1,1)],constant_values=2048)
    return b[:,1:-1,:-2],b[:,1:-1,2:],b[:,:-2,1:-1],b[:,2:,1:-1]

def training_labels(d):
    r=d["remap"][d["assignments"]]
    y=rankmap(d["support"],d["counts"])[r,d["z"]]
    return r,y
