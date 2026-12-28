"""Shared anatomy and contact training for three new action families.
The motion and design codes are supervised. Test pose labels never enter training.
"""
from varactor import *
import varfish,vardrive,varkeys
DOMAINS={'varfish':varfish,'vardrive':vardrive,'varkeys':varkeys}
KEYS2={'varfish':('fox','prop'),'vardrive':('toad','car'),'varkeys':('cat','instrument')}
HELD={'varfish':'canal','vardrive':'city','varkeys':'pine lake'}
DIR=DATA/'ensemble'
def normalize(kind,r):
    api=DOMAINS[kind]
    ids=[r[k] for k in KEYS2[kind]]
    # Retain existing names for the shared learner's factor axes.
    d=dict(robot=kind+'/'+ids[0],bike=kind+'/'+ids[1],paint=r['paint'],light=r['light'],color=r['color'])
    d.update({k:list(api.POSE_VALUES[j]).index(r[j]) for k,j in zip(POSE_NAMES,api.POSE_VALUES)})
    if 'anchors' in r:d['anchors']={k:r['anchors'][k] for k in ANCHORS}
    return d
def pose(kind,pair,code,color,paint,light):
    r=DOMAINS[kind].controls(dict(color=color,paint=paint,light=light),code,*pair)
    assert all(r[k]==v for k,v in [('color',color),('paint',paint),('light',light)])
    return r
def series(kind,hold=None):
    api=DOMAINS[kind]
    phases=range(0,200) if not hold else range(200,216)
    pairs=api.TRAIN_PAIRS if hold!='pair' else api.HELD_PAIRS
    assert len(pairs)==(4 if hold=='pair' else 12)
    rng=random.Random(42748+list(DOMAINS).index(kind))
    for actors in pairs:
        for phase in phases:
            r=pose(kind,actors,phase,rng.choice(api.COLORS),rng.randrange(4),rng.choice(list(api.LIGHTS)))
            if not hold:assert r['split']=='train'
            im,part,anchors=api.render(r,phase,*actors)
            assert im.shape==(128,192) and im.dtype==np.uint8 and im.max()==16
            yield normalize(kind,dict(r,anchors=anchors)),im
def check(kind,hold,net):
    rows,images=zip(*series(kind,hold))
    obs=np.array(images)
    pred=torch.cat([net.raw(rows[i:i+24]).argmax(-1).cpu() for i in range(0,len(rows),24)]).numpy().astype('u1')
    p=obs<16;q=pred<16
    ref=true_pts(rows)
    net.annotate(rows)
    mask=np.zeros_like(p)
    y,x=np.mgrid[:128,:192]
    for i,(a,b) in enumerate(ref[:,4]):mask[i]=((x-2*a)**2+(y-2*b)**2)<100
    stats=dict(n=len(rows),ink=float((pred[p]==obs[p]).mean()),contactAreaInk=float((pred[p&mask]==obs[p&mask]).mean()),
               IoU=float((p&q).sum()/(p|q).sum()),poseMAE=float(abs(true_pts(rows)-ref).mean()))
    print(kind,hold,stats,flush=True)
    indices=np.arange(12)*len(rows)//12
    view=np.concatenate([obs[indices],pred[indices]],2).reshape(4,3,128,384).transpose(0,2,1,3).reshape(512,1152)
    Image.fromarray(np.vstack([PALETTE,[245,225,188]]).astype('u1')[view]).save(DIR/(kind+'-'+hold+'.png'))
    return stats
def run(steps=18000):
    DIR.mkdir(exist_ok=True,parents=True)
    x=[];data=[];ledger={}
    for kind,api in DOMAINS.items():
        t=time.monotonic()
        rows,ink=zip(*series(kind))
        frames=np.array(ink)
        assert len(ink)==2400
        ids=[sha256(z.tobytes()).hexdigest() for z in ink]
        ledger[kind]=dict(trainPairs=api.TRAIN_PAIRS,heldPairs=api.HELD_PAIRS,unseenSetting=HELD[kind],images=len(ink),unique=len(set(ids)),
                 poses=[0,199],testPoses=[200,215],data=hashrow(ids),labels=hashrow(rows))
        print('Examples',kind,len(ink),len(set(ids)),round(time.monotonic()-t,1),flush=True)
        data.extend(rows);x.append(frames)
    seal(DIR,'plan.json',ledger)
    train(DIR,data,np.concatenate(x),steps=steps,required=sorted(set(c for api in DOMAINS.values() for c in api.COLORS)))
    net=Outline(DIR,'cuda')
    results={kind:{h:check(kind,h,net) for h in ('motion','pair')} for kind in DOMAINS}
    put(DIR/'validation.json',results)
if __name__=='__main__':run()
