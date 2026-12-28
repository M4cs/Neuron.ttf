"""Report frame-level recognition, masks, calibration and visible contact."""
from data import *
from collections import Counter
from typing import Optional
import csv,sys
META=read(ROOT/'protocol.json')
FAULT=['clean','offset','front']
def measured_geometry(p,truth):
    # All positions are estimated from the image in native coordinate
    # units. At 2x a center is visible if at least 2/4 subpixels agree.
    kp=p['kp'].astype(int); cov=p['coverage'];gap=p['gaps']
    hip,near,far,first,last=kp[:,1],kp[:,2],kp[:,3],kp[:,7],kp[:,8]
    car=truth['action']=='driving'
    keys=truth['action']=='playing keys'
    fly=truth['action']=='flying'
    hands=(cov[:,2:4,1]>=.5).all(1)
    visible=np.where(fly,cov[:,7,1]>=.5,hands)
    nearby=np.where(fly,gap[:,2]<=7,(gap[:,:2]<=5).all(1))
    # Wheel hub must lie between hands. The perimeter is nominally five
    # native units from center and the allowed measurement band is +/-2.
    opposite=(near[:,0]-first[:,0])*(far[:,0]-first[:,0])<0
    radius=np.abs(kp[:,2:4]-first[:,None,:]).max(2)
    wheel=opposite&((radius>=3)&(radius<=7)).all(1)
    door=(cov[:,[1,4,5],2]>=.5).all(1)
    # Keyboard landmarks mark the lowest and highest sampled keys.
    left=np.minimum(first[:,0],last[:,0]); right=np.maximum(first[:,0],last[:,0])
    inside=((kp[:,2:4,0]>=left[:,None]-1)&(kp[:,2:4,0]<=right[:,None]+1)).all(1)
    nearrow=(np.abs(kp[:,2:4,1]-first[:,None,1])<=3).all(1)
    span=np.abs(far[:,0]-near[:,0])
    interval=inside&nearrow&(span>=8)&(span<=22)
    endpoints=(cov[:,7:9,2]>=.5).all(1)
    passed=visible&nearby&np.where(car,wheel&door&endpoints,np.where(keys,interval&endpoints,True))
    return {'landmark_visible':visible,'gear_proximity':nearby,'contact':passed,
            'straddle_wheel':np.where(car,wheel,np.nan),'body_behind_door':np.where(car,door,np.nan),
            'key_positions':np.where(keys,interval,np.nan),'gear_endpoints':np.where(car|keys,endpoints,np.nan),
            'estimated_facing':np.where(far[:,0]<hip[:,0],'left','right')==truth['facing'],
            'eye_peak':p['confidence'][:,0],'mean_joint_peak':p['confidence'].mean(1),
            'isolated_eye_color':p['singleton']}
def summarize(metrics,idx,preds):
    result={'n':int(len(idx))}
    for k,v in metrics.items():
        values=v[idx]
        use=values[np.isfinite(values)]
        if len(use):
            result[k]=round(float(np.mean(use)),7)
            if len(use)!=len(values):result[k+'_n']=int(len(use))
    if 'actor_union' in preds[0]:
        for role in ('actor','gear'):
            ratios=[p[role+'_intersection'][idx].sum()/p[role+'_union'][idx].sum() for p in preds]
            result[role+'_iou']=round(float(np.mean(ratios)),7)
    return result
def score(s,seeds,mode='reference'):
    conf=[read(ROOT/f'run-{s}-{seed}.json') for seed in seeds]
    pred=[]
    for seed in seeds:
        with np.load(ROOT/f'{mode}-{s}-{seed}.npz') as p: pred.append({k:p[k] for k in p.files if k!='seg'})
    ids=pred[0]['ids']
    assert all(np.array_equal(ids,p['ids']) for p in pred)
    reference=mode in ('reference','codec')
    matched=mode in ('replay','replayed')
    if reference:
        source,fit=select()
        rr=[attributes(source[i]) for i in ids]
        assert len(ids)==11808 and len(set(ids.tolist())&set(fit.tolist()))==0
        points=np.array([anchors(r) for r in rr])
    elif matched:
        rr=[]
        for x in rows(ROOT/'replay.jsonl'):
            case=META['cases'][x['case']]
            rr.append(dict(**attributes(x),request_color=case['color'],seed_no=x['tape'],
                      split='held' if case['heldAction'] else 'seen'))
        assert len(rr)==len(ids)==384
        for row in rr:row['seed']=row.pop('seed_no')
        points=np.array([anchors(r) for r in rr])
    else:
        rr=rows(ROOT/'shaped.jsonl')
        assert len(rr)==len(ids)
    truth={k:np.array([r.get(k) for r in rr],object) for k in [*CATS,'facing','split','request_color']}
    preds={};metrics={}
    assert all(m['vocab']==conf[0]['vocab'] for m in conf)
    start=0
    for k in CATS:
        vocab=conf[0]['vocab'][k]
        pr=np.stack([p['prob'][:,start:start+len(vocab)] for p in pred])
        start+=len(vocab)
        if k=='action':
            order=[vocab.index(x) for x in META['actions']]
            pr=pr[:,:,order];vocab=META['actions']
        votes=pr.argmax(2)
        preds[k]=np.array(vocab)[pr.mean(0).argmax(1)]
        applicable=np.isin(truth[k],vocab)
        if k=='paint':applicable&=np.isin(truth['action'],('playing keys','driving'))
        metrics[k]=np.where(applicable,preds[k]==truth[k],np.nan)
        metrics[k+'_unanimous']=(votes==votes[0]).all(0)
        if k=='color' and not reference:
            requested=truth['request_color']
            metrics['explicit_color']=np.where(requested!=None,preds[k]==requested,np.nan)
    metrics['actor_and_action']=(metrics['actor']==1)&(metrics['action']==1)
    metrics['actor_action_pose']=metrics['actor_and_action']&(metrics['pose']==1)
    geo=[measured_geometry(p,truth) for p in pred]
    for k in geo[0]:
        values=np.array([g[k] for g in geo])
        metrics[k]=values.mean(0)
    contacts=np.array([g['contact'] for g in geo])
    metrics['contact_all']=contacts.all(0)
    metrics['contact_majority']=contacts.mean(0)>.5
    valid=np.isin(truth['action'],['driving','playing keys'])
    fault=np.stack([p['fault'] for p in pred])
    cls=fault.mean(0).argmax(1)
    preds['fault']=np.where(valid,np.array(FAULT)[cls],'n/a')
    for i,k in enumerate(FAULT):metrics['fault_'+k]=np.where(valid,cls==i,np.nan)
    metrics['fault_unanimous']=np.where(valid,(fault.argmax(-1)==fault.argmax(-1)[0]).all(0),np.nan)
    if reference or matched:
        for j,k in enumerate(PARTS):
            metrics['pck2_'+k]=np.mean([np.abs(p['kp'][:,j]-points[:,j]).max(1)<=2 for p in pred],axis=0)
        metrics['pck2_all']=np.mean([v for k,v in metrics.items() if k.startswith('pck2_')],axis=0)
    groups={};split=truth['split']
    for category in sorted(set(split)):
        groups[category]=np.where(split==category)[0]
    if reference:
        for case in META['cases'][:6]:
            test=(truth['actor']==case['actor'])&(truth['action']==case['action'])&(split=='test_action')
            groups['action_'+str(case['id'])]=np.where(test)[0]
            if case['color']:groups['explicit_'+str(case['id'])]=np.where(test&(truth['color']==case['color']))[0]
            assert test.sum()==576
    else:
        for case in META['cases']:groups['case_'+str(case['id'])]=np.array([i for i,r in enumerate(rr) if r['case']==case['id']])
    result={k:summarize(metrics,ix,pred) for k,ix in groups.items()}
    if not reference:
        output=[]
        for i,r in enumerate(rr):
            row={k:r.get(k) for k in ['case','seed','prompt','facing','actor','color','action','design','pose','paint']}
            row.update({k+'_pred':v[i] for k,v in preds.items()})
            row.update({(k+'_match' if k in row else k):round(float(v[i]),6) if np.isfinite(v[i]) else '' for k,v in metrics.items()})
            output.append(row)
        prefix=(mode+'-') if matched else ''
        with open(ROOT/f'{prefix}scores-{s}.csv','w',encoding='utf8',newline='') as f:
            w=csv.DictWriter(f,fieldnames=output[0]);w.writeheader();w.writerows(output)
    payload=dict(scale=s,mode=mode,seeds=seeds,groups=result)
    store(ROOT/f'{mode}-{s}-results.json',payload)
    show=['actor','action','pose','color','design','paint','contact_majority','contact_all','fault_clean',
          'actor_iou','gear_iou','pck2_all','isolated_eye_color']
    print(s,' '.join(show))
    for name,q in result.items():
        print(name,q['n'],*(round(100*q[k],2) if k in q else '-' for k in show))
    return payload
if __name__=='__main__':
    mode=sys.argv[1] if len(sys.argv)>1 else 'reference'
    seeds=list(map(int,sys.argv[2:])) or META['probe_seeds']
    for s in [1,2]:score(s,seeds,mode)
