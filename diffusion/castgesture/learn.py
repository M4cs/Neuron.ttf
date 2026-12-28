"""Fit a conditional vector quantizer for the articulated pose distribution.
No held-out scene, landmark or mask enters training or sampling.
"""
from study import *
from collections import Counter

def basis(t):
    # Main effects model of mean posture and anatomy. Conditional centering
    # preserves dynamic variation while removing family-specific eye offsets.
    return np.column_stack([np.ones(len(t)),*[np.eye(len(VOC[k]))[t[:,COL.index(k)]] for k in ['actor','design','action']]])
def fit_mean(tags,p):
    x=basis(tags)
    return np.linalg.solve(x.T@x+.015*np.eye(x.shape[1]),x.T@p.reshape(len(x),-1))
def conditioned(tags,w):return (basis(tags)@w).reshape(-1,9,2)
def distances(a,b):
    aa=np.square(a).sum(1)[:,None];bb=np.square(b).sum(1)[None]
    return (aa+bb-2*a@b.T).clip(min=0)
def quantizer(v,k=10):
    # Farthest-first, then rounded-centroid iterations. Distortion uses no
    # palette, world, equipment, clothing, or orientation features.
    chosen=[int(np.argmin(np.square(v-v.mean(0)).sum(1)))]
    while len(chosen)<k:chosen.append(int(np.argmax(distances(v,v[chosen]).min(1))))
    center=v[chosen]
    for _ in range(24):
        labels=distances(v,center).argmin(1)
        assert len(np.unique(labels))==k
        updated=np.vstack([v[labels==j].mean(0) for j in range(k)])
        if np.max(np.abs(updated-center))<1e-8:break
        center=updated
    return labels,center
def fit(tags,pts):
    base=fit_mean(tags,pts)
    residual=pts-conditioned(tags,base)
    # The two wrist centers move equipment, while neck, eyes and feet
    # separate upper and lower-body posture. Suppress prop-only differences.
    gain=np.array([0,.42,1,1,.74,.74,0,0,.92])[None,:,None]
    vector=(residual*gain).reshape(len(tags),-1)
    controls=np.array([COL.index(k) for k in COMMANDS])
    actions=tags[:,COL.index('action')]
    result=[];book=[];caption=[];scatter=[];sizes=[];analysis={}
    for a,action in enumerate(VOC['action']):
        idx=np.flatnonzero(actions==a)
        assert len(idx)==2640
        v=vector[idx]
        y,centers=quantizer(v)
        # For each learned code, infer low-bandwidth command labels from
        # observed motion. The joint vector itself is a conditional mean.
        deltas=[];attr=[];std=[];counts=[]
        for j in range(DIGITS):
            members=idx[y==j]
            d=residual[members]
            target=d.mean(0)
            error=np.square((d-target)*gain).sum((1,2))
            pool=tags[members][:,controls]
            # Discrete joint majority, with mean pose error breaking ties.
            classes,inverse,count=np.unique(pool,axis=0,return_counts=True,return_inverse=True)
            mean_loss=np.bincount(inverse,weights=error)/count
            winner=(mean_loss-.12*np.log1p(count)).argmin()
            attr.append(classes[winner]);deltas.append(target)
            std.append(d.std(0));counts.append(len(members))
        book.append(deltas);caption.append(attr);scatter.append(std);sizes.append(counts)
        p=pts[idx]-pts[idx,:1]
        classes=lambda cols:int(len(np.unique(p[:,cols],axis=0)))
        analysis[action]=dict(rows=len(idx),counts=counts,hand_pairs=classes([2,3]),limbs_neck=classes(LIMBS),
            body=classes(DYNAMIC),weighted_rmse=float(np.sqrt(np.mean(distances(v,centers).min(1)))))
    return dict(base=base,centers=np.array(book),controls=np.array(caption),scatter=np.array(scatter),
           support=np.array(sizes)),analysis

def generate(q,digits,learned,coeffs):
    # Only the three identity labels and the digit affect the learned
    # phenotype. Label columns outside this list remain frozen across digits.
    tag=encode(q)
    a=tag[:,COL.index('action')]
    d=np.array(digits)
    t=tag.copy()
    t[:,[COL.index(k) for k in COMMANDS]]=learned['controls'][a,d]
    mean=conditioned(t,learned['base'])
    offsets=learned['centers'][a,d]
    pure=np.rint(mean+offsets).astype('int16')
    # A projection through the frozen calibrated control-to-joint head
    # guarantees learned command and attachment predictions stay aligned.
    projected=wide_pose(t,*coeffs)
    uncertainty=learned['scatter'][a,d]
    hybrid=np.where(uncertainty>.7,projected,pure)
    # Extrapolation is deliberately stress-tested, never an authored pose.
    bigger=np.rint(mean+1.75*offsets).astype('int16')
    return t,dict(learned=pure,projected=projected,hybrid=hybrid,stretch=bigger)
def trained():
    tags,pts,ids,coeffs=only_train()
    values,analysis=fit(tags,pts)
    file=ROOT/'motion.npz'
    np.savez_compressed(file,**values)
    save(ROOT/'motion.json',dict(source=M['controls'],training=len(tags),
        fit_ids=hashlib.sha256(ids.astype('<i4').tobytes()).hexdigest(),digest=sha(file),shape_labels=COMMANDS,
        levels=DIGITS,summary=analysis))
    for a,r in analysis.items():print(a,r['hand_pairs'],r['limbs_neck'],r['body'],min(r['counts']),max(r['counts']),round(r['weighted_rmse'],2))
def panels():
    _,_,_,coeffs=only_train()
    info=read(ROOT/'motion.json')
    assert sha(ROOT/'motion.npz')==info['digest']
    with np.load(ROOT/'motion.npz') as z:learner=dict(z)
    plans=read(LAT/'cast/plan.json')['featured']
    initial=[];fixed=[];authored=[];digits=[]
    for c in CASES:
        i=c['id'];actor=c['actor']
        for k,design in enumerate(PLAN['actors'][actor]['train']):
            # Hold style, camera, world, light, body pigment, design, clothing,
            # wing type and vehicle finish fixed through all ten digits.
            b=plans[i][0].copy()
            b['design']=design
            for key in ['outfit','eyeColor','scarf','trim','tailLift']:
                b[key]=plans[i][k][key]
            assert c['actor']==b['actor'] and c['action']==b['action']
            for d in range(DIGITS):
                initial.append(dict(case=i,design=k,digit=d,world=c['world'],split='held' if i<6 else 'seen'))
                fixed.append(b.copy())
                authored.append({**b,**{key:plans[i][d][key] for key in COMMANDS}})
                digits.append(d)
    assert len(fixed)==360
    t,poses=generate(fixed,digits,learner,coeffs)
    variants={'noise':(encode(fixed),wide_pose(encode(fixed),*coeffs)),
              'authored':(encode(authored),wide_pose(encode(authored),*coeffs)),
              **{k:(t,p) for k,p in poses.items()}}
    payload=[];plans_out=[];group={}
    for name_,(tags,p) in variants.items():
        changed={COL[i] for i in np.flatnonzero((encode(fixed)!=tags).any(0))}
        assert changed.issubset(set(COMMANDS))
        assert np.array_equal(p[:,0],variants['noise'][1][:,0])
        assert np.all(p>=0) and np.all(p<np.array([96,64]))
        plans_out.extend({**r,'version':name_,'tags':q} for r,q in zip(initial,name(tags)))
        payload.append(p)
        group[name_]={}
        for c in range(12):
            q=p[30*c:30*(c+1)].reshape(3,10,9,2)
            u=lambda parts:[len(np.unique(a[:,parts],axis=0)) for a in q]
            group[name_][str(c)]=dict(hands=u([2,3]),limbs=u(LIMBS),body=u(DYNAMIC))
    positions=np.concatenate(payload)
    np.savez_compressed(ROOT/'poses.npz',positions=positions)
    store_rows(ROOT/'plans.jsonl',plans_out)
    save(ROOT/'plans.json',dict(order=list(variants),n=len(positions),poses=sha(ROOT/'poses.npz'),
        tags=sha(ROOT/'plans.jsonl'),controls=sha(LAT/'cast/plan.json'),model=info['digest'],unique=group))
    for k,v in group.items():print(k,[v[str(i)]['limbs'][0] for i in range(6)])
if __name__=='__main__':
    trained();panels()
