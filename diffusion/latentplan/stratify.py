"""Ten-shot diversity with prompt-independent stratified entropy and matched legacy IID controls."""
from core import np,ROOT,MODES,OUT,BANK,SPLIT,save
from program import Controller,Sampler
from measure import colored
from diversity import pairwise
from probe import reload
from reach import foreground,case

def schedules(m):
    # A random permutation of ten equal-probability stratum midpoints per dimension.
    rng=np.random.default_rng(12031)
    return [["".join(m.alphabet[int(k)] for k in q) for q in
             np.stack([np.floor((rng.permutation(10)+.5)*3.2) for _ in range(6)],1)]
             for _ in range(64)]
def run():
    m=Controller(True)
    old=Sampler(BANK,SPLIT,False,False)
    probe=reload()
    captions=[colored(m,prompt) for prompt in m.meta["prompts"]]
    panels=schedules(m)
    out=dict(captions=captions,firstDigits=panels[0],seed=12031,panels=len(panels),modes={})
    for mode in ("legacyFixed","F","H","A","M"):
        lines=[]
        stats=[]
        for p in captions:
            prefix=p+"|"
            tail=old.text(p,0).split("|")[1][1:]
            if mode=="legacyFixed":
                lines.extend(prefix+old.alphabet[j]+tail for j in range(10))
                distinct=[10]*len(panels)
            else:
                lines.extend(prefix+mode+q+tail for q in panels[0])
                distinct=[len({m.decide(p,mode,q) for q in v}) for v in panels]
            _,support=case(m,p,mode)
            stats.append(dict(meanSelectorCount=float(np.mean(distinct)),
                 expectedIidUnique=support["expectedDistinctInTen"],distinctFields=support["distinctFields"]))
        if mode=="legacyFixed":
            images=np.stack([old.font.shape(v,8) for v in lines])
        else:
            _,_,images=m.sample(lines)
            for line,img in zip(lines,images):
                m.font.test(line,img,8)
        masks=probe.predict(images)[1]
        for i,row in enumerate(stats):
            span=slice(10*i,10*(i+1))
            row.update(pairwise(images[span],masks[span]))
        out["modes"][mode]=dict(byPrompt=stats,mean={k:float(np.mean([v[k] for v in stats])) for k in stats[0]})
        print(mode,out["modes"][mode]["mean"],flush=True)
    save(ROOT/"stratified.json",out)
if __name__=="__main__":
    run()
