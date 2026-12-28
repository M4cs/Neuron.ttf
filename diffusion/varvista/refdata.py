"""Domain-restricted curriculum and immutable held-split validation for paired refinement."""
from model import FLOWER_LABELS, FLOWERS, SOURCE, OUT, ROOT, np,torch
from data import read,dump,sha,verify_records,encode,retain_credits,bounded
from pathlib import Path
from collections import Counter
import re
TARGETS=('cat','dog','car','bird')
DATASETS=('ready','expanded','focused','focused-eval')
MIN_VIEW=.7
REF=OUT/'refine'

def child(name):
    if not re.fullmatch('[a-z][a-z0-9_-]{1,40}',name):raise ValueError('Bad experiment name')
    folder=REF/name
    if folder.resolve().parent!=REF.resolve() or folder.drive.upper()!='E:':raise ValueError('Invalid output path')
    return folder

def audit_source(name,*,targets=TARGETS,manifest=None):
    assert name in DATASETS
    path=ROOT/'pd12'/name
    meta=read(OUT/'provenance.json')
    classes=tuple(meta['classes']);extra=classes[5:]
    index=read(path/'index.json')
    assert tuple(index['classes'])==extra and classes[:5]==FLOWER_LABELS
    assert set(targets)<=set(extra) and len(set(targets))==len(targets)
    old,test_old,old_meta=verify_records(FLOWERS,FLOWER_LABELS,True)
    base=read(SOURCE/'rows.json')
    assert sha((SOURCE/'rows.json').read_bytes())==meta['training']['commons']['rows']
    new,test,new_meta=verify_records(path,extra,False)
    all_rows=read(path/'rows.json')
    assert len(new)==index['train'] and len(test)==index['test']
    assert len(all_rows)>=len(base)
    # Prefix conservation of every original identity and split. Training crops can change.
    keys=('index','record','category','split','sha256')
    for row,prev in zip(all_rows,base):
        assert tuple(row[k] for k in keys)==tuple(prev[k] for k in keys)
        if prev['split']=='test':assert row['resized']==prev['resized']
    assert all(r['split']=='train' for r in all_rows[len(base):])
    assert len(test)==sum(r['split']=='test' for r in base)
    assert not ({r['resized'] for r in old+test_old}&{r['resized'] for r in all_rows})
    assert len({str(r['record']) for r in all_rows})==len(all_rows)
    digest=sha((path/'audit.json').read_bytes())
    assert digest==index['audit']
    crop_changes=None
    if name=='focused':
        expanded=read(path.parent/'expanded'/'rows.json')
        assert len(expanded)==len(all_rows)
        crop_changes=sum(r['resized']!=b['resized'] for r,b in zip(all_rows,expanded))
        for r,before in zip(all_rows,expanded):
            assert tuple(r[k] for k in keys)==tuple(before[k] for k in keys)
            if r['split']=='test':assert r['resized']==before['resized']
    for r in new:
        v=float(r.get('focusWeight',1.))
        if not np.isfinite(v) or not .5<=v<=1.5:raise ValueError('focusWeight must be in [0.5,1.5]')
    section=dict(path=str(path),classes=classes,allTrain=len(new),test=len(test),audit=digest,
         appended=len(all_rows)-len(base),baseTrainingCropsChanged=sum(a['resized']!=b['resized'] for a,b in zip(all_rows,base)),
         changedFromExpanded=crop_changes,
         originalRows=sha((SOURCE/'rows.json').read_bytes()),
         preservedTestRows=sha(('\n'.join(str(r['index'])+'/'+str(r['record'])+'/'+r['resized'] for r in test)).encode()),
         focusRange=[min(float(r.get('focusWeight',1)) for r in new),max(float(r.get('focusWeight',1)) for r in new)])
    if manifest:
        # Cohort selection only affects training examples. It can never add a held image.
        m=read(manifest)
        if not set(m)<=set(('include','exclude','comment')):raise ValueError('Unsupported cohort field')
        pool={str(r['record']) for r in new}
        keep={str(i) for i in m['include']} if 'include' in m else pool
        reject={str(i) for i in m.get('exclude',[])}
        if not keep<=pool or not reject<=pool:raise ValueError('Manifest references held or unknown rows')
        new=[r for r in new if str(r['record']) in keep-reject]
        if {r['category'] for r in new}!=set(extra):raise ValueError('Cohort must retain all classes')
        section['manifestSHA']=sha(manifest.read_bytes())
        new_meta['trainIds']=[r['index'] for r in new]
        new_meta['categoryCounts']=dict(Counter(r['category'] for r in new))
    if name in ('focused','focused-eval'):
        excluded=[]
        for row in new:
            if row['category'] in targets:
                score=float(row['viewScore'])
                if not np.isfinite(score):raise ValueError('Nonfinite target framing score')
                if score<MIN_VIEW:excluded.append(row)
        dropped={r['index'] for r in excluded}
        new=[r for r in new if r['index'] not in dropped]
        if {r['category'] for r in new}!=set(extra):raise ValueError('Framing selection removed an entire category')
        new_meta['trainIds']=[r['index'] for r in new]
        new_meta['categoryCounts']=dict(Counter(r['category'] for r in new))
        section['framing']=dict(threshold=MIN_VIEW,rejected=dict(Counter(r['category'] for r in excluded)),
                            rejectedImageCount=len(excluded),excludedIndices=sorted(dropped))
        if (path/'focus.json').is_file():section['framing']['focusSHA']=sha((path/'focus.json').read_bytes())
    new_meta['trainGroups']=len({r['group'] for r in new})
    section.update(selected=len(new),flowers=old_meta,commons=new_meta)
    return old,test_old,new,test,section

def weighted(rows):
    # Dampen correlated bursts before bounding individual probabilities.
    w=np.array([r.get('focusWeight',1.) for r in rows],dtype='f8')
    groups=np.unique([r['group'] for r in rows],return_inverse=True)[1]
    count=np.bincount(groups)
    raw=w*np.minimum(1.,4./count[groups])
    prior=raw/raw.sum()
    p=bounded(raw)
    mass=np.bincount(groups,weights=p)
    support=int(np.minimum(count,4).sum())
    info=dict(n=len(w),nGroups=len(count),support=support,power=float(np.clip(np.sqrt(support/128),.20,1.)),
         focusMin=float(w.min()),focusMax=float(w.max()),focusMean=float(w.mean()),
         maxBefore=float(prior.max()),maxAfter=float(p.max()),maxGroup=float(mass.max()))
    return p,info

def plan_for(n0,rows,classes,targets,steps,batch,seed):
    if batch%4 or batch<16:raise ValueError('Expected a batch size divisible by four')
    rng=np.random.default_rng(seed)
    head=batch//4
    other=tuple(k for k in classes[5:] if k not in targets)
    y=np.array([r['category'] for r in rows])
    evidence={};weights={}
    for name in classes[5:]:
        ids=np.flatnonzero(y==name)
        ws,info=weighted([rows[i] for i in ids])
        evidence[name]=info
        weights[name]=ids+n0,ws
    def cohort(group,n):
        ids=np.concatenate([weights[k][0] for k in group])
        mass=np.concatenate([weights[k][1]*evidence[k]['power'] for k in group])
        return rng.choice(ids,size=(steps,n),replace=True,p=mass/mass.sum())
    first=rng.integers(0,n0,size=(steps,head),dtype='i')
    mixed=np.concatenate([first,cohort(other,head),cohort(targets,2*head)],1).astype('i')
    counts=np.bincount(mixed.ravel(),minlength=n0+len(rows))
    # For long schedules, replace a minimal number of repeated slots so that
    # every selected record appears. Never move a slot to another class.
    flat=mixed.ravel()
    for key,(indices,_) in weights.items():
        missing=indices[counts[indices]==0]
        coverage=0
        if counts[indices].sum()>=len(indices):
            for replacement in missing:
                donor=indices[counts[indices].argmax()]
                if counts[donor]<=1:raise RuntimeError('Unexpected coverage deficit')
                slot=rng.choice(np.flatnonzero(flat==donor))
                flat[slot]=replacement;counts[replacement]+=1;counts[donor]-=1
                coverage+=1
        evidence[key]['coverageReplacements']=coverage
        h=counts[indices]
        evidence[key].update(planned=int(h.sum()),minimum=int(h.min()),maximum=int(h.max()),
                             mean=float(h.mean()),covered=int((h>0).sum()))
    assert np.array_equal(counts,np.bincount(mixed.ravel(),minlength=n0+len(rows)))
    assert np.all(mixed[:,:head]<n0) and np.all(np.isin(y[mixed[:,2*head:]-n0],targets))
    return mixed,evidence

def prepare(run,a,*,steps=None,device='cuda'):
    old,u,new,v,meta=audit_source(a.dataset,manifest=a.manifest)
    path=Path(meta['path']);classes=meta['classes']
    meta['flowers']['credits']=retain_credits(FLOWERS,run)
    meta['commons']['credits']=retain_credits(path,run)
    ims=encode(FLOWERS,old,len(u),device,meta['flowers'])
    more=encode(path,new,meta['allTrain']+len(v)-len(new),device,meta['commons'])
    x=torch.cat([ims,more]).permute(0,3,1,2)
    labels=torch.tensor([classes.index(r['category']) for r in old+new],device=device)
    plan,coverage=plan_for(len(old),new,classes,TARGETS,steps or a.steps,a.batch,a.seed)
    meta.update(planSHA256=sha(plan),coverage=coverage,targets=TARGETS)
    return x,labels,torch.as_tensor(plan,device=device,dtype=torch.long),classes,meta
