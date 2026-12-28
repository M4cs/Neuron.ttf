"""Interleave all ten preloaded font variants so local load is less confounded with variant order."""
from base import np,ROOT,OUT,HERE,CACHE,SPLIT,load,save,sha,check
from study import Captions
from pairfit import NAMES
import uharfbuzz as hb
import time

def run():
    data=Captions()
    fonts={}
    reference=load(HERE/"native.json")
    assert reference["inputs"]==data.manifest
    for name in ("independent","full","cpu8","cpu32",*NAMES):
        if name in NAMES:
            row=load(ROOT/(name+"-metrics.json"))["native"]
            path=OUT/name/"Latent.ttf"
        else:
            row=reference["models"][name]
            root=SPLIT if name in ("independent","full") else CACHE/name
            path=root/("Independent.ttf" if name=="independent" else "Latent.ttf")
        check(path,row["font"])
        hbfont=hb.Font(hb.Face(path.read_bytes()))
        hbfont.set_variations({"PLAY":row.get("steps",8)})
        fonts[name]=hbfont
    rng=np.random.default_rng(90691)
    order=rng.permutation(len(data.lines))[:208]
    elapsed={name:[] for name in fonts}
    for i,idx in enumerate(order):
        for name in rng.permutation(list(fonts)):
            buf=hb.Buffer()
            buf.add_str(data.lines[idx])
            buf.guess_segment_properties()
            start=time.perf_counter_ns()
            hb.shape(fonts[name],buf)
            cost=(time.perf_counter_ns()-start)/1e6
            assert len(buf)==4609
            if i>=8:
                elapsed[name].append(cost)
    out=dict(shaper=hb.version_string(),seed=90691,warmup=8,n=200,models={})
    for name,values in elapsed.items():
        median,p95=np.percentile(values,[50,95])
        out["models"][name]=dict(medianMs=float(median),p95Ms=float(p95))
        print(name,*np.round([median,p95],3),flush=True)
    save(ROOT/"benchmark.json",out)
if __name__=="__main__":
    run()
