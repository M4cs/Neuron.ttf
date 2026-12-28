"""Frozen 96 x 64 split. Only training distributions are read when fitting controls."""
from pathlib import Path
import sys, os, json, hashlib
for lib in ("OPENBLAS", "MKL", "OMP"):
    os.environ[lib+"_NUM_THREADS"] = "1"
import numpy as np
HERE = Path(__file__).resolve().parent
LATENT = HERE.parent / "latent"
FIT = LATENT / "design/fit"
POSE, BANK, SPLIT = FIT/"pose", FIT/"b2k2048", FIT/"split"
SOURCE = HERE.parent / "designstudy/out"
CACHE = HERE/"out"
sys.path.insert(0, str(LATENT))
def load(f):
    return json.loads(f.read_bytes())
def save(f, obj):
    f.write_bytes((json.dumps(obj, indent=2, sort_keys=True, allow_nan=False)+"\n").encode())
def sha(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()
def check(f, expected):
    assert sha(f)==expected, "Changed frozen input "+str(f)
def load_npz(f):
    with np.load(f, allow_pickle=False) as d:
        return dict(d)
def training():
    meta=load(POSE/"prior.json")
    for key,name in [("training","training.npz"),("project","project.npz")]:
        check(POSE/name,meta[key])
    check(BANK/"decoder.u8",meta["decoder"])
    check(POSE/"weights.npz",load(SPLIT/"sampler.json")["weights"])
    data=load_npz(POSE/"training.npz")
    assert data["z"].shape==(8201,32,48)
    assert np.array_equal(data["groups"],np.arange(len(data["z"])))
    return data
def rankmap(support, counts, k=2048):
    lookup=np.full((len(support),k),-1,"int16")
    row,rank=np.nonzero(counts)
    lookup[row,support[row,rank]]=rank
    return lookup
def fit_ranks(r,z,n,k=2048):
    counts=np.bincount(r.astype("int32").ravel()*k+z.ravel(),minlength=n*k).reshape(n,k)
    top=np.argsort(-counts,kind="stable")[:,:32]
    return top.astype("uint16"), np.take_along_axis(counts,top,axis=1)
