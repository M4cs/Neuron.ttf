"""Locked final Cast field dictionaries, latent symbols, protocol, and dual readouts."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
OUT=ROOT/"out"
LAT=ROOT.parent/"latent"
HIGH=LAT/"detail/cast"
LOW=LAT/"detail/cast96"
EVAL=ROOT.parent/"casteval"
sys.path.insert(0,str(ROOT.parent/"latentcontext"))
from base import np,load,save,check,sha,load_npz
from common import rankmap
K,R,T=12288,3392,8
METHODS=("bit9","edge9","edge16")
PANEL_METHODS=('cast',*METHODS,'factor-bit9','posterior-bit9','factor-edge9','posterior-edge9',
               'review0-edge9','review25-edge9','review50-edge9','review75-edge9')
def frozen():
    for p,expected in [(HIGH,"94774d1ed2c2c6ebfe0dca32b5da0b1925c3cb7f77dd521b73dc9b5e1bf704f4"),
                       (LOW,"9468f6fab34a0f565b03228037772717ce0392d3472c0a3fe2227098f1d1d27a")]:
        for name,digest in load(p/"lock.json").items():
            check(p/name,digest)
        check(p/"Latent.ttf",expected)
        check(p/"decoder.u8",load(p/"prior.json")["decoder"])
    for name in ("actors.u16","worlds.u16","fusion.u16","transition.u16","weights.npz"):
        assert sha(HIGH/name)==sha(LOW/name)
    check(HIGH/"sampler.json","cbf249073ea6fcf78e6e57e4574491462a9b497c970a6c8bad7df2cb276b13f7")
    m=load(HIGH/"prior.json")
    assert (m["R"],m["K"],m["A"],m["W"])==(R,K,2880,384)
    check(HIGH/"training.npz",m["training"])
    d=load_npz(HIGH/"training.npz")
    assert d["z"].shape==(15840,32,48)
    assert np.array_equal(d["groups"],np.arange(len(d["z"])))
    assert np.array_equal(d["classes"],m["classes"])
    return d

def neighbor_ids(z):
    b=np.pad(z,[(0,0),(1,1),(1,1)],constant_values=K)
    return b[:,1:-1,:-2],b[:,1:-1,2:],b[:,:-2,1:-1],b[:,2:,1:-1]
def training_labels(d):
    r=d["assignments"]
    y=rankmap(d["support"],d["counts"],K)[r,d["z"]]
    return r,y
def readout(path):
    block=load(path/"codec.json")["block"]
    return np.fromfile(path/"decoder.u8","uint8").reshape(K,block,block)
def params(name):
    name=name.split('-')[-1]
    meta=load(ROOT/"dictionary.json")
    check(ROOT/"dictionary.npz",meta["sha256"])
    d=load_npz(ROOT/"dictionary.npz")
    if name=="bit9":
        return d["binary"],np.tile(np.arange(9,dtype="uint8"),(2,1)),3,9
    assert name in ("edge9","edge16")
    k=int(name[4:])
    return d["classes"],d["groups"+str(k)],5,k
