"""Join sealed visual detections to plan labels and reference windows after inference."""
from readout import *
from test_controls import assigned
from collections import Counter
def rate(seq):
    v=list(seq)
    return round(float(np.mean(v)),6) if v else None
def dist(x,y):return round(float(np.linalg.norm(np.subtract(x,y))),4)
def transitions(x,roi):
    result=np.zeros_like(roi,bool)
    result[:,:-1]|=(x[:,:-1]!=x[:,1:])&roi[:,:-1]&roi[:,1:]
    result[:-1]|=(x[:-1]!=x[1:])&roi[:-1]&roi[1:]
    return result
def f1(a,b):
    na,nb=int(a.sum()),int(b.sum())
    if not na or not nb:return float(na==nb)
    u=(a&ni.maximum_filter(b,3)).sum()/na;v=(b&ni.maximum_filter(a,3)).sum()/nb
    return round(float(2*u*v/(u+v)),6) if u+v else 0.
def window(anchor,rx,ry):
    x,y=center(anchor)
    z=np.zeros((128,192),bool)
    z[max(0,y-ry):y+ry+1,max(0,x-rx):x+rx+1]=True
    return z
def measures(frame,seg,reference):
    ink,parts,a=reference
    # Restrict comparison to source-visible pixels. Nothing outside the
    # foreground is scored as a fidelity error, even if it belongs to a wheel.
    regions=dict(foreground=parts!=0,grips=window(a['handlebar'],23,14),
        nearHand=window(a['nearGrip'],10,8),farHand=window(a['farGrip'],10,8),
        frontWheel=window(a['frontAxle'],26,26),rearWheel=window(a['rearAxle'],26,26),
        face=window(a['face'],22,18))
    out={}
    for k,mask in regions.items():
        region=mask&(parts!=0)
        if not region.any():raise ValueError(k)
        out[k]=dict(
            visible=int(region.sum()),
            pigment=float(np.mean(ink[region]==frame[region])),
            edgeF1=f1(transitions(ink,region),transitions(frame,region)))
    # A second, local segmentation score is only used for the existing detections.
    y,_=supervision(parts,a)
    for k,cls,region in [('handMask',1,regions['grips']),('gripMask',2,regions['grips']),
                           ('tireMask',3,regions['frontWheel']|regions['rearWheel'])]:
        u=(seg==cls)&region;v=(y==cls)&region
        out[k]=dict(tolerantF1=f1(u,v),maskIoU=float((u&v).sum()/max(1,(u|v).sum())))
    return out
def aggregate(rows):
    return {k:{f:rate(r[k][f] for r in rows) for f in x} for k,x in rows[0].items()}
def locate(pred,anchors,t):
    a=assigned(pred,anchors,t)
    a['bothLocated']=all(a.values())
    accepted=[p for p in pred['peaks'] if p['score']>=t['grip']['threshold']]
    for side in ['near','far']:
        d=[dist((p['x'],p['y']),center(anchors[side+'Grip'])) for p in accepted]
        a[side+'CenterErrorPx']=min(d) if d else None
    for i,side in enumerate(['front','rear']):
        w=pred['wheels'][i]
        a[side+'RingCenterErrorPx']=dist((w['x'],w['y']),center(anchors[side+'Axle']))
    return a
def summarize(rows):
    return dict(total=len(rows),numBothGrips=sum(r['bothGrips'] for r in rows),numBothWheels=sum(r['bothWheels'] for r in rows),
         robotCorrect=sum(r['correctRobot'] for r in rows),bikeCorrect=sum(r['correctBike'] for r in rows),
         pairCorrect=sum(r['correctRobot'] and r['correctBike'] for r in rows),
         bothGripsLocated=sum(r['locations']['bothLocated'] for r in rows),
         gripCenterPxMean=rate(v for r in rows for v in [r['locations']['nearCenterErrorPx'],r['locations']['farCenterErrorPx']] if v is not None))
def run(key):
    image,info=load_frames(key)
    out=ROOT/key
    ctx=get(out/'image-only.json')
    assert ctx['source']==info['sourceHashes']['ttf']
    assert ctx['probe']==fingerprint(FIT/'calibration.json')
    p=LAT/'detail'/(info['directory']+'-source')/'plan.json'
    assert fingerprint(p)==info['sourceHashes']['sourcePlan']
    t=settings()
    with np.load(out/'segments.npz') as archive:segs=archive['ids']
    source=get(p)
    actors=source['people']
    c=info['prompts']['robot']['controls']
    rows=[actors[r['actorRow']] for r in c]
    assert all(r['kind']=='varcast' and r['actor']=='robot' and r['view']=='profile' and r['action']=='riding' for r in rows)
    assert all(200<=POSES[pose(r)]<216 for r in rows)
    ref=[render(r) for r in rows]
    vc.close()
    # A target may be repeated across two controlled worlds. Do not use the
    # repeated cases as independent evidence of visual recognition.
    seen=set();distinct=[];scored=[]
    with np.load(VAR/key/'robot.npz') as f:worlds=f['counterfactual']
    obs=np.stack([np.where(x[0]==16,w,x[0]) for w,x in zip(worlds,ref)])
    source_predictions=Probe().infer(obs)
    for i,(frame,r,pred,s) in enumerate(zip(image,rows,ctx['predictions'],segs,strict=True)):
        assert i==pred['seed']
        robot,bike=r['robot'],r['bike']
        assert vc.split_for(robot,bike) in ['train','test_pair']
        ink,parts,a=ref[i]
        assert all(contact(parts,a).values())
        eligible=[(i+j)%len(rows) for j in range(1,len(rows)) if rows[(i+j)%len(rows)]['robot']!=robot and rows[(i+j)%len(rows)]['bike']!=bike]
        j=eligible[0]
        error={k:dist(np.multiply(value,2),np.multiply(a[k],2)) for k,value in r['anchors'].items() if k in a}
        sourcePred=visual(source_predictions,i,obs[i])
        sourceHit=decision(sourcePred,t)
        rec=dict(seed=i,actorRow=c[i]['actorRow'],poseIndex=POSES[pose(r)],robot=robot,bike=bike,split=vc.split_for(robot,bike),
            bothGrips=pred['bothGrips'],bothWheels=pred['bothWheels'],
            predictedRobot=pred['robot'],predictedBike=pred['bike'],correctRobot=robot==pred['robot'],correctBike=bike==pred['bike'],
            sourceRobotReadout=sourcePred['robot'],sourceBikeReadout=sourcePred['bike'],sourceBothGrips=sourceHit['bothGrips'],sourceBothWheels=sourceHit['bothWheels'],
            sourceAnchors=a,predictedPlanAnchors=r['anchors'],planErrorPx=error,locations=locate(pred,a,t),
            reference=measures(frame,s,ref[i]),wrongReferenceSeed=j,wrongReference=measures(frame,s,ref[j]))
        scored.append(rec)
        if c[i]['actorRow'] not in seen:distinct.append(rec);seen.add(c[i]['actorRow'])
    summary=dict(
        identity=ctx['source'],archive=ctx['archive'],imageReadout=fingerprint(out/'image-only.json'),plan=fingerprint(p),
        probe=ctx['probe'],visual=summarize(scored),firstPerActor=summarize(distinct),
        reference=aggregate([r['reference'] for r in scored]),mismatched=aggregate([r['wrongReference'] for r in scored]),
        regressionPxEuclideanMean={k:rate(r['planErrorPx'][k] for r in scored) for k in scored[0]['planErrorPx']},
        failedRecognition=[dict(seed=r['seed'],truth=[r['robot'],r['bike']],observed=[r['predictedRobot'],r['predictedBike']],sourceReadout=[r['sourceRobotReadout'],r['sourceBikeReadout']]) for r in scored if not r['correctRobot'] or not r['correctBike']])
    np.savez_compressed(out/'diagnostic-only.npz',reference=obs,parts=np.stack([x[1] for x in ref]))
    save(out/'details.json',scored)
    save(out/'summary.json',summary)
    print(json.dumps(summary,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('run',type=ident)
    run(p.parse_args().run)
