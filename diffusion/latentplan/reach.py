"""Enumerate exactly reachable selectors. Separate latent fields, routes, and actual images."""
from core import np,ROOT,MODES,save,ACTIONS
from program import Controller
from collections import Counter,defaultdict
import hashlib

def law(q):
    return {int(k):n/len(q) for k,n in Counter(q.tolist()).items()}

def foreground(m,subject,mode):
    locked,part=MODES[mode]
    d=m.d
    result=Counter()
    for design,p in law(d["design"][subject]).items():
        for slot,q in law(d["slot"][design,32*locked:32*(locked+1)]).items():
            for tint,r in law(d["tint"][slot]).items():
                for x,s in law(d["shift"][slot,32*locked:32*(locked+1)]).items():
                    for k,t in law(d["head"][tint,32*(1-part):32*(2-part)]).items():
                        result[tint,x,k]+=p*q*r*s*t
    assert abs(sum(result.values())-1)<1e-8
    return result

def skies(m,place,mode):
    return [{4*place:1.} if MODES[mode][0] else law(m.d["camera"][place,32*x:32*(x+1)]) for x in range(7)]
def abbr(data):
    return hashlib.blake2b(data.tobytes(),digest_size=16).digest()

def case(m,prompt,mode):
    title,place=m.bank.parse(prompt)
    if mode.startswith("legacy"):
        n=10 if mode=="legacyFixed" else 32
        choices={(16*title+j%16,3,4*place+int((j%16)>=10)+2*(j//16),0):1/n for j in range(n)}
    else:
        sky=skies(m,place,mode)
        choices={(a,x,b,k):p*q for (a,x,k),p in foreground(m,title,mode).items() for b,q in sky[x].items()}
    fields=Counter()
    for key,p in choices.items():
        fields[abbr(m.field(key))]+=p
    probs=np.asarray(list(fields.values()))
    result=dict(routes=len(choices),distinctFields=len(fields),collisionProbability=float((probs**2).sum()),
         entropyEffective=float(np.exp(-(probs*np.log(probs)).sum())),
         expectedDistinctInTen=float((1-(1-probs)**10).sum()))
    return fields,result

def extent(m,mode):
    # Sets combine equivalent foreground fields across tint defaults before enumerating skies.
    memo={}
    by_source=defaultdict(int)
    by_code=defaultdict(int)
    world_hashes={abbr(field):i for i,field in enumerate(m.bank.worlds)}
    counts=[[],[]]
    for s,sub in enumerate(m.bank.subjects):
        action=ACTIONS.index(sub["action"])
        choices=foreground(m,s,mode)
        bins=np.bincount([x for a,x,h in choices],minlength=7)
        worlds=[0]*7
        for j in range(16):
            selected=skies(m,16*action+j,mode)
            count=0
            for x,selection in enumerate(selected):
                for sky in selection:
                    worlds[x]|=1<<world_hashes[abbr(m.bank.worlds[sky])]
                count+=int(bins[x])*len(selection)
            counts[int(sub["color"] is None)].append(count)
        for key in choices:
            a,x,k=key
            if key not in memo:
                memo[key]=abbr(m.actorfield(a,x,k))
            by_source[key]|=worlds[x]
            by_code[memo[key]]|=worlds[x]
    def stats(v):
        return dict(min=min(v),median=float(np.median(v)),max=max(v),captions=len(v))
    return dict(actorSelections=len(by_source),distinctForeground=len(by_code),
         selectedForegroundWithDistinctWorld=sum(v.bit_count() for v in by_source.values()),
         distinctForegroundWorldPairs=sum(v.bit_count() for v in by_code.values()),
         explicit=stats(counts[0]),unspecified=stats(counts[1]))
def run():
    m=Controller()
    out={"modes":{},"cases":{}}
    for mode in MODES:
        result=extent(m,mode)
        print(mode,result,flush=True)
        out["modes"][mode]=result
    for caption in [m.meta["prompts"][1],m.meta["prompts"][0],
                    "a blue robot fishing beneath a cherry blossom tree at sunset"]:
        row=out["cases"][caption]={}
        old=None
        for mode in ["legacy","legacyFixed","F","H","A","M"]:
            fields,result=case(m,caption,mode)
            if old is None:
                old=set(fields)
            result["newRelativeToLegacy"]=len(set(fields)-old)
            row[mode]=result
            print(caption[:18],mode,len(fields),round(result["expectedDistinctInTen"],2),flush=True)
    save(ROOT/"reach.json",out)
if __name__=="__main__":
    run()
