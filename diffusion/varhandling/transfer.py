"""Held family, held pose and action-level transfer, including predicted legacy fields."""
from learn import *
from fit import costs
from varhandling.correction import offsets,translate,masks
def short(z):return round(float(z),5)
def score(arr):
    report=dict(objectCount=len(arr))
    d=arr.mean(axis=0)
    report['loss']=short(costs(arr[:,None]).mean())
    group=arr[:,[0,1,2,3,5,6,7]].mean((0,1))
    report.update(allHands=short(group[0]*100),substantial=short(group[1]*100),cover=short(group[3]*100))
    for k,act in enumerate(vh.ACTIONS):
        p=d[k]
        if act=='throwing':
            report[act]=dict(landmarkOverlap=short(100*p[4]),within3=short(100*p[7]),gap=short(p[5]))
            continue
        item=dict(allHands=short(p[0]*100),substantial=short(p[1]*100),cover=short(p[3]*100))
        if act in ('eating','drinking'):item.update(lipHit=short(p[4]*100),lipGap=short(p[5]),eyeZone=short(p[6]))
        report[act]=item
    return report
def policy(items,fields,panels,calib=False):
    movement=offsets(fields,release='tip')
    z=translate(fields,movement)
    assert np.array_equal(np.sort(z.reshape(len(z),-1),1),np.sort(fields.reshape(len(z),-1),1))
    assert not np.any(movement%2)
    common=np.asarray(json.loads((ROOT/'validation.json').read_bytes())['constant'])
    uniform=np.broadcast_to(common,movement.shape).copy()
    k=np.argmax((SHIFTS==common).all(1))
    uniform[~feasible(masks(fields))[:,k]]=0
    wide=offsets(fields,release='hand')
    raw=offsets(fields,release='ignore')
    rules=[np.zeros_like(movement),uniform,raw,wide,movement]
    data=measure(masks(fields),rules,held=not calib,calibrated=calib)
    # Inspect actual rear overlap on held release poses separately from the geometric tip test.
    row,fixture=vh.load('test' if not calib else 'train')
    windows=np.stack([a[p['prop'][1]-24:p['prop'][1]+24,p['prop'][0]-24:p['prop'][0]+24]!=16 for p,a in zip(row,fixture[:,0]) if p['action']=='throwing'])
    overlap=np.stack([(translate(fields,s)!=16).reshape(len(fields),-1).astype('f4')@windows.reshape(len(windows),-1).astype('f4').T for s in rules])
    result={}
    for name,choose in panels.items():
        if not np.any(choose):continue
        m=movement[choose]
        q={}
        for j,key in enumerate(['center','constant','unsafe','wide','learned']):
            q[key]=score(data[choose,j])
            amount=overlap[j,choose]
            q[key]['throwing'].update(physicalContactPct=short(100.*np.mean(amount>0)),physicalContactPixels=short(amount.mean()))
        q['movement']=dict(meanXY=m.mean(0).round(4).tolist(),corrected=int(np.any(m,1).sum()),n=int(len(m)))
        result[name]=q
        print(name,len(m),*[f"{k} {q[k]['allHands']:.2f} / eat {q[k]['eating']['allHands']:.2f} lip {q[k]['eating']['lipGap']:.2f} drink {q[k]['drinking']['lipGap']:.2f} cost {q[k]['loss']:.3f}" for k in ('center','constant','learned')],flush=True)
    return result
def run():
    metas,pred,rows,labels=load()
    seen=np.array([r['noun'] not in RESERVED for r in rows])
    src=np.array([r['split']=='train' for r in rows])
    nominal=dict(heldFamily=~seen,heldFamilyPredicted=(~seen)&src,heldFamilyNewDesign=(~seen)&(~src),familiarNounNewDesign=seen&~src,
                 familiarPredicted=seen&src)
    for k,names in HELD.items():nominal[k]=np.array([r['noun'] in names for r in rows])
    for key in ['blackberry','carrot','pizza']:nominal[key]=np.array([r['noun']==key for r in rows])
    legacy=np.array([p['source']!='original' for p in metas])
    panel=dict(allPredicted=np.ones(len(pred),bool),legacyOnly=legacy,eggplant=np.array([r['noun']=='eggplant' for r in metas]))
    result=dict(reserved=HELD,foods=policy(rows,labels,nominal),predicted=policy(metas,pred,panel),
                inputSHA=hashlib.sha256(pred.tobytes()).hexdigest(),checkpoint=json.loads((D/'latent/detail/vardata/pantry/fit.json').read_bytes())['checkpoint'])
    result['calibrated']=policy(rows,labels,{'reservedPredicted':~seen&src},True)
    # Completely new, separately authored prop groups, measured without refitting.
    extraRows,extra=vs.load(None,extended=True)
    reject={r['noun'] for r in rows}
    names=np.asarray([r['noun'] for r in extraRows])
    new=np.array([q not in reject for q in names])
    test=np.array([r['split']=='test_design' for r in extraRows])
    panels=dict(new=new,held=new&test)
    for key in ['magic-staff','sword','coffee-mug','open-book','basketball','spellbook','magic-wand','water-bottle','guitar','bone','microphone']:
        panels[key]=new&(names==key)
    result['additional']=policy(extraRows,extra,panels)
    result['expandedSHA']=hashlib.sha256(extra.tobytes()).hexdigest()
    (ROOT/'transfer.json').write_bytes((json.dumps(result,sort_keys=True,indent=2)+'\n').encode())
if __name__=='__main__':run()

