"""Separate localization, foreground ownership and actual pixel change for anglers."""
from variants import path,original
from compare import stats,around
from score import local
from stress import locate
from record import *

def analyze(name,s,pix,teacher,points):
    predictions=locate(s,pix)
    tests={}
    for mode in ('predicted','planned'):
        values=[]
        for mask,p in zip(predictions['masks'],predictions['points']):
            if mode=='planned':p=points
            region=ROLES[mask]==1
            feet=local(region,p[:,[4,5]],s)
            sign=np.where((p[:,2,0]-p[:,3,0])<0,-1,1)
            thigh=p[:,1].copy();thigh[:,0]-=sign*2;thigh[:,1]+=3
            upper=local(region,thigh[:,None],s,2,'count')[:,0]>=3*s*s
            center=p[:,[1]].copy();center[:,:,1]+=2
            dock=local(region,center,s)[:,0]
            accepted=feet.all(1)&upper&dock
            values.append(dict(near=feet[:,0],far=feet[:,1],upper=upper,dock=dock,pass_check=accepted))
        for key in values[0]:tests[mode+'_'+key]=np.stack([q[key] for q in values]).sum(0)>=2
    marks=points[:,[4,5,1]].copy();marks[:,2,1]+=2
    for radius in (0,2):
        delta=around(teacher!=pix,marks,s,radius).mean((2,3))
        for i,key in enumerate(('near','far','dock')):
            tests[key+'_changed_'+str(radius)]=delta[:,i]
    tests['any_error_corrected']=~tests['predicted_pass_check']&tests['planned_pass_check']
    tests['persistent_failure']=~tests['predicted_pass_check']&~tests['planned_pass_check']
    return tests
def test(s):
    d=original('teacher')
    rr=rows(d/'192/rows.jsonl');plan=rows(d/'plan.jsonl')
    ix=np.flatnonzero([r['actor']=='toad' and r['action']=='fishing' for r in rr]);assert len(ix)==144
    points=np.array([[plan[j]['anchors'][k] for k in ['hip','hip','nearGrip','farGrip','nearFoot','farFoot']] for j in ix])
    def images(name):
        data=np.memmap(path(name)/str(s*96)/'scenes.u8',mode='r',dtype='u1',shape=(1296,s*64,s*96))
        return data[ix]
    ref=images('teacher')
    result={}
    for name in ['teacher','quantized','balanced','focus-vq','focus-field','focus']:
        q=analyze(name,s,images(name),ref,points)
        failed=~q['predicted_pass_check']
        expected=read(ROOT/f'panels/{name}/results.json')['groups'][str(s)]['pair/toad/fishing']['controlled_occlusion']
        assert abs(1-failed.mean()-expected)<1e-5,(name,failed.mean(),expected)
        result[name]=dict(all=stats(q,ix>=0),failed=stats(q,failed) if failed.any() else None,ids=ix[failed].tolist(),
            persistent=ix[q['persistent_failure']].tolist(),restored=ix[q['any_error_corrected']].tolist())
        print(s,name,int(failed.sum()),int(q['persistent_failure'].sum()),[(k,int((~v).sum())) for k,v in q.items() if k.startswith('predicted_')])
    save(ROOT/f'depth-{s}.json',result)
if __name__=='__main__':
    for s in (2,1):test(s)
