"""Post hoc diagnosis of frozen predictions against planned controls and teacher pixels.

The plan is emitted by the generation pipeline. It is neither source art nor
an annotation of the visible output. Never use it to select images, train or
derive the primary contact scores.
"""
from lock import *
from suite import suite,groups
from local import locate_local
import csv

STAGES=['teacher','quantized','balanced','additive']
def table(path):
    with path.open('r',encoding='utf8') as f:
        return list(csv.DictReader(f))
def frame(q,k):
    return np.asarray([int(r[k]) for r in q])
def coords(q,parts):
    return np.stack([np.stack([frame(q,k+'_'+j) for j in 'xy'],axis=-1) for k in parts],axis=1)
def around(src,points,s,radius):
    d=np.arange(-s*radius,s*(radius+1))
    x=points[:,:,0,None,None]*s+d[None,None,None,:]
    y=points[:,:,1,None,None]*s+d[None,None,:,None]
    return src[np.arange(len(src))[:,None,None,None],y.clip(0,64*s-1),x.clip(0,96*s-1)]
def test(k,s,ref,points,rr):
    location=ROOT/'panels'/k
    run=table(location/f'predicted-{s}.csv');palm=table(location/f'palm-{s}.csv')
    images=np.fromfile(suite(k)/str(96*s)/'scenes.u8',dtype=np.uint8).reshape(-1,64*s,96*s)
    assert len(images)==len(ref)==len(points)==len(run)==len(palm)
    assert np.array_equal(frame(run,'target_id'),np.arange(len(ref)))
    assert np.array_equal(frame(palm,'target_id'),np.arange(len(ref)))
    common=coords(run,['nearGrip','farGrip','item0','hip'])
    nearby=coords(palm,['h0','h1'])
    action=np.array([q['action'] for q in rr]);vehicle=action!='fishing'
    result={}
    # Measure positional agreement without thresholding detection confidence.
    # Low confidence is still reported in the independent palm evaluation.
    ordered=np.abs(common-points).max(-1)
    result['ordered_pair_pck2']=ordered[:,:2].max(1)<=2
    result['ordered_near_pck2']=ordered[:,0]<=2
    result['ordered_far_pck2']=ordered[:,1]<=2
    result['ordered_collapse']=np.all(common[:,0]==common[:,1],-1)
    result['ordered_endpoint_pck2']=ordered[:,2]<=2
    result['ordered_hip_pck2']=ordered[:,3]<=2
    error=np.minimum(*(abs(q-points[:,:2]).max((-2,-1)) for q in (nearby,nearby[:,::-1])))
    result['local_pair_exact']=error==0
    result['local_pair_pck2']=error<=2
    result['local_peak_pck2']=(error<=2)&np.array([r['two_peaks']=='True' for r in palm])
    result['ink_difference']=(images!=ref).mean((1,2))
    for radius in [0,2]:
        boxes=around(images!=ref,points,s,radius)
        diff=boxes.mean((2,3))
        for j,field in enumerate(('near','far','endpoint','hip')):
            result[field+'_changed_r'+str(radius)]=diff[:,j]
        result['hand_changed_r'+str(radius)]=diff[:,:2].mean(1)
    pred=locate_local(s,images)
    heat=pred['peaks'].mean(0)
    odds=around(heat[:,0],points[:,:2],1,1).max((2,3))
    result['near_evidence']=odds[:,0]>=.5
    result['far_evidence']=odds[:,1]>=.5
    result['both_evidence']=odds.min(1)>=.5
    hub=around(heat[:,1],points[:,2:3],1,1).max((1,2,3))
    result['boss_evidence']=np.where(vehicle,hub>.35,np.nan)
    a,b,c=pred['masks'];seg=np.where(b==c,b,a)
    palms=around(seg==4,points[:,:2],s,0).mean((2,3))
    result['both_center_ink']=palms.min(1)>=.5
    result['near_center_ink']=palms[:,0]>=.5
    result['far_center_ink']=palms[:,1]>=.5
    mask=around(seg==6,points[:,2:3],s,0).mean((1,2,3))
    result['boss_center_ink']=np.where(vehicle,mask>=.5,np.nan)
    for source,keys in [(run,['controlled_contact','controlled_occlusion','contact','actor','color','action','object','light','view','gesture','actor_light','gear_light']), (palm,['paired_touch','local_contact','local_span'])]:
        for key in keys:result[key]=np.array([float(r[key]) if r[key] not in ('True','False') else float(r[key]=='True') for r in source])
    with (location/f'diagnostic-{s}.csv').open('w',encoding='utf8',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(['id','actor','action',*result])
        for j,row in enumerate(rr):
            out.writerow([row['id'],row['actor'],row['action'],*[v[j] for v in result.values()]])
    return result
def stats(values,index):
    out=dict(n=int(index.sum()))
    for k,v in values.items():
        z=v[index];z=z[np.isfinite(z)]
        if len(z):out[k]=round(float(np.mean(z)),6)
    return out
def run(s):
    path=suite('teacher')/'plan.jsonl'
    plan=rows(path);rr=rows(suite('teacher')/'192/rows.jsonl')
    assert len(rr)==len(plan) and all(r['id']==p['id']==j for j,(r,p) in enumerate(zip(rr,plan)))
    points=np.array([[p['anchors'][f] for f in ['nearGrip','farGrip',PLAN['endpoints'][r['action']][0],'hip']] for p,r in zip(plan,rr)])
    ref=np.fromfile(suite('teacher')/str(96*s)/'scenes.u8',dtype=np.uint8).reshape(-1,64*s,96*s)
    result=dict(source=sha(path),frozen=sha(ROOT/'frozen.json'),groups={})
    subsets={k:q for k,q in groups(rr).items() if k in ('all','held','seen') or k.startswith('pair/') or k.startswith('action/')}
    all_values={}
    for k in STAGES:
        values=test(k,s,ref,points,rr)
        all_values[k]=values
        metrics=result['groups'][k]={g:stats(values,index) for g,index in subsets.items()}
        print(s,k)
        for name in ('held','pair/robot/riding'):
            a=metrics[name]
            print(name,*(f'{a[f]:.3f}' for f in ('ordered_collapse','ordered_pair_pck2','local_pair_pck2','both_evidence',
                    'boss_evidence','both_center_ink','boss_center_ink','hand_changed_r2','endpoint_changed_r2','ink_difference')))
    # Show gains and losses on the same captions, including recovered cases.
    changes=result['pairs']={}
    for a,b in [('teacher','quantized'),('quantized','balanced'),('teacher','balanced'),('teacher','additive')]:
        entries=changes[a+'-'+b]={}
        for g,index in subsets.items():
            row=entries[g]={}
            for key in ('controlled_contact','controlled_occlusion','both_evidence','boss_evidence','both_center_ink','local_contact','ordered_pair_pck2','local_pair_pck2'):
                u=all_values[a][key][index];v=all_values[b][key][index]
                good=np.isfinite(u)&np.isfinite(v)
                if not good.any():continue
                row[key]=dict(n=int(good.sum()),gain=int(((v>u)&good).sum()),lost=int(((u>v)&good).sum()))
    save(ROOT/f'contrasts-{s}.json',result)
if __name__=='__main__':
    for s in [2,1]:run(s)
