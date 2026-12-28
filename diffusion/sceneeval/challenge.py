"""Report both geometry methods without retroactively replacing the baseline."""
from calibrate import quality
from score import *
from stress import locate

def geometry_check(s,mask,points,action):
    d=geometry(s,mask,points,action)
    # Inspect the front edge of the dock directly under the pelvis. In the
    # clean drawing the seated figure occludes that edge.
    pos=points[:,[1]].copy();pos[:,:,1]+=2
    dock=local(ROLES[mask]==1,pos,s)[:,0]
    d['occlusion']=np.where(action=='fishing',dock&d['occlusion'],d['occlusion'])
    d['physical']=d['contact']&d['occlusion']&d['posture']&d['gear_endpoints']
    return d

def diagnostics(s,pred,action,prefix,fn):
    all_metrics={};keys=[]
    geo=[fn(s,m,p,action) for m,p in zip(pred['masks'],pred['points'])]
    for name in geo[0]:
        values=np.stack([g[name] for g in geo])
        all_metrics[prefix+name]=values.sum(0)>=2
        all_metrics[prefix+name+'_agreement']=values.min(0)==values.max(0)
    return all_metrics

def extra(s,pix,action):
    return diagnostics(s,locate(s,pix),action,'controlled_',geometry_check)

def run(s):
    info=read(ROOT/'challenge.json');spec=info['scales'][str(s)]
    path=ROOT/f'challenge-{s}.u8'
    assert info['calibration']==ids('calibration').tolist() and spec['sha256']==sha(path)
    mini=np.memmap(path,mode='r',dtype='u1',shape=tuple(spec['shape']))
    base=controlled(s,'calibration')
    images=np.concatenate([base,mini],1).reshape(-1,64*s,96*s)
    conditions=CLASS+info['order']
    status=np.tile(conditions,len(mini))
    rr=[r for r in records('calibration') for k in conditions]
    action=np.asarray([r['action'] for r in rr])
    first=infer(s,images);second=locate(s,images)
    _,(_,ref,_,points)=arrays(s,'calibration',VOCAB)
    clean_indices=np.flatnonzero(status=='clean')
    def clean(v):
        # quality() takes the first of every four entries.
        return np.repeat(v[:,clean_indices],4,axis=1)
    quality_report=quality(ref,points,{k:clean(v) for k,v in second.items()})
    assert all(v.all() for v in geometry_check(s,ref,points,action[clean_indices]).values())
    metrics={}
    for prefix,pred,fn in [('initial_',first,geometry),('control_masks_',second,geometry),('control_rule_',first,geometry_check),('controlled_',second,geometry_check)]:
        metrics.update(diagnostics(s,pred,action,prefix,fn))
    faults=first['faults'].mean(0).argmax(-1)
    for i,k in enumerate(CLASS):metrics['as_'+k]=faults==i
    groups={k:{t:tabulate(list(metrics),metrics,((action==k)|(k=='all'))&(status==t)) for t in conditions} for k in ['all',*PLAN['actions']]}
    out=dict(order=conditions,n=len(mini),source=sha(ROOT/'challenge.json'),labels=sha(ROOT/'labels.json'),quality=quality_report,groups=groups)
    save(ROOT/f'sensitivity-{s}.json',out)
    write_csv(ROOT/f'sensitivity-{s}.csv',rr,dict(treatment=status,**metrics))
    for k,v in groups['all'].items():
        print(s,k,*(f'{v[item]:.3f}' for item in ['initial_contact','controlled_contact','initial_occlusion','control_masks_occlusion','control_rule_occlusion','controlled_occlusion','as_clean']))
if __name__=='__main__':
    for s in (2,1):run(s)
