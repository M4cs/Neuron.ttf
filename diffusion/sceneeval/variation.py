"""Matched style diagnostics from the same frozen visual readers."""
from compare import *
from predict import infer
def mode_iou(role,i,j,k):
    a=role[i]==k;b=role[j]==k
    return 1-(a&b).sum((1,2))/np.maximum(1,(a|b).sum((1,2)))
def groups_for_style(rr):
    ix=np.arange(len(rr)).reshape(12,3,10)
    worlds=[];digits=[];same=[]
    for c,q in enumerate(ix):
        assert all(rr[i]['prompt']==rr[q[0,0]]['prompt'] for i in q.flat)
        for d in range(10):
            assert len(set(rr[i]['latentRow'] for i in q[:,d]))==1
            assert [rr[i]['tape'] for i in q[:,d]]==[d,d+10,d+20]
            u,v=np.triu_indices(3,1)
            worlds.extend(zip(q[u,d],q[v,d]))
        for j in range(3):
            assert len(set(rr[i]['worldRow'] for i in q[j]))==1
            u,v=np.triu_indices(10,1)
            for i,k in zip(q[j,u],q[j,v]):
                digits.append((i,k))
                if rr[i]['design']==rr[k]['design'] and rr[i]['facing']==rr[k]['facing']:same.append((i,k))
    return dict(same_actor_new_world=np.array(worlds),new_digit_same_world=np.array(digits),same_design_new_digit=np.array(same))
def style(s):
    d=suite('style')/str(s*96);rr=rows(d/'rows.jsonl')
    fields=np.fromfile(d/'scenes.u8',dtype=np.uint8).reshape(-1,64*s,96*s)
    pred=infer(s,fields)
    a,b,c=pred['masks'];role=ROLES[np.where(b==c,b,a)]
    directory=ROOT/'panels/style'
    q=table(directory/f'predicted-{s}.csv')
    points=coords(q,['eye','hip','nearGrip','farGrip','nearFoot','farFoot','neck','nearElbow','farElbow'])
    delta=points-points[:,1:2]
    expected=np.array([r['heldAction'] for r in rr]);idx=np.arange(len(rr))
    choices=groups_for_style(rr);cases={}
    for name,pairs in choices.items():
        i,j=pairs.T
        values={
            'pixel_change':(fields[i]!=fields[j]).mean((1,2)),
            'design_change':np.array([rr[a]['design']!=rr[b]['design'] for a,b in pairs]),
            'paint_change':np.array([rr[a]['bodyPaint']!=rr[b]['bodyPaint'] for a,b in pairs]),
            'actor_distance':mode_iou(role,i,j,1),
            'gear_distance':mode_iou(role,i,j,2),
            'hip_shift':np.linalg.norm(points[i,1]-points[j,1],axis=1),
            'relative_limb_shift':np.linalg.norm(delta[i,2:]-delta[j,2:],axis=2).mean(1),
            'relative_wrist_shift':np.linalg.norm(delta[i,2:4]-delta[j,2:4],axis=2).mean(1),
            'relative_neck_shift':np.linalg.norm(delta[i,6]-delta[j,6],axis=1),
            'view_stable':np.array([q[a]['read_view']==q[b]['read_view'] for a,b in pairs]),
            'contact_stable':np.array([q[a]['controlled_contact']==q[b]['controlled_contact'] for a,b in pairs])}
        tests={'all':i>=0,'held':expected[i],'seen':~expected[i]}
        tests.update({'prompt/'+rr[30*c]['prompt']:i//30==c for c in range(12)})
        cases[name]={k:stats(values,index) for k,index in tests.items()}
    save(ROOT/f'style-{s}.json',dict(cases=cases,selection=sha(d/'rows.jsonl'),frozen=sha(ROOT/'frozen.json')))
    for k,r in cases.items():print(s,k,r['all'])
def marker(s):
    # In the original brush, robots use a bright orange point at the
    # center of each gripper. This is a detail-preservation test only.
    d=suite('teacher')
    p=rows(d/'plan.jsonl');q=rows(d/'192/rows.jsonl')
    is_robot=np.array([r['actor']=='robot' for r in q])
    ref=np.array([[r['anchors'][k] for k in ['nearGrip','farGrip']] for r in p])
    tests={k:is_robot&np.array([r['action']==k for r in q]) for k in PLAN['actions']}
    def counts(pix,points):
        matches=around(pix==6,points,s,0)
        broad=around(pix==6,points,s,1)
        return dict(paired_orange=matches.any((2,3)).all(1),paired_radius1=broad.any((2,3)).all(1),
           near_orange=matches[:,0].any((1,2)),far_orange=matches[:,1].any((1,2)),
           coverage=matches.mean((1,2,3)))
    _,(pix,_,_,loc)=arrays(s,'calibration')
    reference=stats(counts(pix,loc[:,2:4]),np.asarray([r['actor']=='robot' for r in records('calibration')]))
    report=dict(calibration=reference,stages={})
    for key in STAGES:
        pix=np.fromfile(suite(key)/str(96*s)/'scenes.u8',dtype=np.uint8).reshape(-1,64*s,96*s)
        info=counts(pix,ref)
        report['stages'][key]={k:stats(info,index) for k,index in tests.items()}
    save(ROOT/f'marker-{s}.json',report)
    print(s,'marker',reference,[(k,q['riding']['paired_orange'],q['riding']['paired_radius1']) for k,q in report['stages'].items()])
if __name__=='__main__':
    for s in [2,1]:
        style(s);marker(s)
