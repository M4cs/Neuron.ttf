"""Fine geometry checks beyond the coarse action and posture classes.
These compare recovered coordinates with reference or planned labels only
after the font render and independent reader predictions are complete."""
from data import *
meta=read(ROOT/'protocol.json')
def values(s,mode):
    gathered=[]
    for seed in meta['probe_seeds']:
        with np.load(ROOT/f'{mode}-{s}-{seed}.npz') as p:
            gathered.append(p['kp'].astype(float))
            ids=p['ids']
    kp=np.stack(gathered)
    if mode=='shaped':
        result=read(ROOT/'shaped.json')
        assert result['plan']==digest(LAT/'cast/plan.json')
        plans=read(LAT/'cast/plan.json')['featured']
        rr=[{**plans[r['case']][r['slot']],**r} for r in rows(ROOT/'shaped.jsonl')]
        targets=np.array([[r['hipX'],r['hipY'],r['reach'],r['neckX']] for r in rr])
    elif mode in ('replay','replayed'):
        plans=read(ROOT/'mapping.json')
        rr=[]
        for r,x in zip(rows(ROOT/'replay.jsonl'),plans):
            assert (r['case'],r['tape'])==(x['case'],x['tape'])
            case=meta['cases'][r['case']]
            q=x['tags']
            rr.append(dict(**r,reach=q['reach'],neckX=q['neckX'],hipX=r['anchors']['hip'][0],
                       hipY=r['anchors']['hip'][1],split='held' if case['heldAction'] else 'seen'))
        targets=np.array([[r['hipX'],r['hipY'],r['reach'],r['neckX']] for r in rr])
    else:
        source,_=select()
        rr=[source[i] for i in ids]
        targets=[]
        for r in rr:
            a=r['anchors']
            x,y=a['hip']
            d=1 if r['facing']=='left' else -1
            targets.append([x,y,(a['farGrip'][0]-x)*d,(a['neck'][0]-x)*d])
        targets=np.array(targets)
    target_steer=np.array([r['steering'] for r in rr])
    target_span=np.array([r['keySpan'] for r in rr])
    direction=np.array([1 if r['facing']=='left' else -1 for r in rr])
    action=np.array([r['action'] for r in rr])
    car=action=='driving';keys=action=='playing keys'
    # Median of three independent estimates. Neither geometry labels nor
    # activity choices are needed to run the landmark networks.
    estimate_steer=np.median(kp[:,:,2,1]-kp[:,:,3,1],axis=0)/2
    estimate_span=np.median(np.abs(kp[:,:,2,0]-kp[:,:,3,0]),axis=0)
    reach=np.median(kp[:,:,3,0]-kp[:,:,1,0],axis=0)*direction
    neck=np.median(kp[:,:,6,0]-kp[:,:,1,0],axis=0)*direction
    hip=np.median(kp[:,:,1],axis=0)
    measures=dict(
       steering_sign=np.where(car,np.sign(estimate_steer)==np.sign(target_steer),np.nan),
       steering_within_one=np.where(car,np.abs(estimate_steer-target_steer)<=1,np.nan),
       steering_mae=np.where(car,np.abs(estimate_steer-target_steer),np.nan),
       key_span_within_two=np.where(keys,np.abs(estimate_span-target_span)<=2,np.nan),
       key_span_mae=np.where(keys,np.abs(estimate_span-target_span),np.nan),
       reach_within_two=np.abs(reach-targets[:,2])<=2,neck_within_two=np.abs(neck-targets[:,3])<=2,
       hip_within_two=np.max(np.abs(hip-targets[:,:2]),1)<=2)
    split=np.array([r['split'] for r in rr])
    groups={k:np.where(split==k)[0] for k in sorted(set(split))}
    if mode in ('shaped','replay','replayed'):
        groups.update({str(i):np.array([j for j,r in enumerate(rr) if r['case']==i]) for i in range(12)})
    else:
        for c in meta['cases'][:6]:
            groups[str(c['id'])]=np.array([j for j,r in enumerate(rr) if r['split']=='test_action' and r['action']==c['action']])
    answer={}
    for name,ix in groups.items():
        out=answer[name]=dict(n=len(ix),driving=int(car[ix].sum()),keys=int(keys[ix].sum()))
        for key,v in measures.items():
            q=v[ix];q=q[np.isfinite(q)]
            if len(q):out[key]=float(q.mean())
    return answer
if __name__=='__main__':
    for mode in ['reference','codec','shaped']:
        ans={s:values(s,mode) for s in (1,2)}
        store(ROOT/(mode+'-gestures.json'),ans)
        for s,a in ans.items():
            for key in (['held','seen'] if mode=='shaped' else ['test_action','calibration']):
                print(mode,s,key,{k:round(v,4) for k,v in a[key].items()})
