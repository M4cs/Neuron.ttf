"""Route matched ablations through unchanged frozen scoring code."""
from lock import *
import compare
import palm
from panel import evaluate
from suite import suite as original
from compare import test,stats,groups,table
import sys
from contextlib import contextmanager
from collections import Counter
NAMES=['focus-field','focus-vq','focus']
ROOTFILES=['actor','action','object','color','gesture','light','view','actor_light','gear_light','contact','controlled_contact','controlled_occlusion',
           'ordered_collapse','ordered_pair_pck2','local_pair_pck2','both_evidence','both_center_ink','boss_evidence','boss_center_ink','local_contact','paired_touch',
           'ink_difference','hand_changed_r2','endpoint_changed_r2']
def path(name):
    if name not in NAMES:return original(name)
    return LAT/'detail'/name/'panel-balanced'
def validate(name):
    base=path(name)
    checks=read(base/'checks.json')
    assert checks['high']==sha(base/'192/scenes.u8')
    assert checks['small']==sha(base/'96/scenes.u8')
    assert checks['selection']==sha(base/'192/rows.jsonl')==sha(base/'96/rows.jsonl')
    original_rows=rows(original('balanced')/'192/rows.jsonl')
    mine=rows(base/'192/rows.jsonl')
    def semantic(a):return {k:v for k,v in a.items() if k not in ('hash',)}
    assert len(original_rows)==len(mine)==1296
    assert [semantic(r) for r in mine]==[semantic(r) for r in original_rows]
    return base

@contextmanager
def paths():
    # Only adapt input paths for each snapshot. The same frozen test
    # functions, weights, thresholds, CSV schemas and outputs are reused.
    a,b=compare.suite,palm.suite
    try:
        compare.suite=palm.suite=path
        yield
    finally:
        compare.suite=a;palm.suite=b

def marker(name,s,points):
    pixels=np.fromfile(path(name)/str(96*s)/'scenes.u8',dtype=np.uint8).reshape(-1,64*s,96*s)
    return {'orange_center':compare.around(pixels==6,points[:,:2],s,0).any((2,3)).all(1),
            'orange_radius1':compare.around(pixels==6,points[:,:2],s,1).any((2,3)).all(1)}
def summarize(name,s,rr):
    plan=rows(original('teacher')/'plan.jsonl')
    points=np.array([[p['anchors'][f] for f in ['nearGrip','farGrip',PLAN['endpoints'][r['action']][0],'hip']] for p,r in zip(plan,rr)])
    ref=np.fromfile(original('teacher')/str(96*s)/'scenes.u8',dtype=np.uint8).reshape(-1,64*s,96*s)
    values=test(name,s,ref,points,rr)
    base=table(ROOT/f'panels/balanced/diagnostic-{s}.csv')
    prior={k:np.array([float(r[k]) if r[k] not in ('True','False') else float(r[k]=='True') for r in base]) for k in ROOTFILES}
    prior.update(marker('balanced',s,points));values.update(marker(name,s,points))
    subsets={k:q for k,q in groups(rr).items() if k in ('all','held','seen') or k.startswith('pair/') or k.startswith('action/')}
    result={}
    for key,subset in subsets.items():
        score=stats(values,subset);old=stats(prior,subset)
        adjustment={}
        for m in prior:
            if m.startswith('orange_') and not key.startswith('pair/robot/'):
                del score[m]
                continue
            if m not in score:continue
            u=prior[m][subset];v=values[m][subset]
            shared=np.isfinite(u)&np.isfinite(v)
            assert shared.sum()>0
            a=round(float((v[shared].astype(float)-u[shared].astype(float)).mean()),6)
            adjustment[m]=dict(n=int(shared.sum()),gain=int(((v>u)&shared).sum()),loss=int(((v<u)&shared).sum()),before=old[m],delta=a)
        result[key]=dict(score=score,vs_balanced=adjustment)
    save(ROOT/f'panels/{name}/deltas-{s}.json',result)
    print(s,name,'change from balanced')
    for key in ('all','held','seen','pair/robot/riding'):
        items=result[key];fields=['controlled_contact','controlled_occlusion','ordered_pair_pck2','both_evidence','boss_center_ink','hand_changed_r2']
        if key=='pair/robot/riding':fields+=['orange_center']
        print(key,*(f'{k}={items["score"][k]:.3f}({items["vs_balanced"][k]["delta"]:+.3f})' for k in fields),flush=True)
def run(name):
    assert name in NAMES
    base=validate(name)
    print('matched',name,flush=True)
    with paths():
        out=evaluate(base/'96',base/'192',name)
        rr=rows(base/'192/rows.jsonl')
        assert out['n']==out['valid']==len(rr)
        for s in [2,1]:
            palm.panel(name,s);summarize(name,s,rr)
if __name__=='__main__':
    for name in sys.argv[1:] or NAMES:run(name)
