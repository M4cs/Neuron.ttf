"""Independent image readouts, structural diversity and frozen local-noise interventions."""
from core import np,HERE,CACHE,ROOT,OUT,BANK,SPLIT,MODES,load,load_npz,save,check,sha
from program import Controller,Sampler
from landmarks import restore
from probe import reload,labels,LABELS
from diversity import pairwise
from study import Captions
from quality import texture
from codec import rebuild

def movement(m,p,q,left,right,loc1,loc2):
    assert np.array_equal(p[:,:3],q[:,:3]) and np.all(p[:,3]==0) and np.all(q[:,3]!=0)
    a=q[:,0]
    code=m.d["maps"][q[:,3],0]
    expected=m.book["delta"][a,code]-m.book["old"][a]
    expected[m.bank.right[a],0]*=-1
    measured=loc2-loc1
    moved=(expected!=0).any(1)
    delta=measured[moved,0]
    wants=expected[moved]
    still=~moved
    assert np.array_equal(left[still],right[still])
    hand=measured[moved,1:]
    rng=np.random.default_rng(7241)
    def same(u,v):
        return float((u==v).all(1).mean())
    shuffled=[same(delta,rng.permutation(wants,axis=0)) for i in range(500)]
    return dict(pairs=len(p),nonzeroOffsets=int(moved.sum()),unchangedAtZero=int(still.sum()),
        changedPixels=float((left[moved]!=right[moved]).mean()),
        fractionChanged=float((left[moved]!=right[moved]).any((1,2)).mean()),
        exactEyeMovement=same(delta,wants),
        withinOne=float((np.abs(delta-wants).max(1)<=1).mean()),
        movesInRequestedDirection=float(((delta*wants).sum(1)>0).mean()),
        movementMeanAbsoluteError=float(np.abs(delta-wants).mean()),
        meanRequestedManhattan=float(np.abs(wants).sum(1).mean()),
        meanObservedManhattan=float(np.abs(delta).sum(1).mean()),
        bothHandsUnchanged=float((hand==0).all((1,2)).mean()),
        bothHandsWithinOne=float((np.abs(hand).max((1,2))<=1).mean()),
        meanHandDisplacement=float(np.abs(hand).mean()),
        shuffledExact=float(np.mean(shuffled)),shuffled95=np.quantile(shuffled,[.025,.975]).tolist())

def colored(m,text):
    s,place=m.bank.parse(text)
    subject=m.bank.subjects[s]
    if not subject["color"]:
        subject=m.bank.subjects[s+1]
        assert subject["color"]=="blue"
    return subject["phrase"]+" "+m.bank.settings[place%16]["phrase"]

def diversity(m,probe):
    old=Sampler(BANK,SPLIT,False,False)
    canonical=[colored(m,p) for p in m.meta["prompts"]]
    out=dict(captions=canonical,seeds=list(range(10)),localSeed=0,models={})
    for mode in ["legacy",*MODES]:
        values=[]
        lines=[]
        for text in canonical:
            for seed in range(10):
                if mode=="legacy":
                    line=old.text(text,0)
                    h,rest=line.split("|")
                    lines.append(h+"|"+old.alphabet[seed]+rest[1:])
                else:
                    lines.append(m.text(text,seed,mode,local=0))
        if mode=="legacy":
            outputs=np.stack([old.font.shape(v,8) for v in lines])
        else:
            plans,_,outputs=m.sample(lines)
            for line,x in zip(lines,outputs):
                m.font.test(line,x,8)
        masks=probe.predict(outputs)[1]
        for i,cap in enumerate(canonical):
            idx=slice(i*10,(i+1)*10)
            pair=pairwise(outputs[idx],masks[idx])
            if mode=="legacy":
                pair.update(actorBanks=10,worlds=1,shifts=1)
            else:
                rows=plans[idx]
                pair.update(actorBanks=len(set(rows[:,0])),worlds=len(set(rows[:,2])),shifts=len(set(rows[:,1])))
                if mode in ("F","H"):
                    assert (rows[:,1]==3).all() and (rows[:,0]%16<10).all() and (rows[:,2]%4==0).all()
            values.append(pair)
        out["models"][mode]=dict(byPrompt=values,mean={k:float(np.mean([v[k] for v in values])) for k in values[0]})
        print("Diversity",mode,out["models"][mode]["mean"],flush=True)
    return out

def run():
    m=Controller(True)
    data=Captions()
    test=load(ROOT/"verification.json")
    assert test["inputs"]==data.manifest
    check(OUT/"Plan.ttf",test["font"])
    observer=restore()
    probe=reload()
    truth=labels(data.rows)
    out=dict(labels={},movements={},observer=sha(ROOT/"observer.npz"),probe=sha(HERE/"probe.npz"))
    cache={}
    for mode in ["legacy",*MODES]:
        if mode=="legacy":
            check(CACHE/"full.u16",load(HERE/"native.json")["models"]["full"]["outputs"])
            x=rebuild(np.fromfile(CACHE/"full.u16","<u2").reshape(-1,32,48),m.decoder)
        else:
            f=OUT/(mode+".npz")
            check(f,test["modes"][mode]["output"])
            d=load_npz(f)
            x=d["images"]
            cache[mode]=(d["plans"],x,observer.locate(x))
        pred,_=probe.predict(x)
        same=pred[data.index]==truth
        row=out["labels"][mode]={k:float(v) for k,v in zip(LABELS,same.mean(0))}
        row["all"]=float(same.all(1).mean())
        row["unique"]=float(same[np.unique(data.index,return_index=True)[1]].all(1).mean())
        row.update({k:float(v.mean()) for k,v in texture(x).items()})
        print(mode,round(row["all"],4),round(row["unique"],4),flush=True)
    for a,b in [("F","H"),("A","M")]:
        p,left,l1=cache[a]
        q,right,l2=cache[b]
        out["movements"][a+"-"+b]=movement(m,p,q,left,right,l1,l2)
        print(a,b,out["movements"][a+"-"+b],flush=True)
    out["diversity"]=diversity(m,probe)
    save(ROOT/"measurements.json",out)
if __name__=="__main__":
    run()
