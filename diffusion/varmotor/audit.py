"""Verify both visible planes, physical contacts and projected face coverage."""
from pathlib import Path
import hashlib,json,sys
from collections import Counter,defaultdict
import numpy as np
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import varmotor as vm
from varmotor.contacts import contact

def save(name,result):
    data=json.dumps(result,indent=2)+'\n'
    if '--check' in sys.argv:assert (ROOT/name).read_text(encoding='utf8')==data,name
    else:(ROOT/name).write_text(data,encoding='utf8',newline='\n')

def source(d):
    total=Counter();bad=Counter();negative=Counter();poses=defaultdict(set)
    center=[]
    masks=set();front=set();back=set();all_geometry=defaultdict(list)
    for row in d.rows:
        i=row['id'];tag=row['action']
        assert row==vm.controls(row)
        assert row['split']==vm.split_for(row['design'],row['gesture'])
        assert row['radius']==11
        x,y=row['face'];assert row['neck']==[x,y+9]
        a,b,c,e=tuple(layer[i] for layer in (d.back,d.front,d.backParts,d.frontParts))
        assert np.array_equal(a==16,c==0) and np.array_equal(b==16,e==0)
        assert np.array_equal(vm.ROLES[c]==0,c==0) and np.array_equal(vm.ROLES[e]==0,e==0)
        p=np.where(e!=0,e,c)
        tests=contact(p,row)
        if not tests['collar']:center.append(i)
        assert np.any(p==vm.PARTS['collar'])
        for k,v in tests.items():
            total[tag+' '+k]+=1
            if not v:bad[tag+' '+k]+=1
        signature=hashlib.sha256(c.tobytes()+e.tobytes()).hexdigest()
        masks.add(signature);front.add(hashlib.sha256(b.tobytes()).hexdigest());back.add(hashlib.sha256(a.tobytes()).hexdigest())
        coords=tuple(tuple(row['anchors'][k]) for k in ('face','neck','hip','nearGrip','farGrip','nearKnee','farKnee','nearFoot','farFoot'))
        poses[tag].add(coords)
        all_geometry[tag,row['design'],row['gesture']].append((signature,row['anchors']))
        if row['color']!=vm.COLORS[0]:continue
        orient=vm.controls({**row,'facing':'right'})
        rev=vm.render(orient,parts=True)
        for expected,got in zip((a,b,c,e),rev[:4]):assert np.array_equal(expected[:,::-1],got)
        assert contact(p[:,::-1],orient)==tests
        assert rev[4]=={k:[95-x,y] for k,(x,y) in row['anchors'].items()}
        variant=[('nearGrip',['nearGrip']),('farGrip',['farGrip']),('frontWheel',['frontTire']),('rearWheel',['rearTire'])]
        if tag=='riding':variant+=[('footpeg',['footpeg']),('saddle',['seat'])]
        if tag=='driving':variant+=[('door',['door']),('wheelHub',['controls'])]
        for k,names in variant:
            intervention=p.copy()
            intervention[np.isin(p,[vm.PARTS[name] for name in names])]=0
            assert not contact(intervention,row)[k],(row,k)
            negative[tag+' '+k]+=1
    for key,v in all_geometry.items():
        assert len(v)==6 and all(t==v[0] for t in v[1:]),key
    assert all(len(h)>=8 for h in poses.values())
    assert all(name.endswith(' collar') for name in bad),bad
    assert dict(Counter(r['split'] for r in d.rows))==vm.PLAN['counts']
    for split in ('test_pose','test_design','test_both'):
        row=next(r for r in d.rows if r['split']==split)
        try:vm.render_train(row)
        except ValueError:continue
        raise AssertionError(row)
    out=dict(selection=d.manifest['selection'],hashes=d.manifest['hashes'],rowCounts=vm.PLAN['counts'],
        distinctColors=d.manifest['unique'],distinctBack=len(back),distinctFront=len(front),distinctMasks=len(masks),
        canonical={k:len(v) for k,v in poses.items()},mirrorChecks=len(all_geometry),centralCollarMisses=center,visibleLabels=total,
        negativeRemovals=negative,issues=bad)
    print('Geometries',len(masks),'positive checks',sum(total.values()),'negative checks',sum(negative.values()))
    save('audit.json',out)

def projected(d):
    import varbodies as vb
    from varbodies.field import load
    for basename,h in vb.PLAN['notices'].items():assert hashlib.sha256((ROOT/'notices'/basename).read_bytes()).hexdigest()==h
    assert np.array_equal(vb.PALETTE,vm.PALETTE)
    _,net=load()
    rows=[r for r in d.rows if r['color']==vm.COLORS[0]]
    assert len(rows)==64
    stats=defaultdict(list);problems=Counter();positives=Counter()
    for noun in vb.FACES:
        field=net(vb.FACE_IDS[noun])
        cache={}
        for row in rows:
            i=row['id'];x,y=row['face'];r=row['radius'];action=row['action']
            if (x,y) not in cache:
                observed=vb.place(field,noun,x,y,radius=r,facing='left',scale=2)
                assert np.max(abs(observed.sum(-1)-1))<.00002
                cache[x,y]=observed.argmax(-1)!=16
            head=cache[x,y]
            true=vb.anchors(noun,x,y,radius=r,facing='left')
            assert true['neck']==row['neck'] and true['face']==row['face']
            top=d.frontParts[i];bottom=d.backParts[i]
            occ=(top>0)
            visible=head&~occ
            free=float(visible.sum()/head.sum())
            stats[action].append(free)
            if head[0].any() or head[-1].any() or head[:,0].any() or head[:,-1].any():problems['headBounds '+action]+=1
            for k in ['leftEye','rightEye']:
                u,v=true[k];sx=int(round(2*u+.5));sy=int(round(2*v+.5))
                if action=='sleeping':
                    if top[sy,sx]!=vm.PARTS['gear']:problems['uncovered sleeping eye '+noun]+=1
                elif top[sy,sx]!=0:problems['covered eye '+action]+=1
            neck=np.s_[2*(y+8):2*(y+11),2*x-4:2*x+6]
            if not (head[neck]&((top[neck]>0)|(bottom[neck]>0))).any():problems['neck gap '+noun]+=1
            if not (head&occ).any():problems['no projected overlap '+action]+=1
            seg=np.where(occ,top,np.where(head,0,bottom))
            tests=contact(seg,row)
            for label,success in tests.items():
                if success:positives[action+' '+label]+=1
                else:problems['contact '+action+' '+label]+=1
    vis={a:dict(n=len(vals),minimum=round(min(vals),6),mean=round(float(np.mean(vals)),6)) for a,vals in stats.items()}
    result=dict(model=vb.PLAN['model'],source=vm.FREEZE['selection'],actors=list(vb.FACES),projectedGeometry=len(rows)*len(vb.FACES),
        colorEquivalentRows=len(d.rows)*len(vb.FACES),positiveTests=positives,frontPlaneUncoveredShare=vis,issues=problems)
    print('Head projections',result['projectedGeometry'],'visible',vis,'issues',problems)
    assert all(name.endswith(' collar') for name in problems),problems
    save('projections.json',result)

if __name__=='__main__':
    dataset=vm.load(verify=True)
    source(dataset)
    if '--heads' in sys.argv:projected(dataset)
