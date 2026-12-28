"""Compare probes on matched generated text, independent positives and negative controls."""
import collections, itertools, csv
from dataset import *

SEEDS=(7162,2937,4549)
SPLITS=('calibration','test_action','test_combo','test_color')
TERMS=('actor','color','design','pose','action','fault')
HELD=[2,3,4]
def averages(scores,idx):
    return dict(n=int(len(idx)),**{k:round(float(v[idx].mean()),6) for k,v in scores.items()})
def read_predictions(seed):
    f=np.load(ROOT/('pred-'+str(seed)+'.npz'))
    return {k:f[k] for k in f.files}
def neighborhood(masks,points):
    x,y=points.T
    offsets=np.arange(-7,8)
    col=(x[:,None,None]+offsets[None,None,:]).clip(0,95)
    row=(y[:,None,None]+offsets[None,:,None]).clip(0,63)
    return masks[np.arange(len(x))[:,None,None],row,col]
def diagnostics(p,targets,truth):
    masks=p['masks']; points=p['points'].astype('int32')
    flying=truth['action']=='flying'
    checks=[]
    for j in (2,3):
        region=neighborhood(masks,np.where(flying[:,None],points[:,4],points[:,j]))
        hand=(region[:,7,7]==1)
        vicinity=(region[:,2:-2,2:-2]==2).any((1,2))
        vicinity[flying]=(region[flying]==2).any((1,2))
        checks.append((hand,vicinity))
    (h0,v0),(h1,v1)=checks
    hip=np.array([i['hip'] for i in targets])
    reach=np.array([i['reach'] for i in targets])
    reach_error=np.abs(np.abs(points[:,3,0]-points[:,1,0])-np.abs(reach))
    hip_error=np.abs(points[:,1]-hip).max(1)
    return dict(anchor_visible=h0&h1,prop_near=v0&v1,anchor_contact=h0&h1&v0&v1,
                hip2=hip_error<=2,reach2=reach_error<=2,
                eye_certainty=p['kconf'][:,0],hip_certainty=p['kconf'][:,1])
def noise(p,colors):
    # Count isolated indexed colors in a 15x15 eye patch, over predicted
    # actor pixels only. A lone highlight can be intentional.
    x,y=p['points'][:,0].T.astype(int)
    d=np.arange(-8,9)
    j=(y[:,None,None]+d[None,:,None]).clip(0,63)
    i=(x[:,None,None]+d[None,None,:]).clip(0,95)
    key=np.arange(len(x))[:,None,None],j,i
    local=colors[key]; center=local[:,1:-1,1:-1]
    same=np.zeros_like(center,dtype=bool)
    for a,b in itertools.product(range(3),repeat=2):
        if (a,b)!=(1,1): same|=center==local[:,a:a+15,b:b+15]
    actor=p['masks'][key][:,1:-1,1:-1]==1
    return ((~same)&actor).sum((1,2))/np.maximum(1,actor.sum((1,2)))
def classify(q,vocab):
    return {k:np.array(vocab[k])[z.argmax(1)] for k,z in zip(TERMS,np.split(q,[3,11,23,26,30],axis=1))}
def metrics(pred,truth):
    score={k:pred[k]==truth[k] for k in TERMS}
    for fault in ('clean','offset','front'):
        score[fault]=pred['fault']==fault
    score['subject_action']=score['actor']&score['action']
    return score
def bootstrap(v):
    # Resample 16 structural slots jointly over prompts and two random
    # tapes. Intervals describe sensitivity to slot choice, not population
    # confidence over concepts, random training runs or unseen prompts.
    assert v.shape==(3,2,16)
    slots=v.mean((0,1))
    rng=np.random.default_rng(51991)
    draws=slots[rng.integers(0,16,(4096,16))].mean(1)
    return [round(float(x),5) for x in (slots.mean(),*np.quantile(draws,[.025,.975]))]
def main():
    preds=[read_predictions(seed) for seed in SEEDS]
    tr,train=select()
    vocab=read(ROOT/'run-7162.json')['vocab']
    vocab['fault']=['clean','offset','front']
    ids=preds[0]['ids']; n=len(ids)
    assert all(np.array_equal(ids,p['ids']) for p in preds)
    assert not set(ids.tolist()).intersection(train.tolist())
    refs=[tr[i] for i in ids]
    sampled=rows(ROOT/'shaped.jsonl')
    targets=[]
    for rawfault in ('clean','clean','offset','front'):
        for row in refs:
            hip=row['anchors']['hip']
            targets.append({**row,'fault':rawfault,'hip':hip,'reach':row['anchors']['farGrip'][0]-hip[0]})
    for x in sampled:
        a=x['attributes']
        targets.append({**a,'fault':'unobserved','hip':[95-a['hipX'] if x['reversed'] else a['hipX'],a['hipY']]})
    truth={k:np.array([i[k] for i in targets]) for k in TERMS}
    all_preds=[classify(p['probs'],vocab) for p in preds]
    aggregated=classify(np.mean([p['probs'] for p in preds],axis=0),vocab)
    report=metrics(aggregated,truth)
    del report['fault']
    for k in TERMS: report['agree_'+k]=np.all([q[k]==all_preds[0][k] for q in all_preds[1:]],axis=0)
    ind=[metrics(q,truth) for q in all_preds]
    for d in ind: del d['fault']
    geom=[diagnostics(p,targets,truth) for p in preds]
    for k in geom[0]:
        report[k]=np.mean([t[k] for t in geom],axis=0)
        for m,g in zip(ind,geom): m[k]=g[k]
    report['all_contact']=report['anchor_contact']==1
    report['majority_contact']=report['anchor_contact']>.5
    report['fault_rate']=np.mean([q['fault']!='clean' for q in all_preds],axis=0)
    report['majority_fault']=report['fault_rate']>.5
    data,masks,controls=images()
    raw=np.fromfile(ROOT/'shaped.u8',dtype='uint8').reshape(-1,64,96)
    bank=TRANSFER/'b2k2048'
    codes=np.memmap(bank/'codes.u16',dtype='<u2',mode='r',shape=(11520,32,48))[ids]
    book=np.fromfile(bank/'decoder.u8',dtype='uint8').reshape(2048,2,2)
    codec=book[codes].transpose(0,1,3,2,4).reshape(-1,64,96)
    pix=np.concatenate([data[ids],codec,controls[ids,0],controls[ids,1],raw])
    report['isolated_eye_ink']=np.mean([noise(p,pix) for p in preds],axis=0)
    result={'reference':{},'fonts':{},'paired_slots':{},'seeds':list(SEEDS)}
    # Validate landmarks and masks against authored labels. No pixel
    # correspondence is assumed between generated and authored scenes.
    realmask=masks[ids].copy()
    realmask[realmask==3]=0
    for split in SPLITS:
        which=np.array([i for i,r in enumerate(refs) if r['split']==split])
        for tag,off in [('authored',0),('codec',1),('offset',2),('front',3)]:
            idx=which+off*n
            group=result['reference'].setdefault(split,{})
            output=group[tag]=averages(report,idx)
            if off in (0,1):
                for code,label in [(1,'actor'),(2,'prop')]:
                    m=realmask[which]==code
                    ratios=[]
                    for p in preds:
                        check=p['masks'][idx]==code
                        ratios.append((m & check).sum()/(m | check).sum())
                    output[label+'_iou']=round(float(np.mean(ratios)),6)
                for j,key in enumerate(('eye','hip','nearGrip','farGrip')):
                    ref=np.array([r['anchors'][key] for r in refs])[which]
                    acc=np.mean([(np.abs(p['points'][idx,j]-ref).max(1)<=2).mean() for p in preds])
                    output[key+'_pck2']=round(float(acc),6)
    size=len(sampled)//2
    fit=np.arange(4*n,4*n+size); transfer=fit+size
    groups={str(j):np.arange(32*j,32*(j+1)) for j in range(12)}
    held=np.concatenate([groups[str(i)] for i in HELD])
    groups['held']=held
    groups['seen']=np.concatenate([groups[str(i)] for i in range(12) if i not in (1,*HELD)])
    groups['held_same_color']=held[truth['color'][fit[held]]==truth['color'][transfer[held]]]
    for font,which in [('fit',fit),('transfer',transfer)]:
        result['fonts'][font]={k:averages(report,which[idx]) for k,idx in groups.items()}
        result['fonts'][font]['single_probe_held']=[averages(g,which[held]) for g in ind]
    for k,v in report.items():
        diff=v[transfer[held]].astype(float)-v[fit[held]]
        result['paired_slots'][k]=bootstrap(diff.reshape(3,2,16))
    output=[]
    for j,r in enumerate(sampled):
        i=4*n+j
        row=dict(font=r['font'],index=r['index'],seed=r['seed'],plan=r['plan'],sha256=r['visible_sha256'])
        for k in TERMS:
            if k!='fault':row[k]=truth[k][i]
            row[k+'_pred']=aggregated[k][i]
            row[k+'_agree']=int(report['agree_'+k][i])
        for k in ('anchor_visible','prop_near','anchor_contact','hip2','reach2','isolated_eye_ink','majority_fault','fault_rate','eye_certainty'):
            row[k]=round(float(report[k][i]),5)
        output.append(row)
    with open(ROOT/'predictions.csv','w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=output[0]); w.writeheader(); w.writerows(output)
    store('results.json',result)
    store('results-manifest.json',{name:digest(ROOT/name) for name in ('shape.json','controls.json','predictions.csv','results.json','score.py','dataset.py','probe.py','predict.py','controls.mjs','shape.py',*[f'run-{s}.json' for s in SEEDS],*[f'pred-{s}.npz' for s in SEEDS])})
    keys=('actor','color','design','pose','action','hip2','reach2','anchor_visible','prop_near','all_contact','majority_contact','clean','offset','front','majority_fault','fault_rate','isolated_eye_ink')
    print('group',' '.join(keys))
    def line(name,d):print(name,d['n'],*(round(d[k]*100,1) for k in keys))
    for s,q in result['reference'].items():
        for k,r in q.items(): line(s+'-'+k,r)
    for s,q in result['fonts'].items():
        for k in ['held','held_same_color','seen','2','3','4','1']: line(s+'-'+k,q[k])
    print('Slot sensitivity', {k:v for k,v in result['paired_slots'].items() if k in keys})
if __name__=='__main__': main()
