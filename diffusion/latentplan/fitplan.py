"""Fit a finite conditional categorical model to the frozen training records only."""
from core import np,ROOT,FIT,load_npz,Bank,rows_for_fit,check,sha,load,save,ACTIONS,Q
from collections import Counter,defaultdict

class Categorical:
    """Dirichlet smoothing toward coarser empirical conditionals, ending in uniform."""
    def __init__(self,rows,name,keys):
        self.sequence=[]
        for cols in keys:
            values=defaultdict(Counter)
            for r in rows:
                key=tuple(r[j] for j in cols)
                values[key][r[name]]+=1
            self.sequence.append((cols,values))
    def weights(self,context,options):
        p=np.full(len(options),1./len(options))
        for cols,values in self.sequence:
            hist=values.get(tuple(context[k] for k in cols),{})
            counts=np.array([hist.get(o,0) for o in options])
            p=(counts+8.*p)/(counts.sum()+8.)
        return p

def tables(bank,rows,options):
    meta=bank.meta
    # Project training sky coordinates to the four existing world fields.
    env={(r["action"],r["setting"],r["light"]):i//4 for i,r in enumerate(bank.world)}
    poses=np.array([[95-r["sunX"] if f else r["sunX"],r["sunY"],r["horizon"]]
                    for r,f in zip(bank.world,bank.flipped)]).reshape(-1,4,3)
    targets=np.array([[*r["sun"][:2],r["horizon"]] for r in rows])
    scales=targets.std(0).clip(min=1)
    for target,r in zip(targets,rows):
        q=env[r["action"],r["setting"],r["light"]]
        r["camera"]=int((((poses[q]-target)/scales)**2).sum(1).argmin())
    def fit(target,*keys):
        return Categorical(rows,target,[tuple(v.split()) for v in keys])
    design=fit("design","actor","actor action","actor action color")
    gesture=fit("gesture","action","action design")
    outfit=fit("outfit","actor","actor gesture","actor action gesture")
    right=fit("right","action","action gesture","action gesture design")
    wing=fit("wings","action","action gesture","action gesture actor")
    tint=fit("color","actor","design","design action","design action gesture")
    hip=fit("shift","action","action right","action right design","action right design gesture")
    sky=fit("camera","setting light","setting light action","setting light action shift")
    head=fit("eyeDelta","design action","design action gesture")
    stats=defaultdict(list)
    p_d=np.empty((len(bank.subjects),4))
    p_v=np.zeros((2,len(bank.subjects)*4,16))
    p_c=np.zeros((len(bank.actor),8))
    p_x=np.zeros((len(bank.actor),7))
    p_h=np.zeros((len(bank.actor),9))
    p_s=np.zeros((64,7,4))
    for s,subject in enumerate(bank.subjects):
        choices=bank.actor[16*s:16*(s+1)]
        designs=[v["design"] for v in choices[:4]]
        assert len(set(designs))==4 and all(t["design"]==designs[i%4] for i,t in enumerate(choices))
        p_d[s]=design.weights(subject,designs)
        colors=[v["color"] for v in bank.subjects[s//9*9+1:s//9*9+9]]
        for j,item in enumerate(choices):
            i=16*s+j
            ctx=dict(item,right=bool(bank.right[i]))
            # Relative likelihoods of authored, supported actor slots.
            likelihood=1.
            for model,key,values in [(gesture,"gesture",meta["vocab"]["gesture"]),
                 (outfit,"outfit",meta["vocab"]["outfit"]),(right,"right",[False,True]),
                 (wing,"wings",meta["vocab"]["wings"])]:
                likelihood*=model.weights(ctx,values)[values.index(ctx[key])]
            p_v[0,s*4+j%4,j]=likelihood
            if j<10:
                p_v[1,s*4+j%4,j]=likelihood
            if subject["color"] is None:
                p_c[i]=tint.weights(ctx,colors)
            else:
                p_c[i,colors.index(subject["color"])]=1.
            p_x[i]=hip.weights(ctx,list(range(7)))
            p_h[i]=head.weights(ctx,[tuple(v) for v in options[i].tolist()])
    p_v/=p_v.sum(-1,keepdims=True)
    for e in range(64):
        ctx=bank.world[e*4]
        for shift in range(7):
            p_s[e,shift]=sky.weights(dict(ctx,shift=shift),list(range(4)))
    return dict(design=p_d,slot=p_v,tint=p_c,shift=p_x,camera=p_s,head=p_h)

def draw(p):
    assert np.allclose(p.sum(-1),1.)
    cdf=np.cumsum(p,axis=-1)
    ix=np.stack([(cdf<(j+.5)/Q).sum(-1) for j in range(Q)],-1)
    assert np.take_along_axis(p,ix,-1).min()>0
    return ix

def lower(bank,heads,prob):
    d,v,c,x,s,h=[draw(prob[k]) for k in ("design","slot","tint","shift","camera","head")]
    origin,loc=np.unique(heads["origin"],axis=0,return_inverse=True)
    loc=loc.reshape(-1)
    design=d+np.arange(len(bank.subjects))[:,None]*4
    slot=v+np.arange(len(bank.subjects)*4)[None,:,None]//4*16
    actor_ids=np.arange(len(bank.actor))[:,None]
    tint=(actor_ids//144*9+1+c)*16+actor_ids%16
    assert np.all((tint//16)%9!=0)
    shift=np.concatenate([x,np.full_like(x,3)],axis=1)
    camera=s+np.arange(64)[:,None,None]*4
    camera=np.concatenate([camera.reshape(64,-1),np.arange(64)[:,None]*4],axis=1)
    head=1+loc[:,None]*9+h
    head=np.concatenate([head,np.zeros_like(head)],1)
    head_maps=[[-1,0,0]]+[[k,int(a),int(b)] for a,b in origin for k in range(9)]
    return dict(design=design.tolist(),slot=slot.transpose(1,0,2).reshape(-1,64).tolist(),tint=tint.tolist(),
                shift=shift.tolist(),camera=camera.tolist(),head=head.tolist(),maps=head_maps)

def run():
    bank=Bank()
    spec=load(ROOT/"heads.json")
    check(ROOT/"heads.npz",spec["sha256"])
    assert bank.meta["selection"]==spec["training"]
    heads=load_npz(ROOT/"heads.npz")
    rows=rows_for_fit()
    p=tables(bank,rows,heads["delta"])
    t=lower(bank,heads,p)
    np.savez_compressed(ROOT/"planner.npz",**p)
    # Compact binary decision arrays keep shipping and audit separate.
    np.savez_compressed(ROOT/"decisions.npz",**{k:np.asarray(v,dtype="int16") for k,v in t.items()})
    report=dict(training=len(rows),selection=bank.meta["selection"],factors=sha(FIT/"split/factors.npz"),
        heads=spec["sha256"],planner=sha(ROOT/"planner.npz"),decisions=sha(ROOT/"decisions.npz"),
        alpha=8,quantiles=Q,shapes={k:list(v.shape) for k,v in p.items()},routes=len(t["maps"]),
        dynamic={k:float(np.mean(np.ptp(v,axis=-1)>0)) for k,v in t.items() if k!="maps"})
    save(ROOT/"planner.json",report)
    print(report,flush=True)
if __name__=="__main__":
    run()
