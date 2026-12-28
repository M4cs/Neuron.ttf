"""CPU-only annotation, held identity, silhouette and visible contact probes."""
import sys,os,json,hashlib
from collections import Counter,defaultdict
from pathlib import Path
sys.dont_write_bytecode=True
for k in ('OPENBLAS','MKL','NUMEXPR','OMP'):os.environ[k+'_NUM_THREADS']='1'
import numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import varfur as f
import varbodies as vb
from varbodies.field import load as faces
import varmotion.contacts as motion
import varmotor.contacts as motor
def results():
    folder=HERE/('pending' if '--preview' in sys.argv else 'out2x')
    d=f.load(path=folder,verify=True)
    assert (not d.manifest['border'] and d.manifest['unique']==4900)
    assert d.manifest['selection']==json.loads((HERE/'freeze.json').read_bytes())['selection']
    assert np.array_equal(f.PALETTE,vb.PALETTE)
    train=set();test=set()
    split=Counter()
    silhouette=defaultdict(set)
    failures=defaultdict(list);passcount=Counter()
    markers=defaultdict(list)
    remap={k:np.array([k.IDS.get(name,127) for name in f.PARTS],'u1') for k in (motion,motor)}
    class_ids=np.array([role==1 for role in f.ROLES])
    for row in d.rows:
        i=row['id'];a=row['action'];who=row['design'];j=row['gesture']
        x,y=row['face'];assert x%2==0 and y%2==0 and row['neck']==[x,y+9]
        split[row['split']]+=1
        if '--preview' not in sys.argv:assert f.controls(row)==row
        src=(who,a,j)
        (train if row['split']=='train' else test).add(src)
        key='/'.join(map(str,src+(row['color'],)))
        p,q=d.backParts[i],d.frontParts[i]
        body=class_ids[p]|class_ids[q]
        if row['color']==f.COLORS[0]:silhouette[(a,who)].add(hashlib.sha256(body.tobytes()).hexdigest())
        mode=motor if a in ('driving','riding') else motion
        seg=np.where(q>0,q,p)
        tests=mode.contact(remap[mode][seg],row)
        tests.pop('collar',None)
        if a=='sleeping':
            for k in ['cover','nearFoot','farFoot']:tests.pop(k,None)
        for k,b in tests.items():
            if b:passcount[a+'/'+k]+=1
            else:failures[a+'/'+k].append(key)
        rect=np.s_[2*y+12:2*y+22,2*x-7:2*x+8]
        if not np.any(body[rect]):failures['neck'].append(key)
        if row['color']==f.COLORS[0]:markers[a].append((key,x,y,p,q,row))
    assert not train&test and len(train)==360 and len(test)==130
    assert dict(split)==f.PLAN['counts']
    assert len(silhouette)==70
    out=dict(selection=d.manifest['selection'],splits=split,unique=d.manifest['unique'],geometryGroups=len(train)+len(test),
             silhouettePerDesignAction=Counter(len(v) for v in silhouette.values()),counts=passcount,problems=failures)
    print('Visible contact issues',dict(failures),'silhouette counts',out['silhouettePerDesignAction'],flush=True)
    if '--heads' in sys.argv:
        _,field=faces();seen=Counter();total=Counter();miss=defaultdict(list);area=defaultdict(list)
        for noun in vb.FACES:
            pid=vb.FACE_IDS[noun]
            logits=field(pid);cache={}
            for action,group in markers.items():
                for key,x,y,p,q,row in group:
                    if (x,y) not in cache:cache[x,y]=vb.place(logits,noun,x,y).argmax(-1)!=16
                    head=cache[x,y]
                    occ=q>0
                    area[action].append(float(1-(head&occ).sum()/head.sum()))
                    if head[0].any() or head[-1].any() or head[:,0].any() or head[:,-1].any():miss['bounds'].append((noun,key))
                    geom=vb.anchors(noun,x,y)
                    for eye in ['leftEye','rightEye']:
                        u,v=geom[eye]
                        if q[round(2*v+.5),round(2*u+.5)]!=0:miss['eye'].append((noun,key))
                    throat=np.s_[2*y+12:2*y+22,2*x-7:2*x+8]
                    if not (head[throat]&(class_ids[p[throat]]|class_ids[q[throat]])).any():miss['gap'].append((noun,key))
                    if action not in ('driving','riding','cycling'):continue
                    mode=motion if action=='cycling' else motor
                    seg=np.where(occ,q,np.where(head,0,p))
                    for k,b in mode.contact(remap[mode][seg],row).items():
                        if k not in ('farGrip','nearGrip','nearBar','farBar','nearPedal','farPedal','door','footpeg'):continue
                        name=action+'/'+k;total[name]+=1;seen[name]+=int(b)
                        if not b:miss[name].append((noun,key))
        out['projected']=dict(representativeColor=f.COLORS[0],actors=list(vb.FACES),tests=sum(map(len,area.values())),passed=seen,total=total,
            visible={k:dict(min=round(min(v),6),mean=round(float(np.mean(v)),6)) for k,v in area.items()},
            problems={k:dict(count=len(v),examples=v[:8]) for k,v in miss.items()})
        print('Projected',out['projected']['tests'],'problems',out['projected']['problems'],flush=True)
    if '--preview' not in sys.argv:
        assert not out['problems']
        if 'projected' in out:assert not out['projected']['problems']
    return out
if __name__=='__main__':
    res=results()
    if '--preview' not in sys.argv:
        data=(json.dumps(res,indent=2,sort_keys=True)+'\n').encode()
        if '--check' in sys.argv:assert (HERE/'audit.json').read_bytes()==data
        else:(HERE/'audit.json').write_bytes(data)
