"""Measure the effect of more aligned photos under an unchanged training schedule.

Use the existing GPU environment and NEURON_PHOTO_PROFILE=lumen.
All material remains on the study volume. The released model is never modified.
"""
from data import *
import argparse
import os
import shutil

ZONE=Path(os.environ.get('NEURON_STORE','E:/Glyphs/Neuron-Research'))/'portrait'
def fixed(path,value):
    if path.exists():
        assert read(path)==value,path
    else:
        put(path,value)

def split():
    source=ZONE/'study'
    cfg=read(ZONE/'pupil3/run.json')
    assert sha((source/'inputs.json').read_bytes())==cfg['inputs']
    manifest=read(source/'inputs.json')
    x=np.load(source/'raw.npy')
    assert sha(x)==manifest['sha']
    approved=[(i,r)for i,r in enumerate(manifest['inputs'])if r['usable']]
    groups=sorted({r['group'] for i,r in approved})
    assert len(approved)==194 and len(groups)==145
    n=np.array([[sum(r['category']==c and r['group']==g for _,r in approved)
                 for c in ('cat','dog')]for g in groups])
    rng=np.random.default_rng(120041)
    # Select on source group and class counts alone, before training or scoring.
    many=np.where(n.sum(1)>1)[0]
    assert len(many)==12
    single=[rng.permutation(np.where((n.sum(1)==1)&(n[:,j]==1))[0])for j in range(2)]
    # Some groups contain 21 views. Enumerate only the multi-source groups,
    # then fill with shuffled singletons. Minimize imbalance in groups per class.
    candidates=[]
    for mask in range(1<<len(many)):
        batch=many[(mask&(1<<np.arange(len(many))))>0]
        count=n[batch].sum(0)
        for target in ((61,36),(62,35)):
            needed=target-count
            if min(needed)<0 or any(v>len(s)for v,s in zip(needed,single)):continue
            if sum(needed)+len(batch)!=72:continue
            ca,do=needed+(n[batch]>0).sum(0)
            ids=np.concatenate([batch]+[s[:v]for s,v in zip(single,needed)])
            candidates.append((abs(ca-44.5)+abs(do-29),mask,ids))
    error,index,ids=min(candidates,key=lambda pair:pair[0])
    assert error==4.5 and tuple(n[ids].sum(0))==(62,35)
    main={groups[i]for i in ids}
    assert len(main)==72
    used=set()
    split_info={}
    for key,marked in [('a',main),('b',set(groups)-main)]:
        dest=ZONE/('portion-'+key)
        dest.mkdir(exist_ok=True)
        part=[i for i,r in approved if r['group'] in marked]
        assert len(part)==97 and used.isdisjoint(part)
        used.update(part)
        samples=x[part].copy()
        sub=dict(manifest,sha=sha(samples),inputs=[manifest['inputs'][i] for i in part])
        fixed(dest/'inputs.json',sub)
        if not (dest/'raw.npy').exists():np.save(dest/'raw.npy',samples)
        assert sha(np.load(dest/'raw.npy'))==sha(samples)
        for f in ['CREDITS.txt','LICENSE-Metadata.txt']:shutil.copyfile(source/f,dest/f)
        split_info[key]=dict(digest=sha(samples),size=len(samples),groups=len(marked),
                             cats=sum(r['category']=='cat'for r in sub['inputs']))
    assert len(used)==194
    report=dict(subsets=split_info,multiGroupMask=index,seed=120041,
                training=cfg['args'],parent=cfg['parent'],source=cfg['inputs'],
                kind='Source-disjoint adaptation arms. The frozen parent can have seen both sets.',
                checkpoints=[2000,4000],panels=['paired3','harbor-duration-1'],until=4000)
    fixed(ZONE/'portion-protocol.json',report)
    print(split_info,flush=True)
    return cfg

def train(key):
    cfg=split()
    import portrait as engine
    assert sha(Path(engine.__file__).read_bytes())==cfg['program']
    options=argparse.Namespace(**cfg['args'])
    options.inputs='portion-'+key
    options.target='half-'+key
    dst=ZONE/options.target
    finish=dst/'study-complete.json'
    if finish.exists():
        assert read(finish)['checkpoint']==sha((dst/'ema-04000.pt').read_bytes())
        print('verified existing result',key)
        return
    # The trainer schedules data and learning rate over its entire 12k run.
    # Stop after its native save at 4k so neither the LR nor the label stream
    # can change because this comparison ends earlier.
    class StopAfterSavedEvaluation(Exception):pass
    stored=engine.monitor
    def limit(model,folder,step):
        stored(model,folder,step)
        if step==4000:raise StopAfterSavedEvaluation()
    engine.monitor=limit
    try:
        if not (dst/'ema-04000.pt').exists():engine.train(options)
    except StopAfterSavedEvaluation:
        pass
    finally:engine.monitor=stored
    run=read(dst/'run.json')
    assert run['parent']==cfg['parent'] and run['program']==cfg['program']
    log=[json.loads(line)for line in (dst/'train.jsonl').read_text().splitlines()]
    assert log[-1]['step']==4000 and (dst/'ema-02000.pt').is_file()
    fixed(finish,dict(checkpoint=sha((dst/'ema-04000.pt').read_bytes()),elapsed=log[-1]['elapsed'],
                      trained=4000,schedule=12000,config=sha((dst/'run.json').read_bytes())))
    print('finished',options.target,read(finish),flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('arm',choices=['split','a','b'])
    a=parser.parse_args()
    if a.arm=='split':split()
    else:train(a.arm)
