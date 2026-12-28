"""Held-pose, held-pair, corruption and knockout controls. No learning here."""
from visual import *
from collections import Counter

def assigned(result,anchors,t):
    return {side:hit_score(result,anchors[side+'Grip'])>=t['grip']['threshold'] for side in ['near','far']}
def total(rows,key):return int(sum(bool(r[key]) for r in rows))
def score(entries,probe,t):
    frames=np.stack([r['image'] for r in entries])
    v=probe.infer(frames)
    for i,r in enumerate(entries):
        result=visual(v,i,r['image'])
        pred=decision(result,t);locs=assigned(result,r['anchors'],t)
        row=dict(meta=r['meta'],robot=result['robot']==r['meta']['robot'],bike=result['bike']==r['meta']['bike'],
            pair=(result['robot'],result['bike'])==(r['meta']['robot'],r['meta']['bike']),
            **pred,nearLocated=locs['near'],farLocated=locs['far'],bothLocated=all(locs.values()),
            alteredLocated=locs[r['meta']['side']],visual=result,sourceLabel=r['check'])
        yield row

def run():
    TEST.mkdir(exist_ok=True)
    probe=Probe();cfg=settings();worlds=layer('world')
    rows,groups=frozen()
    used=set(groups['train'])|set(groups['calibration'])
    unseen=[i for i in rows if i not in used]
    rng=np.random.default_rng(78691)
    tests=[];evaluated=[];samples=[]
    for pair in (vc.TRAIN_PAIRS+vc.HELD_PAIRS):
        for s in range(200,216):
            robot,bike=pair
            r=vc.controls(dict(color='silver',paint=s%4,light='sunset'),s,robot,bike)
            assert POSES[pose(r)]==s
            ink,parts,anchors=render(r)
            assert all(contact(parts,anchors).values())
            back=worlds[rng.choice(unseen)]
            side=['near','far'][s%2];wheel=['front','rear'][s%2]
            variants=['valid']
            if pair in vc.TRAIN_PAIRS and s<=203:variants+=['corrupt','hand','grip','move','gap','tire','empty']
            for kind in variants:
                frame,p=cut(ink,parts,back,'valid' if kind=='corrupt' else kind,side,wheel)
                if kind=='corrupt':frame=roughen(frame,rng,.15)
                check=contact(p,anchors)
                if kind in ['hand','grip','move','gap']:
                    assert not check[side+'Contact'],(r,kind)
                if kind=='valid' and s==200 and pair in vc.TRAIN_PAIRS:
                    samples.append((frame,r,anchors))
                tests.append(dict(image=frame,anchors=anchors,meta=dict(robot=robot,bike=bike,pose=s,
                    pair=vc.split_for(robot,bike),kind=kind,side=side,wheel=wheel),check=check))
                if len(tests)==16:
                    evaluated.extend(score(tests,probe,cfg));tests=[]
    if tests:evaluated.extend(score(tests,probe,cfg))
    vc.close()
    agg={}
    for k in ['train','test_pair','corrupt','hand','grip','move','gap','tire','empty']:
        subset=[r for r in evaluated if (r['meta']['pair'] if r['meta']['kind']=='valid' else r['meta']['kind'])==k]
        agg[k]={'count':len(subset),**{f:total(subset,f) for f in ['bothGrips','nearLocated','farLocated','bothLocated','alteredLocated','bothWheels','robot','bike','pair']}}
        print(k,agg[k],flush=True)
    save(TEST/'summary.json',dict(assay=fingerprint(FIT/'calibration.json'),controls=agg,seed=78691))
    save(TEST/'predictions.json',evaluated)
    np.savez_compressed(TEST/'samples.npz',images=np.stack([x[0] for x in samples]))
    save(TEST/'samples.json',[dict(**x[1],anchors=x[2]) for x in samples])

if __name__=='__main__':run()
