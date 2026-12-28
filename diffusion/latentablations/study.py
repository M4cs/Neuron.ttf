"""Frozen captions and entropy tapes for free running and held-out conditional scoring."""
from common import np, hashlib, SPLIT, BANK, FIT, HERE, CACHE, load, save, sha
from records import records
from infer import Sampler
from collections import Counter

class Captions:
    def __init__(self):
        rows,train,self.images,self.masks=records()
        self.original=rows
        self.test=test=np.flatnonzero(~train)
        self.rows=held=[rows[i] for i in test]
        self.split=np.array([r["split"] for r in held])
        self.cluster=np.unique([str((r["actor"],r["action"],r["setting"])) for r in held],return_inverse=True)[1]
        assert len(set(self.cluster))==48
        self.parser=parser=Sampler(BANK,SPLIT,False,False)
        spec=parser.prior["composition"]
        subjects={(s["actor"],s["action"],s["color"]):s["phrase"] for s in spec["subjects"]}
        places={(s["setting"],s["light"]):s["phrase"] for s in spec["settings"]}
        # The only bridge from held-out labels to the sampling input is this text.
        texts=[subjects[r["actor"],r["action"],r["color"]]+" "+places[r["setting"],r["light"]] for r in held]
        self.prompts,self.index=np.unique(texts,return_inverse=True)
        assert len(self.prompts)==847 and len(self.index)==3319
        # Random roots and local tapes by unique prompt. No source ID, seed, mask or pose input.
        seed=np.random.default_rng(863562).integers(0,2**31,size=len(self.prompts))
        self.lines=[parser.text(q,int(s)) for q,s in zip(self.prompts,seed)]
        self.field,self.reveal,self.roll=inputs(parser,self.lines)
        self.manifest=dict(selection=load(FIT/"inputs.json")["selection"],rows=len(held),captions=len(self.prompts),
            captionsAndNoise=hashlib.sha256("\n".join(self.lines).encode()).hexdigest(),
            fields=hashlib.sha256(self.field.tobytes()).hexdigest(),split=dict(Counter(self.split.tolist())),
            clusters=len(set(self.cluster)),stepsTable=sha(SPLIT/"transition.u16"))
    def subsets(self):
        yield "all",np.ones(len(self.rows),dtype=bool)
        for label in np.unique(self.split):
            yield str(label),self.split==label

def inputs(parser,lines):
    alphabet={x:i for i,x in enumerate(parser.alphabet)}
    fields,noise=[],[]
    for line in lines:
        text,digits=line[:-1].split("|")
        assert line[-1]=="." and len(digits)==3073
        fields.append(parser.select(text,alphabet[digits[0]]))
        noise.append(np.fromiter((alphabet[v] for v in digits[1:]),"uint8").reshape(32,48,2))
    t=np.stack(noise)
    return np.stack(fields),t[...,0].astype("int16"),t[...,1]

def generate(c,field,reveal,roll):
    # Batched independent reference. No access to targets or corresponding masks.
    r=c.fit.remap[field]
    q=reveal*c.steps//32
    if c.independent:
        return c.table[r,0,roll]
    z=np.full(r.shape,2048,dtype="uint16")
    flat=np.arange(z.size,dtype="int32").reshape(z.shape)
    for t in range(c.steps):
        pos=flat[q==t]
        i,j,k=np.unravel_index(pos,z.shape)
        bg=np.pad(c.classes[z],[(0,0),(1,1),(1,1)])
        ctx=bg[i,j+1,k]+3*bg[i,j+1,k+2]+9*bg[i,j,k+1]+27*bg[i,j+2,k+1]
        z[i,j,k]=c.table[r[i,j,k],ctx,roll[i,j,k]]
    assert z.max()<2048
    return z

def bootstrap(values,clusters):
    # Resample all 48 actor/action/place combinations, retaining their original row multiplicities.
    v=np.bincount(clusters,weights=values)
    n=np.bincount(clusters)
    draw=np.random.default_rng(18017).integers(0,len(v),size=(4000,len(v)))
    q=v[draw].sum(1)/n[draw].sum(1)
    return dict(mean=float(values.mean()),clusterBootstrap95=np.quantile(q,[.025,.975]).tolist(),
                groupsBetter=int((v<0).sum()),groupsWorse=int((v>0).sum()),groups=len(v))
