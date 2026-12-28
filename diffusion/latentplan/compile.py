"""Rebuild the native controller and projected local head fields offline."""
from core import np,ROOT,OUT,BANK,SPLIT,load,save,sha,check,load_npz,Bank
import subprocess
def run():
    bank=Bank()
    source=load(ROOT/"planner.json")
    check(ROOT/"decisions.npz",source["decisions"])
    check(ROOT/"heads.npz",source["heads"])
    assert source["selection"]==bank.meta["selection"]
    heads=load_npz(ROOT/"heads.npz")
    data={k:v.tolist() for k,v in load_npz(ROOT/"decisions.npz").items()}
    OUT.mkdir(exist_ok=True)
    data["side"]=heads["head"].shape[-1]
    save(OUT/"plan.json",data)
    heads["head"].astype("<u2").tofile(OUT/"heads.u16")
    subprocess.run(["node","--max-old-space-size=4200","build.mjs",str(BANK),str(SPLIT),str(OUT)],
                   cwd=ROOT,check=True)
    print({f:sha(OUT/f) for f in ["Plan.ttf","PlanTrace.ttf","Selector.ttf"]},flush=True)
if __name__=="__main__":
    run()
