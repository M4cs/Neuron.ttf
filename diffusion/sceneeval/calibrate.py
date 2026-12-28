"""Evaluate the frozen readers on new renders of familiar designs and pairs."""
from score import *

def quality(mask,points,pred):
    # Use median landmarks, and majority labels when two agree, reader 0
    # for three different guesses. No localization labels enter inference.
    a,b,c=pred['masks'][:,::4]
    seg=np.where(b==c,b,a)
    landmarks=np.median(pred['points'][:,::4],axis=0)
    pck=np.abs(landmarks-points).max(-1)
    def iou(ref,read,classes):
        out={}
        for k,label in enumerate(classes):
            r=ref==k;p=read==k
            out[label]=round(float((r&p).sum()/(r|p).sum()),6)
        return out
    return dict(pck2={k:round(float((pck[:,i]<=2).mean()),6) for i,k in enumerate(PARTS)},
        pixel_iou=iou(mask,seg,CATEGORIES),role_iou=iou(ROLES[mask],ROLES[seg],PLAN['masks']))

def lighting(s,clean,masks,pred):
    info=read(ROOT/'relight.json')
    assert info['calibration']==ids('calibration').tolist()
    spec=info['scales'][str(s)];path=ROOT/f'relight-{s}.u8'
    assert sha(path)==spec['sha256']
    data=np.memmap(path,mode='r',dtype=np.uint8,shape=tuple(spec['shape']))
    labels=info['order']
    truths=[r['light'] for r in records('calibration')]
    assert np.array_equal(data[np.arange(len(clean)),[labels.index(t) for t in truths]],clean)
    source=np.repeat(truths,3);lit=np.tile(labels,len(truths))
    test=source!=lit
    pix=data.reshape(-1,64*s,96*s)
    original=pred['masks'][:,::4]
    rerun=infer(s,pix);others=rerun['masks']
    background=np.split(rerun['scores'],np.cumsum(SIZES)[:-1],axis=2)[FIELDS.index('light')]
    sky=np.array(VOCAB['light'])[background.mean(0).argmax(-1)]
    report=dict(n=int(test.sum()),sky_kept_matching=float((sky[test]==source[test]).mean()))
    for name,seg in [('annotated',np.repeat(np.repeat(masks,3,0)[None],3,0)),('fixed_reader',np.repeat(original,3,1)),('rerun_reader',others)]:
        lights=relit(s,pix,seg)
        report[name]={}
        for j,key in enumerate(('actor','gear')):
            chosen=np.array(VOCAB['light'])[lights[:,:,j].mean(0).argmax(-1)]
            report[name][key]=dict(follows_new_highlight=float((chosen[test]==lit[test]).mean()),
                wrongly_follows_sky=float((chosen[test]==source[test]).mean()),
                clean=float((chosen[~test]==source[~test]).mean()))
    return report

def evaluate(s):
    _,(clean,mask,truth,points)=arrays(s,'calibration',VOCAB)
    rr=[r for r in records('calibration') for _ in range(4)]
    status=np.tile(CLASS,len(clean));action=np.asarray([r['action'] for r in rr])
    img=controlled(s,'calibration').reshape(-1,64*s,96*s)
    pred=calibration(s)
    metrics,values=measurements(s,img,rr,pred)
    reference=geometry(s,mask,points,action[::4])
    summary=dict(protocol=sha(ROOT/'protocol.json'),code=sha(ROOT/'score.py'),n=len(clean),scale=s,
        clean_reference={k:float(v.mean()) for k,v in reference.items()},
        quality=quality(mask,points,pred),lighting=lighting(s,clean,mask,pred),controls={})
    for group in ['all',*PLAN['actions']]:
        use=(action==group) if group!='all' else np.ones(len(action),bool)
        all_rows=summary['controls'][group]={}
        for k in CLASS:
            index=use&(status==k)
            all_rows[k]=tabulate(metrics,values,index)
    save(ROOT/f'calibrated-{s}.json',summary)
    write_csv(ROOT/f'calibrated-{s}.csv',rr,dict(treatment=status,**values))
    print('scale',s,'quality',summary['quality'],'reference',summary['clean_reference'])
    print('illum',summary['lighting'])
    for k,group in summary['controls']['all'].items():
        keys=FIELDS+['actor_light','gear_light','physical'] if k=='clean' else []
        print(k,{key:group[key] for key in [*keys,'contact','occlusion','as_clean','as_offset','as_front','as_depth']})
if __name__=='__main__':
    for s in (2,1):evaluate(s)
