"""Score a matched generated panel. The label sidecar is consulted after inference."""
import argparse,re
from challenge import extra
from score import *

FOCUS=['actor','action','object','pose','color','setting','light','view','actor_light','gear_light','gesture','facing','bodyPaint','design',
    'subject_action_gear','character_pose','actor_and_gear_light','semantic','physical','contact','occlusion',
    'controlled_physical','controlled_contact','controlled_occlusion','as_clean','controlled_interacts']
def inputs(directory,s):
    stem=directory/'scenes.u8'
    pixels=np.fromfile(stem,dtype=np.uint8).reshape(-1,64*s,96*s)
    assert len(pixels)>0 and pixels.max()<16
    return pixels,dict(scenes=sha(stem),sidecar=sha(directory/'rows.jsonl'),shape=list(pixels.shape))
def labels(directory,n):
    source=rows(directory/'rows.jsonl')
    assert n==len(source)
    rr=[]
    for r in source:
        assert all(k in r for k in ['id','prompt','tape','actor','action'])
        assert isinstance(r.get('parsed',True),bool)
        assert r['actor'] in PLAN['actors'] and r['action'] in PLAN['actions']
        v=resolved(r)
        for k,item in v.items():
            if item is None:continue
            if k=='design':continue
            if k=='color' and item=='default':continue
            assert item in VOCAB[k],(k,item,VOCAB[k])
        assert all(k not in r for k in ('anchors','parts','mask','masks','keypoints'))
        rr.append({**{k:r[k] for k in ('id','prompt','tape')},**v,'parsed':r.get('parsed',True)})
    assert len(set((r['id'],r['prompt'],r['tape']) for r in rr))==n
    return rr

def groups(rr):
    ok=np.asarray([r['parsed'] for r in rr])
    actor=np.asarray([r['actor'] for r in rr]);action=np.asarray([r['action'] for r in rr])
    hold=np.asarray([PLAN['held'][r['actor']]==r['action'] for r in rr])
    out={'all':ok,'held':ok&hold,'seen':ok&~hold}
    for a in sorted(PLAN['actors']):
        out['actor/'+a]=ok&(actor==a)
        for b in PLAN['actions']:out['pair/'+a+'/'+b]=ok&(actor==a)&(action==b)
    for f in ['action','prompt','light','view','setting']:
        for v in sorted(set(r[f] for r in rr if r.get(f))):
            out[f+'/'+v]=ok&np.asarray([r[f]==v for r in rr])
    return {k:v for k,v in out.items() if v.any()}

def paired_deltas(a,b,picks):
    out={}
    for key in FOCUS:
        x=a[key];y=b[key];good=picks&np.isfinite(x)&np.isfinite(y)
        if not good.any():continue
        out[key]=dict(n=int(good.sum()),improve=int(((y>x)&good).sum()),decline=int(((y<x)&good).sum()),
              net=round(float((y[good].astype(float)-x[good].astype(float)).mean()),6))
    return out
def evaluate(low,high,name):
    assert re.fullmatch('[a-z0-9][-a-z0-9_]*',name)
    target=ROOT/'panels'/name
    target.mkdir(parents=True,exist_ok=True)
    raw={};sources={};pred={};captions={}
    for s,directory in [(1,low),(2,high)]:
        raw[s],sources[s]=inputs(directory,s)
        pred[s]=infer(s,raw[s])
    for s,directory in [(1,low),(2,high)]:captions[s]=labels(directory,len(raw[s]))
    rr=captions[1]
    assert rr==captions[2],'Sampling tape, order and controls must be identical.'
    assert len(rr)==len(raw[1])==len(raw[2])
    subsets=groups(rr);readings={}
    info=dict(name=name,sources=sources,n=len(rr),valid=sum(r['parsed'] for r in rr),failed=[r['id'] for r in rr if not r['parsed']],
        controls={k:sha(ROOT/k) for k in ['protocol.json','controls.json','challenge.json','relight.json','score.py','challenge.py','panel.py']},
        weights={p.name:sha(p) for p in sorted(ROOT.glob('*.pt')) if p.stem.split('-')[0] in ['stress','fault','probe','shine']},groups={})
    lock=target/'results.json'
    if lock.exists():
        previous=read(lock)
        assert previous['sources']==json.loads(json.dumps(sources)),'Use a different label for new images.'
    for s in [1,2]:
        metrics,out=measurements(s,raw[s],rr,pred[s])
        auxiliary=extra(s,raw[s],np.asarray([r['action'] for r in rr]))
        auxiliary['controlled_interacts']=out['subject_action_gear']*auxiliary['controlled_physical']
        metrics+=list(auxiliary)
        out.update(auxiliary)
        write_csv(target/f'predicted-{s}.csv',rr,out)
        readings[s]=out
        summary={k:tabulate(metrics if k in ('all','seen','held') else FOCUS,out,use) for k,use in subsets.items()}
        info['groups'][s]=summary
        for group in ('all','held','seen'):
            if group not in summary:continue
            item=summary[group]
            print(s,group,item['n'],' '.join(f'{k}={item[k]:.3f}' for k in FOCUS if k in item))
    info['change']={k:paired_deltas(readings[1],readings[2],v) for k,v in subsets.items() if k in ('all','seen','held') or k.startswith('pair/')}
    info['per_row']={s:sha(target/f'predicted-{s}.csv') for s in [1,2]}
    save(lock,info)
    return info
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('low',type=Path);parser.add_argument('high',type=Path)
    parser.add_argument('--name',required=True)
    args=parser.parse_args()
    evaluate(args.low,args.high,args.name)
