"""Predeclared pose/recognition/geometry and fixed-view diversity checks."""
from study import *
import itertools,csv
from readers import measured_geometry
PERM=[1,0,2,3,4,5,7,8,6]
INVERSE=np.argsort(PERM)
STATS=['actor','design','color','action','pose','contact','unanimous','arm_visible','proximity','arm_pck2','arm_mae',
       'key_span','key_span_mae','steer_sign','steer_match','behind_door','wheel','key_position','wing_root','held_out_eye',
       'support','all_correct','selective_error']
def candidates(s,path,ordered,p,meta):
    with np.load(path) as f:
        pred=[{k:f[k][i] for k in ['kp','confidence','prob','coverage','gaps','fault']} for i in range(3)]
        masks=f['mask'];inv=f['restore']
    # Probe positions are ordered eye,hip,grips,feet,neck,objects.
    keypoints=np.stack([r['kp'][inv] for r in pred])
    kp=np.median(keypoints,axis=0)[:,PERM].astype(int)
    target=[r['tags'] for r in ordered]
    actor=np.asarray([q['actor'] for q in target])
    action=np.asarray([q['action'] for q in target])
    eye=np.asarray([q['design'] for q in target])
    controls={'action':action,'facing':np.repeat('left',len(action))}
    points={}
    def put(k,v):points[k]=v
    probs=np.stack([r['prob'][inv] for r in pred]); start=0
    certainty=[]
    for k in ['actor','color','design','pose','action','paint']:
        vocab=read(EV/f'run-{s}-3191.json')['vocab'][k]
        value=probs[:,:,start:start+len(vocab)].mean(0);start+=len(vocab)
        label=np.array(vocab)[value.argmax(1)]
        if k!='paint':
            put(k,label==np.array([q[k] for q in target]))
            put(k+'_pred',label)
            if k in ('actor','action'):certainty.append(value.max(1))
    geo=[]
    for r in pred:
        data={k:v[inv] for k,v in r.items()};data['singleton']=np.zeros(len(inv))
        geo.append(measured_geometry(data,controls))
    majority=lambda k:np.stack([g[k] for g in geo]).mean(0)>.5
    put('contact',majority('contact'))
    put('unanimous',np.stack([g['contact'] for g in geo]).all(0))
    put('arm_visible',majority('landmark_visible'))
    put('proximity',majority('gear_proximity'))
    put('behind_door',np.where(action=='driving',majority('body_behind_door'),np.nan))
    put('wheel',np.where(action=='driving',majority('straddle_wheel'),np.nan))
    put('key_position',np.where(action=='playing keys',majority('key_positions'),np.nan))
    put('wing_root',np.where(action=='flying',majority('contact'),np.nan))
    put('held_out_eye',np.max(np.abs(kp[:,1]-p[:,1]),1)<=2)
    wrist_distance=np.abs(kp[:,2:4]-p[:,2:4])
    put('arm_pck2',wrist_distance.max((1,2))<=2)
    put('arm_mae',np.linalg.norm(wrist_distance,axis=2).mean(1))
    span=np.abs(np.median(np.abs(keypoints[:,:,2,0]-keypoints[:,:,3,0]),axis=0)-np.array([q['keySpan'] for q in target]))
    steering=np.array([q['steering'] for q in target])
    direction=np.median(keypoints[:,:,2,1]-keypoints[:,:,3,1],axis=0)/2
    put('key_span',np.where(action=='playing keys',span<=2,np.nan))
    put('key_span_mae',np.where(action=='playing keys',span,np.nan))
    put('steer_sign',np.where(action=='driving',np.sign(direction)==np.sign(steering),np.nan))
    put('steer_match',np.where(action=='driving',np.abs(direction-steering)<=1,np.nan))
    put('support',np.array([tuple((v[2:4]-v[0]).ravel()) in meta['hands'][a] for v,a in zip(p,action)]))
    put('all_correct',points['actor']&points['action']&points['contact']&points['arm_pck2'])
    # Selectivity is diagnostic only and never selects generation inputs.
    confidence=np.stack([r['confidence'][inv] for r in pred]).mean(0)
    slots=np.where((action=='flying')[:,None],confidence[:,7:8],confidence[:,2:4]).min(1)
    put('trust',np.minimum(np.stack(certainty).min(0),slots))
    put('selective_error',~points['all_correct'])
    return points,kp,masks,inv

def spread(q,p,masks,ids):
    # Use the same absolute hip/camera for all variants. Exact unique integer
    # coordinates may differ by one unit, so also report physical distances.
    group=masks[ids]
    def distance(mask):
        u,v=np.triu_indices(len(mask),1)
        intersection=(mask[u]&mask[v]).sum((1,2));union=(mask[u]|mask[v]).sum((1,2))
        return float(np.mean(1-intersection/np.maximum(1,union)))
    result={'actor_distance':distance(group==1),'gear_distance':distance(group==2)}
    for name,a in [('plan',p),('recovered',q)]:
        u,v=np.triu_indices(len(q),1)
        # Absolute positions measure visible movement with a fixed camera.
        for key,parts in [('hands',[2,3]),('body',LIMBS),('figure',DYNAMIC)]:
            b=a[:,parts]
            stats=np.linalg.norm(b[u]-b[v],axis=2).mean(1)
            result[f'{name}_{key}_states']=len(np.unique(b,axis=0))
            result[f'{name}_{key}_distance']=float(stats.mean())
            if key=='hands':
                result[f'{name}_{key}_apart2']=float((stats>=2).mean())
                result[f'{name}_{key}_apart3']=float((stats>=3).mean())
    return result

def group_summary(points,spread_rows,ix):
    d=dict(n=len(ix))
    for k in STATS:
        v=points[k][ix]
        finite=v[np.isfinite(v)]
        if len(finite):
            d[k]=float(finite.mean())
            if len(finite)!=len(ix):d[k+'_n']=len(finite)
    d['spread']={k:float(np.mean([v[k] for v in spread_rows])) for k in spread_rows[0]}
    ordering=ix[np.argsort(-points['trust'][ix],kind='stable')]
    d['selection']={str(k):dict(n=int(np.ceil(k*len(ix)/100)),
        error=float(points['selective_error'][ordering[:int(np.ceil(k*len(ix)/100))]].mean())) for k in [100,90,75,50]}
    return d

def measure(s):
    original=rows(ROOT/'plans.jsonl');ordered=[r for r in original for _ in range(2)]
    p=np.load(ROOT/'poses.npz')['positions'].repeat(2,axis=0)
    controls,t,_,_=only_train()
    hands={}
    for a in VOC['action']:
        q=t[column(controls,'action')==a]
        hands[a]=set(tuple(r.ravel()) for r in q[:,2:4]-q[:,:1])
    path=ROOT/f'predictions-{s}.npz'
    assert sha(path)==read(ROOT/'predictions.json')['measures'][str(s)]['sha256']
    points,kp,masks,inv=candidates(s,path,ordered,p,dict(hands=hands))
    versions=read(ROOT/'plans.json')['order']
    result={};detail=[]
    matrix=np.arange(len(ordered)).reshape(len(versions),12,3,10,2)
    for j,variant in enumerate(versions):
        out=result[variant]={}
        for v,tape in enumerate(['fixed','varied']):
            grouped=out[tape]={}
            indices=matrix[j,:,:,:,v]
            stats=[spread(kp[ix],p[ix],masks,inv[ix]) for ix in indices.reshape(-1,10)]
            sets={'held':np.arange(18),'seen':np.arange(18,36)}
            sets.update({str(i):np.arange(3*i,3*i+3) for i in range(12)})
            sets.update({'design_'+str(i):[i] for i in range(36)})
            for key,m in sets.items():
                ix=indices.reshape(-1,10)[m].reshape(-1)
                grouped[key]=group_summary(points,[stats[h] for h in m],ix)
            for i in indices.ravel():
                r=ordered[i]
                d=dict(version=variant,tape=tape,case=r['case'],design=r['tags']['design'],seed=r['digit'])
                for k,val in points.items():d[k]=str(val[i]) if val.dtype.kind in 'US' else round(float(val[i]),6) if np.isfinite(val[i]) else ''
                detail.append(d)
        q=out['fixed']['held'];h=q['spread']
        print(s,variant,'held',*(f'{k}={q[k]:.3f}' for k in ['actor','contact','arm_pck2','key_span','steer_sign','support']),
              'wrist motion / actor contrast / all states',*(f'{h[k]:.3f}' for k in ['recovered_hands_distance','actor_distance','recovered_body_states']))
    with open(ROOT/f'scores-{s}.csv','w',encoding='utf8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=detail[0])
        writer.writeheader();writer.writerows(detail)
    save(ROOT/f'results-{s}.json',result)
    return result
if __name__=='__main__':
    for s in (2,1):measure(s)
