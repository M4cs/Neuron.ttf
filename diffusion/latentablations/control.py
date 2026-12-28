"""Train-only statistics, exact network, frozen sampler controls and isolated native compilation."""
from common import (np, HERE, POSE, BANK, LATENT, SPLIT, CACHE, training, load_npz, load, save,
                    check, sha, rankmap, fit_ranks)
from denoise import MaskScore, lower, contexts
from infer import Sampler
import torch, shutil, subprocess, argparse, time
torch.set_num_threads(1)
TEMP=.45
# Which checkpoint, operator, and reveal schedule are used. All columns use the same noise tape.
METHODS={
    "mode":("frozen","mode",8),
    "independent":("frozen","empirical",8),
    "masked":("frozen","masked",8),
    "full":("frozen","reverse",8),
    "weakMode":("weak","mode",8),
    "weakIndependent":("weak","empirical",8),
    "weakMasked":("weak","masked",8),
    "weakFull":("weak","reverse",8),
    "cpu8":("cpu8","reverse",8),
    "cpu8at32":("cpu8","reverse",32),
    "cpu32at8":("cpu32","reverse",8),
    "cpu32":("cpu32","reverse",32),
}
class Fitted:
    @torch.no_grad()
    def __init__(self,name,d):
        if name=="frozen":
            a=load_npz(POSE/"weights.npz")
            a.update({k:d[k] for k in ("support","counts","classes")})
            a["remap"]=np.arange(len(d["counts"]),dtype="uint16")
            self.digest=sha(POSE/"weights.npz")
        else:
            spec=load(HERE/(name+".json"))
            check(POSE/"training.npz",spec["training"])
            check(POSE/"project.npz",spec["project"])
            check(HERE/(name+".npz"),spec["checkpoint"])
            a=load_npz(HERE/(name+".npz"))
            self.digest=spec["checkpoint"]
        self.remap=a["remap"]
        self.classes=a["classes"]
        self.rank=rankmap(a["support"],a["counts"])
        n=len(a["counts"])
        counts=torch.from_numpy(a["counts"]).double()
        net=MaskScore(dict(R=n,top=32),counts).double().eval()
        for key,p in net.named_parameters():
            p.copy_(torch.from_numpy(a[key]))
        net.prior=(counts/counts.sum(1,keepdim=True)).log()
        allctx=contexts({},"cpu")
        scores=[]
        for subset in torch.arange(n).split(64):
            r=subset.repeat_interleave(81)
            ctx=allctx.repeat(len(subset),1)
            scores.append(net(r,ctx).reshape(-1,81,32))
        self.logits=torch.cat(scores)
        self.base=net.prior[:,None,:]
        self.support=torch.from_numpy(a["support"].astype(np.int64))
    def table(self,operation):
        if operation=="mode":
            score=torch.full_like(self.base,float("-inf"))
            score[:,:,0]=0
        elif operation=="empirical":
            score=self.base
        elif operation=="masked":
            score=self.logits[:,:1]
        elif operation=="reverse":
            score=self.logits
        else:
            raise ValueError(operation)
        unscaled=score.softmax(-1).numpy()
        actual=lower((score/TEMP).softmax(-1).reshape(-1,32),
            self.support.repeat_interleave(score.size(1),0)).reshape(score.shape)
        return unscaled,actual
class Control:
    def __init__(self,name,fit):
        self.name=name
        source,operation,self.steps=METHODS[name]
        self.independent=operation!="reverse"
        self.fit=fit
        self.classes=np.r_[fit.classes,np.uint8(0)]
        self.p,self.table=fit.table(operation)
        if name in ("full","independent"):
            filename="independent.u16" if self.independent else "transition.u16"
            assert self.table.tobytes()==(SPLIT/filename).read_bytes()
        self.directory=SPLIT if name in ("full","independent") else CACHE/name
    def build(self):
        if self.directory==SPLIT:
            return
        out=self.directory
        out.mkdir(exist_ok=True,parents=True)
        meta=load(SPLIT/"prior.json")
        meta.update(classes=self.fit.classes.tolist())
        save(out/"prior.json",meta)
        for path in ["actors.u16","worlds.u16","fusion.u16"]:
            shutil.copyfile(SPLIT/path,out/path)
        save(out/"sampler.json",dict(bins=32,steps=self.steps,temperature=TEMP,weights=self.fit.digest,
                                     control=self.name))
        self.table[self.fit.remap].tofile(out/("independent.u16" if self.independent else "transition.u16"))
        command=["node","--max-old-space-size=5200", "build.mjs",str(BANK),str(out),"--layers","--trace"]
        if self.independent:
            command+=["--independent"]
        subprocess.run(command,cwd=LATENT,check=True)
    def sampler(self):
        return Sampler(BANK,self.directory,self.independent,True)

def controls(names):
    d=training()
    for name,expected in load(SPLIT/"lock.json").items():
        check(SPLIT/name,expected)
    check(SPLIT/"Latent.ttf",load(SPLIT/"validation.json")["ttf"])
    check(SPLIT/"Independent.ttf","722de049b4386ac06a0ecaf8d084b6bb22d3f157057bfc7fe32f41979c14f944")
    assert np.array_equal(d["classes"],load(SPLIT/"prior.json")["classes"])
    top,qty=fit_ranks(d["assignments"],d["z"],len(d["counts"]))
    assert np.array_equal(qty,d["counts"]) and np.array_equal(top,d["support"])
    for src in dict.fromkeys(METHODS[name][0] for name in names):
        fit=Fitted(src,d)
        for name in names:
            if METHODS[name][0]==src:
                yield Control(name,fit)
if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("names",nargs="*")
    args=cli.parse_args()
    for c in controls(args.names or list(METHODS)):
        print("Building",c.name,flush=True)
        c.build()
        sampler=c.sampler()
        sampler.test(sampler.text("a purple winged fox",3))
        print("Verified every step of",c.name,flush=True)
